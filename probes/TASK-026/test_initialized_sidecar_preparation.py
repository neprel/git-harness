"""Focused initialized-profile merge and two-phase gates; Native never executed."""

import importlib
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def probe(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("Native forbidden"))
    module = importlib.import_module("initialized_sidecar_probe")
    monkeypatch.setattr(module, "ROOT", tmp_path / "profile")
    monkeypatch.setattr(module, "OUTPUT", tmp_path / "evidence")
    monkeypatch.setattr(module, "guard", lambda: None)
    monkeypatch.setattr(module.resource, "setrlimit", lambda *a: None)
    return module


def write_config(probe, value):
    path = probe.ROOT / "home/.gemini/config/config.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(value))
    return path


@pytest.mark.parametrize("enabled", [None, False, True])
def test_stopped_profile_merge_preserves_native_and_other_sidecar_keys(probe, enabled):
    value = {
        "native": {"migration": 3, "private": "DO_NOT_EXPORT"},
        "plugins": {"native": {"enabled": True}},
        "sidecars": {"other": {"enabled": False}},
    }
    if enabled is not None:
        value["sidecars"][probe.IDENTITY] = {"enabled": enabled, "projectId": "existing"}
    path = write_config(probe, value)
    report = probe.sidecar_configuration()
    expected = json.loads(json.dumps(value))
    expected["sidecars"].setdefault(probe.IDENTITY, {})["enabled"] = True
    assert json.loads(path.read_text()) == expected
    assert report["enabled_readback"] is True and report["command_executable"]
    assert "DO_NOT_EXPORT" not in json.dumps(report)
    assert report["initialized_config_before"]["enabled"] is enabled


@pytest.mark.parametrize(
    "value",
    [
        [],
        {"sidecars": []},
        {"sidecars": {"task026-startup-observe": 1}},
        {"sidecars": {"task026-startup-observe": {"enabled": "yes"}}},
    ],
)
def test_malformed_native_config_is_not_overwritten(probe, value):
    path = write_config(probe, value)
    before = path.read_bytes()
    with pytest.raises(ValueError):
        probe.sidecar_configuration()
    assert path.read_bytes() == before


def test_initialization_requires_real_normal_exit_and_exit_submission(probe):
    good = {"exit": 0, "forced": False, "submission": {"exit_eof": True}, "final_config": {}}
    assert probe.initialization_ready(good)
    for change in (
        {"exit": -9},
        {"forced": True},
        {"submission": {}},
        {"final_config": None},
        {"error_type": "failed"},
    ):
        assert not probe.initialization_ready(good | change)


@pytest.mark.parametrize("initialized", [False, True])
def test_capsule_gates_second_launch_and_retains_both_full_audits(
    probe, monkeypatch, tmp_path, initialized
):
    from tests.support import native_isolation

    script = tmp_path / "initialized_sidecar_probe.py"
    monkeypatch.setattr(probe, "__file__", str(script))
    (tmp_path / "initialized-sidecar-confirm-manifest.json").write_text(json.dumps({"inputs": {}}))
    (tmp_path / "file_witness_strace.py").write_text("fake")
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    calls = []

    def audited(argv, **kwargs):
        phase = argv[-1][2:]
        calls.append(phase)
        assert kwargs["timeout"] == 25
        assert kwargs["strace"].endswith("file_witness_strace.py")
        kwargs["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        value = {
            "exit": 0 if initialized else -9,
            "forced": not initialized,
            "submission": {"exit_eof": True},
            "final_config": {},
            "provider": {"main": 0, "requests": [], "rejected": []},
        }
        (probe.OUTPUT / (phase + ".json")).write_text(json.dumps(value))
        if phase == "configured":
            (probe.OUTPUT / "sidecar-start.json").write_text(json.dumps({"origin_verified": True}))
        return SimpleNamespace(returncode=0 if initialized else 1)

    monkeypatch.setattr(native_isolation, "run_audited_client", audited)
    assert probe.capsule() == (0 if initialized else 1)
    assert calls == (["initialize", "configured"] if initialized else ["initialize"])
    report = json.loads((probe.OUTPUT / "capsule.json").read_text())
    assert report["acceptance"] is False and report["api_invocations"] == 0
    assert all(x["trace_complete"] and x["audit_status"] == "passed" for x in report["phases"])


@pytest.mark.parametrize("confirmation", [False, True])
def test_initialization_controller_uses_bounded_normal_exit_before_sidecar_install(
    probe, monkeypatch, confirmation
):
    from contextlib import contextmanager

    probe.OUTPUT.mkdir()
    writes = []

    class Renderer:
        def capture(self):
            return "> \npress ctrl+d again to exit" if confirmation and writes else "> "

    class View:
        status, pid, birth, master = None, 100, 5, 77
        output = bytearray()
        renderer = Renderer()

        def __init__(self, argv, env, cwd):
            assert not (probe.ROOT / "home/.gemini/config/sidecars").exists()
            assert not any(x.startswith("XDG_") for x in env)
            write_config(probe, {"native": "PRIVATE"})

        def pump(self):
            pass

        def screen(self):
            return self.renderer.capture()

        def close(self):
            assert self.status == 0
            return False

    view = None

    def create(*args):
        nonlocal view
        view = View(*args)
        return view

    def write(fd, raw):
        assert fd == 77
        writes.append(raw)
        if raw == b"\x04" and (not confirmation or len(writes) == 2):
            view.status = 0
        return len(raw)

    @contextmanager
    def fixture():
        yield SimpleNamespace(
            server_port=1,
            refused=SimpleNamespace(is_set=lambda: False),
            main=0,
            discovery=0,
            requests=[],
            rejected=[],
            negative=[],
        )

    monkeypatch.setitem(
        probe.sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=create)
    )
    monkeypatch.setattr(importlib.import_module("ready_fixture"), "fixture", fixture)
    monkeypatch.setattr(probe.os, "write", write)
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    monkeypatch.setattr(probe, "composer_candidate", lambda frame: True)
    monkeypatch.setattr(probe, "consent", lambda *a: None)
    monkeypatch.setattr(probe, "paste_active", lambda output: True)
    monkeypatch.setattr(probe, "read_cursor", lambda *a: (7 if writes else 2, 0))
    assert probe.controller("initialize") == 0
    assert writes == [b"\x04"] * (2 if confirmation else 1)
    report = json.loads((probe.OUTPUT / "initialize.json").read_text())
    assert probe.initialization_ready(report)
    assert report["final_config"]["entry_present"] is False
    assert "PRIVATE" not in json.dumps(report)
    assert not (probe.ROOT / "home/.gemini/config/sidecars").exists()


def test_configured_spawn_cannot_expose_previous_owner_to_early_sidecar(probe, monkeypatch):
    from contextlib import contextmanager

    probe.OUTPUT.mkdir()
    write_config(probe, {"native": {"keep": 1}})
    owner_file = probe.ROOT / "owner.json"
    owner_file.write_text(json.dumps({"pid": 100, "birth": 5}))
    previous = {
        "exit": 0,
        "forced": False,
        "submission": {"exit_eof": True},
        "final_config": {},
        "owner": {"pid": 100, "birth": 5},
    }
    (probe.OUTPUT / "initialize.json").write_text(json.dumps(previous))
    saw_gap = []

    class View:
        status, pid, birth = 0, 200, 6

        def __init__(self, argv, env, cwd):
            # Native can start its sidecar before the constructor returns. The
            # unchanged marker waits for an absent file, not a stale owner file.
            saw_gap.append(not owner_file.exists())
            assert not owner_file.exists()

        def close(self):
            return False

    @contextmanager
    def fixture():
        yield SimpleNamespace(
            server_port=1, main=0, discovery=0, requests=[], rejected=[], negative=[]
        )

    def process(pid):
        assert pid == 100
        raise probe.psutil.NoSuchProcess(pid)

    monkeypatch.setitem(
        probe.sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=View)
    )
    monkeypatch.setattr(importlib.import_module("ready_fixture"), "fixture", fixture)
    monkeypatch.setattr(probe.psutil, "Process", process)
    assert probe.controller("configured") == 0
    assert saw_gap == [True]
    assert json.loads(owner_file.read_text()) == {"pid": 200, "birth": 6}
    assert json.loads((probe.ROOT / "home/.gemini/config/config.json").read_text())["native"] == {
        "keep": 1
    }
