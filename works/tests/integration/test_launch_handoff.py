"""Captured real Python descendants replace the retired persisted launch handoff."""

import json
import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import launch, session
from git_harness.harnesses.base import DiscoverResult
from git_harness.processes import ProcessIdentity

pytestmark = pytest.mark.integration


def test_real_descendant_discovery_rejects_sibling_and_preserves_previous_ids(
    workspace, processes, monkeypatch
):
    code = (
        "import subprocess,sys,psutil,json;"
        "p=subprocess.Popen([sys.executable,'-c','import threading;threading.Event().wait()']);"
        "print(json.dumps({'pid':p.pid,'created_at':psutil.Process(p.pid).create_time()}),flush=True);"
        "sys.stdin.read()"
    )
    parent = processes.spawn([sys.executable, "-c", code], stdin=subprocess.PIPE)
    descendant = ProcessIdentity(**json.loads(parent.stdout.readline()))
    root = ProcessIdentity(parent.pid, psutil.Process(parent.pid).create_time())
    sibling = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    foreign = ProcessIdentity(sibling.pid, psutil.Process(sibling.pid).create_time())
    assert launch._associated(session.RuntimeOwner("", descendant), root)
    assert not launch._associated(session.RuntimeOwner("", foreign), root)
    assert not launch._associated(session.RuntimeOwner("", replace(descendant, created_at=1)), root)

    target = session.Target(workspace.work / "agent.json", workspace.work)
    before = {"agent_id": "keep-logical", "harness": "alpha", "alpha": {"session_id": "A"}}
    session.atomic_json(target.path, before)
    native = session.NativeSession(
        "beta", "B", workspace.work, owner=session.RuntimeOwner("", descendant)
    )
    calls = []

    def discover(request):
        calls.append(request)
        assert request.registration_path == target.path
        if request.launch_process is not None:
            assert request.launch_process == root
        return DiscoverResult(native, ("captured actual Python descendant",))

    observed = launch.wait_registration(
        target,
        before,
        SimpleNamespace(harness="beta", session_id="B"),
        parent,
        root,
        adapters={"beta": SimpleNamespace(name="beta", discover=discover)},
        environment=workspace.environment,
        timeout=1,
    )
    assert observed.owner.process == descendant and observed.owner.agent_id == "keep-logical"
    assert session.read_registration(target) == {
        **before,
        "harness": "beta",
        "beta": {"session_id": "B", "history_cwd": str(native.launch_directory)},
    }
    assert calls[0].launch_process == root and calls[-1].launch_process is None
    assert not (target.runtime_directory / "owners.json").exists()
    assert not (target.runtime_directory / "launch.json").exists()

    # The public parent-capture path must also refuse the actual sibling before
    # any publication; checking the ancestry helper alone is not sufficient.
    other_target = session.Target(workspace.work / "other.json", workspace.work)
    unchanged = target.path.read_bytes()

    def foreign_discover(request):
        assert request.registration_path == other_target.path
        parent.stdin.close()
        parent.stdin = None
        return DiscoverResult(
            replace(native, owner=session.RuntimeOwner("", foreign)),
            ("actual sibling is not this launch",),
        )

    with monkeypatch.context() as patch:
        patch.setattr(
            session, "register", lambda *args, **kwargs: pytest.fail("sibling publication")
        )
        refused = launch.wait_registration(
            other_target,
            None,
            SimpleNamespace(harness="beta", session_id="B"),
            parent,
            root,
            adapters={"beta": SimpleNamespace(name="beta", discover=foreign_discover)},
            environment=workspace.environment,
            timeout=1,
        )
    assert refused is None and not other_target.path.exists()
    assert target.path.read_bytes() == unchanged and sibling.poll() is None
    assert parent.wait(timeout=2) == 0
