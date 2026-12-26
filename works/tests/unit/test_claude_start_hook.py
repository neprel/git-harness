"""Actual owned Python process and PID publication stand in for Native, without a client."""

import io
import json
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.claude import channel_binding, hooks, metadata, read_context, storage
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    native_session,
    read_registration,
    register,
)

SID = "11111111-1111-4111-8111-111111111111"
NEXT = "22222222-2222-4222-8222-222222222222"


@pytest.fixture
def native(workspace, processes, monkeypatch, fake_harness):
    workspace.environment.update(GIT_HARNESS_DIR="selected", GIT_HARNESS_FILE="custom.json")
    target = Target(workspace.work / "selected/custom.json", workspace.work)
    old = processes.spawn([sys.executable, "-c", "import threading; threading.Event().wait()"])
    prior = psutil.Process(old.pid)
    fake_harness.name = "codex"
    register(
        target,
        NativeSession(
            "codex",
            "previous",
            workspace.work,
            owner=RuntimeOwner("", ProcessIdentity(prior.pid, prior.create_time())),
        ),
        fake_harness,
        1,
    )
    old.terminate()
    old.wait(timeout=2)
    child = processes.spawn(
        [
            sys.executable,
            "-c",
            "import sys, threading; print('ready', flush=True); threading.Event().wait()",
        ]
    )
    # Publish only after the intended child program has actually entered its
    # waiting state, rather than during process entry/startup observations.
    assert child.stdout.readline() == b"ready\n"
    process = psutil.Process(child.pid)
    home = storage.native_home(workspace.environment)
    directory = home / "sessions"
    directory.mkdir()
    path = directory / f"{child.pid}.json"

    def publish(sid):
        path.write_text(
            json.dumps(
                {
                    "pid": child.pid,
                    "sessionId": sid,
                    "kind": "interactive",
                    "entrypoint": "cli",
                    "cwd": str(workspace.work),
                    "pidDomain": metadata.pid_domain(),
                    "status": "idle",
                }
            )
        )
        path.chmod(0o600)

    publish(SID)
    monkeypatch.setattr(channel_binding.os, "getppid", lambda: child.pid)
    payload = {
        "hook_event_name": "SessionStart",
        "session_id": SID,
        "cwd": str(workspace.work),
        "source": "startup",
    }
    identity = ProcessIdentity(child.pid, process.create_time())

    def capture():
        data = read_registration(target)
        selected = NativeSession(
            "claude", SID, workspace.work, owner=RuntimeOwner(data["agent_id"], identity)
        )
        return replace(selected, history_context=read_context.encode(selected, home))

    return SimpleNamespace(
        target=target,
        capture=capture,
        child=child,
        process=process,
        home=home,
        path=path,
        publish=publish,
        payload=payload,
        workspace=workspace,
    )


def test_late_no_channel_start_keeps_complete_managed_context_without_ingress(native, monkeypatch):
    current = native.capture()
    current = replace(
        current,
        history_context=read_context.encode(
            current,
            native.home,
            client_version="2.1.358",
        ),
    )
    register(native.target, current, HARNESSES["claude"], 1)
    monkeypatch.setattr(
        "git_harness.harnesses.claude.inbox.socket.socket",
        lambda *a: pytest.fail("startup created ingress"),
    )
    assert hooks.handle(json.dumps(native.payload).encode()) is None
    data = read_registration(native.target)
    from git_harness.session import action_endpoints

    assert data["harness"] == "claude" and data["claude"]["session_id"] == SID
    assert action_endpoints(data["claude"]) == {}
    assert data["codex"] == {
        "session_id": "previous",
        "history_cwd": str(current.launch_directory),
    }
    assert native_session(native.target, data).owner is None
    assert native_session(native.target, data).history_context == read_context.encode(
        current,
        native.home,
    )
    assert hooks.handle(json.dumps(native.payload).encode()) is None
    assert read_registration(native.target) == data
    assert native_session(native.target, data).history_context == read_context.encode(
        current,
        native.home,
    )


def test_actual_metadata_sid_change_keeps_label_and_old_end_cannot_borrow_resources(native):
    current = native.capture()
    current = replace(
        current,
        history_context=read_context.encode(current, native.home, client_version="2.1.358"),
    )
    register(
        native.target,
        replace(current, endpoints={"url": "http://127.0.0.1:1234/prior"}),
        HARNESSES["claude"],
        1,
    )
    first = read_registration(native.target)
    native.publish(NEXT)
    hooks.handle(json.dumps({**native.payload, "session_id": NEXT}).encode())
    second = read_registration(native.target)
    assert second["claude"]["session_id"] == NEXT and second["agent_id"] == first["agent_id"]
    assert "url" not in second["claude"]
    refreshed = native_session(native.target, second)
    assert refreshed.history_context != current.history_context
    assert refreshed.owner is None and current.owner.process.pid == native.child.pid
    assert json.loads(refreshed.history_context)["session_id"] == NEXT
    assert (
        hooks.handle(json.dumps({**native.payload, "hook_event_name": "SessionEnd"}).encode())
        is None
    )
    assert read_registration(native.target) == second and native.child.poll() is None


def test_foreign_read_origin_is_preserved_without_becoming_current_profile_or_startup_veto(native):
    hooks.handle(json.dumps(native.payload).encode())
    current = native.capture()
    foreign = native.home.parent / "another-profile"
    foreign.mkdir(mode=0o700)
    current = replace(
        current,
        history_context=read_context.encode(current, foreign, client_version="2.1.358"),
        endpoints={"url": "http://127.0.0.1:1234/foreign"},
    )
    register(native.target, current, HARNESSES["claude"], 1)
    before = native.target.path.read_bytes()
    assert hooks.handle(json.dumps(native.payload).encode()) is None
    after = read_registration(native.target)
    assert after["agent_id"] == json.loads(before)["agent_id"]
    assert "socket" not in after["claude"] and "url" not in after["claude"]
    from git_harness import history_origins

    homes = {
        read_context.home(saved)
        for saved in history_origins.load(native.target)
        if saved.harness == "claude" and saved.session_id == SID
    }
    assert homes == {native.home, foreign}


def test_missing_actual_pid_metadata_reports_helper_error_without_registration(
    native, monkeypatch, capsys
):
    before = native.target.path.read_bytes()
    native.path.unlink()
    monkeypatch.setattr(
        sys, "stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(native.payload).encode()))
    )
    assert hooks.main() == 1
    assert native.target.path.read_bytes() == before and native.child.poll() is None
    output = capsys.readouterr()
    assert output.out == "" and "unverified" in output.err


@pytest.mark.parametrize("reload", [False, True])
def test_sid_only_end_after_same_process_aba_cannot_stop_successor(
    native,
    processes,
    monkeypatch,
    reload,
):
    import select
    from pathlib import Path

    from git_harness import processes as workers

    hooks.handle(json.dumps(native.payload).encode())
    for sid in (NEXT, SID):
        native.publish(sid)
        hooks.handle(json.dumps({**native.payload, "session_id": sid}).encode())
    if reload:
        hooks.handle(json.dumps(native.payload).encode())
    program = Path(__file__).resolve().parents[1] / "support/worker_program.py"
    from tests.support.worker_program import native_arguments

    captured = native.capture()
    child = processes.spawn(
        [
            sys.executable,
            str(program),
            "--target",
            str(native.target.path),
            *native_arguments(captured),
        ]
    )
    assert select.select([child.stdout], [], [], 2)[0]
    report = json.loads(child.stdout.readline())
    assert report["pid"] == child.pid
    before = native.target.path.read_bytes()
    with monkeypatch.context() as forbidden:

        def fail(*a, **kw):
            pytest.fail("End callback borrowed today's Native or worker authority")

        forbidden.setattr(workers, "stop_workers", fail)
        forbidden.setattr(channel_binding, "registered_owner", fail, raising=False)
        forbidden.setattr(channel_binding, "native_session", fail, raising=False)
        assert (
            hooks.handle(
                json.dumps(
                    {
                        **native.payload,
                        "hook_event_name": "SessionEnd",
                    }
                ).encode()
            )
            is None
        )
    assert native.target.path.read_bytes() == before
    assert workers.read_workers(native.target, "watchers")[0]["status"] == "running"
    workers.stop_workers(native.target, 2, watcher=report["id"], adapters=HARNESSES)
    child.wait(timeout=2)


@pytest.mark.parametrize("mode", ["idle", "busy", "no-view", "changed", "wrong-target", "ended"])
def test_direct_probe_uses_native_metadata_without_terminal_permission(native, monkeypatch, mode):
    from dataclasses import replace

    from git_harness.harnesses.base import Activity, ProbeRequest
    from git_harness.harnesses.claude import managed, observation

    hooks.handle(json.dumps(native.payload).encode())
    current = native.capture()
    request = ProbeRequest(
        current, 1, expected_input="literal 世界", registration_path=native.target.path
    )
    monkeypatch.setattr(
        observation, "capture_visible", lambda *a: pytest.fail("terminal readiness attempted")
    )
    if mode == "changed":
        native.publish(NEXT)
    if mode == "busy":
        data = json.loads(native.path.read_bytes())
        native.path.write_text(json.dumps({**data, "status": "busy"}))
    if mode == "wrong-target":
        request = replace(request, registration_path=native.target.path.with_name("other.json"))
    if mode == "ended":
        native.child.terminate()
        native.child.wait(timeout=2)
    result = managed.probe(request)
    expected = {"busy": Activity.BUSY, "ended": Activity.OFFLINE}
    assert result.status == expected.get(mode, Activity.UNKNOWN)
    assert not result.safe_terminal
