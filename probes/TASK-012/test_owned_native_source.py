"""Offline fixture checks only. Never invoke main, Docker, tmux or native clients."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

ROOT = Path(__file__).resolve().parent


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


probe = load("owned_probe_source", "owned-native-probe.py")
controller = load("owned_controller_source", "owned-native-controller.py")
fixture = json.loads((ROOT / "owned-native-wire-fixture.json").read_text())


@pytest.fixture
def requests():
    path = ROOT / fixture["source"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == fixture["source_sha256"]
    records = json.loads(path.read_text())
    title = copy.deepcopy(records[fixture["title_index"]][1])
    title["messages"][0]["content"][0]["text"] = fixture["title_template"].format(
        payload=probe.PAYLOAD
    )
    main = copy.deepcopy(records[fixture["main_index"]][1])
    main["messages"][0]["content"][-1]["text"] = probe.PAYLOAD
    assert records[0][0] == records[1][0] == fixture["path"]
    return title, main


def test_retained_provenance_and_two_known_shapes_admit_in_either_order(requests):
    title, main = requests
    for ordered in ((title, main), (main, title)):
        classes = []
        assert {probe.admit(body, fixture, classes) for body in ordered} == {"title", "main"}
        assert sorted(classes) == ["main", "title"]
        with pytest.raises(ValueError, match="duplicate"):
            probe.admit(title, fixture, classes)
        assert len(classes) == 2


@pytest.mark.parametrize(
    "change", ["model", "payload", "title", "extra-message", "image", "extra-content"]
)
def test_unknown_requests_fail_before_fixed_response_budget_is_consumed(requests, change):
    title, main = requests
    body = title if change == "title" else main
    if change == "model":
        body["model"] = "unexpected-model"
    elif change == "payload":
        body["messages"][0]["content"][-1]["text"] += "extra"
    elif change == "title":
        body["messages"][0]["content"][0]["text"] = "unknown auxiliary call"
    elif change == "extra-message":
        body["messages"].append(copy.deepcopy(body["messages"][0]))
    elif change == "image":
        body["messages"][0]["content"][0]["type"] = "image"
    else:
        body["messages"][0]["content"].append({"type": "text", "text": "extra"})
    classes = []
    with pytest.raises(ValueError):
        probe.admit(body, fixture, classes)
    assert classes == []


def test_actual_cli_failure_is_recorded_and_stops_the_scenario(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        return SimpleNamespace(returncode=5, stdout="", stderr="native input unknown")

    monkeypatch.setattr(controller.subprocess, "run", run)
    with pytest.raises(RuntimeError, match="actual common CLI"):
        scenario.cli("message", controller.PAYLOAD)
    assert len(calls) == 1 and scenario.state["cli"][0]["exit"] == 5
    assert calls[0][0][1:5] == ["-I", "-B", "-m", "git_harness"]
    assert calls[0][1]["input"] == ""
    assert not (tmp_path / "allow-response").exists()


def test_unknown_onboarding_never_gets_blind_enter(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    scenario.phase = "fake"
    actions = []
    monkeypatch.setattr(
        scenario, "screen", lambda: {"text": "Unrecognized question?", "fields": ["0", "1"]}
    )
    monkeypatch.setattr(scenario, "keys", lambda *args: actions.append(args))
    with pytest.raises(RuntimeError, match="before ordinary startup"):
        scenario.onboard()
    assert actions == []


@pytest.mark.parametrize("status", ["missing", "reused", "unknown", "same"])
def test_cleanup_identity_distinguishes_absence_reuse_and_unknown(monkeypatch, status):
    def process(pid):
        if status == "missing":
            raise psutil.NoSuchProcess(pid)
        if status == "unknown":
            raise psutil.AccessDenied(pid)
        return SimpleNamespace(create_time=lambda: 100 if status == "same" else 101)

    monkeypatch.setattr(controller.psutil, "Process", process)
    result = controller.same_process(500, 100)
    assert result is ({"missing": False, "reused": False, "unknown": None, "same": True}[status])
