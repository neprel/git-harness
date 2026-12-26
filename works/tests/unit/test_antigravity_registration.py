"""Status callback dispatch into real Core; Native observation is modeled."""

import io
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

import git_harness.session as core
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import registration
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.processes import ProcessIdentity


@pytest.mark.parametrize("source", ["selected", "other", "empty"])
def test_status_refresh_keeps_frontend_selection_and_delegates_exact_input(
    workspace, processes, monkeypatch, capsys, source
):
    target = core.Target(workspace.work / ".sessions/chosen.json", workspace.work)
    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    selected_address = "localhost:12345"
    selected = core.NativeSession(
        "antigravity",
        "11111111-1111-4111-8111-111111111111",
        workspace.work,
        {"api_address": selected_address, "model_id": "fixture-model", "agent_state": "idle"},
        owner=core.RuntimeOwner("", identity),
    )
    adapter = Adapter()
    original = core.register(target, selected, adapter, 1)
    before = target.path.read_bytes()
    address = "localhost:12346" if source == "other" else selected_address
    native = replace(
        selected,
        session_id="22222222-2222-4222-8222-222222222222",
        endpoints={**selected.endpoints, "api_address": address},
    )
    origin = SimpleNamespace(target=target.path, cwd=workspace.work, api_address=address)
    result = None if source == "empty" else SimpleNamespace(session=native)
    captured, delegated, maps = [], [], []
    actual_register = registration.register
    original_adapter = HARNESSES["antigravity"]

    def publish(*args, **kwargs):
        maps.append((args[2], kwargs["adapters"]))
        result = actual_register(*args, **kwargs)
        captured.append(args[1])
        return result

    def parent(actual):
        assert (
            actual is origin and psutil.Process(identity.pid).create_time() == identity.created_at
        )
        return identity

    monkeypatch.setattr(registration, "register", publish)
    monkeypatch.setattr(registration.runtime, "_observe", lambda *args: (result, origin))
    monkeypatch.setattr(registration.runtime, "_parent_from_origin", parent)
    raw = b'{"unchanged":"user status input"}\n'
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(raw)))
    monkeypatch.setattr(
        "git_harness.history.synchronize", lambda *args: pytest.fail("bulk callback export")
    )
    monkeypatch.setattr(registration, "delegate", lambda *args: (delegated.append(args), 0)[1])
    assert registration.main(["--delegate", "fixture-status"]) == 0
    assert delegated == [("fixture-status", raw)]
    assert HARNESSES["antigravity"] is original_adapter
    descriptor = core.read_registration(target)
    assert descriptor["agent_id"] == original["agent_id"]
    assert not (target.runtime_directory / "owners.json").exists()
    output = capsys.readouterr()
    assert output.out == ""
    if source == "other":
        assert target.path.read_bytes() == before and not captured
        assert '"stage": "register"' in output.err
        assert '"result": "complete"' not in output.err
    elif source == "empty":
        assert core.action_endpoints(descriptor["antigravity"]) == {"api_address": selected_address}
        assert "session_id" not in descriptor["antigravity"]
        assert core.retained_native_sessions(target, "antigravity", selected.session_id)
        assert not captured and not maps
        assert '"result": "complete"' in output.err
    else:
        assert descriptor["antigravity"]["session_id"] == native.session_id
        assert len(captured) == len(maps) == 1
        assert captured[0].owner.process == identity
        assert captured[0].owner.agent_id == ""
        assert maps[0][1]["antigravity"] is maps[0][0]
        assert '"result": "complete"' in output.err


@pytest.mark.parametrize("event", ["status", "retired-stop"])
def test_actual_module_entry_dispatches_status_and_old_stop(workspace, event):
    import json
    import subprocess

    target = workspace.work / "module-entry.json"
    payload = b'{"synthetic":"exact unchanged Native input"}\n'
    if event == "retired-stop":
        argv = [sys.executable, "-I", "-B", "-m", registration.__name__, "--completed-turn"]
    else:
        script = """
import os, runpy, sys
from pathlib import Path
from types import SimpleNamespace
import psutil
from git_harness.harnesses.antigravity import runtime
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
cwd = Path.cwd()
identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
origin = SimpleNamespace(target=Path(sys.argv[1]), cwd=cwd, api_address="localhost:12345")
native = NativeSession("antigravity", "11111111-1111-4111-8111-111111111111", cwd,
                       {"api_address":"localhost:12345", "model_id":"fixture",
                        "agent_state":"idle"},
                       owner=RuntimeOwner("", identity))
runtime._observe = lambda payload, timeout: (SimpleNamespace(session=native), origin)
runtime._parent_from_origin = lambda captured: identity
sys.argv = ["native-status", "--delegate", "/bin/cat"]
runpy.run_module("git_harness.harnesses.antigravity.registration", run_name="__main__")
"""
        argv = [sys.executable, "-I", "-B", "-c", script, str(target)]
    result = subprocess.run(argv, input=payload, capture_output=True, timeout=3, check=False)
    assert result.returncode == 0
    if event == "retired-stop":
        assert result.stdout == b"{}\n" and result.stderr == b"" and not target.exists()
    else:
        assert result.stdout == payload
        assert json.loads(target.read_bytes())["antigravity"]["session_id"] == (
            "11111111-1111-4111-8111-111111111111"
        )
        assert b'"stage": "register", "result": "complete"' in result.stderr
