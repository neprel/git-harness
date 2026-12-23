"""Status callback dispatch into real Core; native observation is a modeled boundary."""

import io
import sys
from dataclasses import asdict
from types import SimpleNamespace

import psutil
import pytest

import git_harness.session as core
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import checkpoint, registration
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.processes import ProcessIdentity
from tests.support.history_harness import HistoryHarness


@pytest.mark.parametrize("previous_available", [False, None, True])
def test_status_handoff_uses_previous_adapter_and_keeps_refusals(
    workspace, processes, monkeypatch, capsys, previous_available
):
    target = core.Target(workspace.work / ".sessions/chosen.json", workspace.work)
    previous_adapter = HistoryHarness("previous", workspace.root / "native")
    monkeypatch.setitem(HARNESSES, previous_adapter.name, previous_adapter)
    old = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    old_identity = ProcessIdentity(old.pid, psutil.Process(old.pid).create_time())
    core.register(
        target,
        core.NativeSession(
            "previous",
            "old-session",
            workspace.work,
            owner=core.RuntimeOwner("", old_identity, "previous-runtime"),
        ),
        previous_adapter,
        1,
    )
    old.terminate()
    old.wait()
    previous = core.read_registration(target)
    before = target.path.read_bytes()
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    native = core.NativeSession(
        "antigravity",
        "11111111-1111-4111-8111-111111111111",
        workspace.work,
        owner=core.RuntimeOwner("", identity, "modeled-native-callback"),
    )
    parent = psutil.Process()
    core.atomic_json(
        target.runtime_directory / "launch.json",
        {
            "version": 1,
            "boot": core.local_boot(),
            "previous": core._digest(previous),
            "harness": "antigravity",
            "session_id": native.session_id,
            "child": asdict(identity),
            "parent": asdict(ProcessIdentity(parent.pid, parent.create_time())),
        },
    )
    calls, captures, delegates, failures, maps = [], [], [], [], []
    actual_register = registration.register
    original_own_adapter = HARNESSES["antigravity"]

    def publish(*args, **kwargs):
        maps.append((args[2], kwargs.get("adapters", {})))
        try:
            return actual_register(*args, **kwargs)
        except GitHarnessError as error:
            failures.append(error.exit_code)
            raise

    monkeypatch.setattr(registration, "register", publish)

    def old_probe(request):
        calls.append(request)
        assert request.session.harness == "previous"
        assert request.session.session_id == "old-session"
        assert request.registration_path == target.path
        return ProbeResult(
            previous_available,
            Activity.OFFLINE
            if previous_available is False
            else Activity.UNKNOWN
            if previous_available is None
            else Activity.BUSY,
            "synthetic previous backend",
        )

    monkeypatch.setattr(previous_adapter, "probe", old_probe)
    monkeypatch.setattr(
        registration.runtime, "_observe", lambda *args: (SimpleNamespace(session=native), None)
    )
    monkeypatch.setattr(registration.runtime, "context", lambda *args: {"target": str(target.path)})
    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"{}")))
    monkeypatch.setattr(checkpoint, "capture", lambda *args: captures.append(args))
    monkeypatch.setattr(checkpoint, "after_status", lambda *args, **kwargs: None)
    monkeypatch.setattr(registration, "delegate", lambda *args: (delegates.append(args), 0)[1])
    assert registration.main(["--delegate", "fixture-status"]) == 0
    assert delegates == [("fixture-status", b"{}")]
    assert len(calls) >= 1
    assert HARNESSES["antigravity"] is original_own_adapter
    assert len(maps) == 1 and maps[0][1]["previous"] is previous_adapter
    assert maps[0][1]["antigravity"] is maps[0][0]
    if previous_available is False:
        descriptor = core.read_registration(target)
        assert descriptor["harness"] == "antigravity"
        assert descriptor["previous"]["session_id"] == "old-session"
        assert descriptor["antigravity"]["session_id"] == native.session_id
        assert len(captures) == 1 and failures == []
        assert captures[0][0].owner == core.registered_owner(target, descriptor)[0]
        assert captures[0][0].owner.generation
        assert '"result": "complete"' in capsys.readouterr().err
    else:
        assert target.path.read_bytes() == before
        assert captures == []
        assert failures == [5 if previous_available is None else 6]
        assert '"stage": "register"' in capsys.readouterr().err
