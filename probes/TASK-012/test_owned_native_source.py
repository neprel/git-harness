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


def test_only_intentional_server_creation_can_start_tmux(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    calls = []
    monkeypatch.setattr(
        controller.subprocess,
        "run",
        lambda argv, **kwargs: calls.append(argv) or SimpleNamespace(returncode=0, stdout=""),
    )
    monkeypatch.setattr(scenario, "onboard", lambda: "fake startup")
    assert scenario.launch("fresh") == "fake startup"
    assert "new-session" in calls[0] and "-N" not in calls[0]
    assert all("-N" in args for args in calls[1:])


@pytest.mark.parametrize("count,expired", [(3, True), (128, False)])
def test_cleanup_stays_inside_original_absolute_budget_without_per_pid_waits(
    tmp_path, monkeypatch, count, expired
):
    clock = [0.0]
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    scenario = controller.Scenario()
    scenario.output = tmp_path
    scenario.known = {500 + i: 100 for i in range(count)}
    scenario.state["result"] = "passed"
    clock[0] = 90 if expired else 85
    killed = set()
    actions = []
    monkeypatch.setattr(controller, "same_process", lambda pid, birth: pid not in killed)

    class Process:
        def __init__(self, pid):
            self.pid = pid

        def create_time(self):
            return 100

        def terminate(self):
            actions.append(("term", self.pid))

        def kill(self):
            actions.append(("kill", self.pid))
            killed.add(self.pid)

        def wait(self, **kwargs):
            raise AssertionError("per-PID wait is forbidden")

    monkeypatch.setattr(controller.psutil, "Process", Process)
    scenario.cleanup()
    assert clock[0] <= 90 and scenario.state["result"] == "failed"
    if expired:
        assert actions == [] and scenario.state["cleanup_budget_exhausted"]
        assert len(scenario.state["known_remaining"]) == count
    else:
        assert len(actions) == 2 * count and scenario.state["forced_cleanup"]
        assert scenario.state["known_remaining"] == []


def test_expired_cleanup_server_timeout_cannot_extend_budget(tmp_path, monkeypatch):
    clock = [0.0]
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    scenario = controller.Scenario()
    scenario.output = tmp_path
    scenario.socket = "/tmp/owned-fake-socket"
    clock[0] = 89.8

    def run(argv, **kwargs):
        clock[0] += kwargs["timeout"]
        raise controller.subprocess.TimeoutExpired(argv, kwargs["timeout"])

    monkeypatch.setattr(controller.subprocess, "run", run)
    scenario.cleanup()
    assert clock[0] <= 90 and scenario.state["forced_cleanup"]
    assert scenario.state["cleanup_tmux_error"] == "TimeoutExpired"
    assert json.loads((tmp_path / "owned-controller.json").read_text())["result"] == "failed"


def test_public_timer_requires_original_owner_and_never_adds_second_timer(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    calls = []
    monkeypatch.setattr(scenario, "cli", lambda *args, **kwargs: calls.append(args))
    monkeypatch.setattr(
        controller, "read_workers", lambda *args: [{"status": "running", "agent_id": "newer"}]
    )
    with pytest.raises(AssertionError):
        scenario.start_timer(SimpleNamespace(owner=SimpleNamespace(agent_id="original")))
    assert len(calls) == 1 and calls[0][:3] == ("timer", "--every", "1h")
    assert "--check-interval" in calls[0] and "--background" in calls[0]
    assert "fresh_timer" not in scenario.state


def test_a_live_timer_cannot_be_reported_as_stopped(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    clock = [scenario.started]
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    monkeypatch.setattr(controller, "same_process", lambda *args: True)
    with pytest.raises(AssertionError):
        scenario.verify_timer_stopped({"pid": 500, "created_at": 100})
    assert "fresh_timer_stopped_by_normal_finalizer" not in scenario.state
