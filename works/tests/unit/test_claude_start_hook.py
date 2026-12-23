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
    registered_owner,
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
    payload = {"hook_event_name": "SessionStart", "session_id": SID, "cwd": str(workspace.work)}
    return SimpleNamespace(
        target=target,
        child=child,
        process=process,
        home=home,
        path=path,
        publish=publish,
        payload=payload,
        workspace=workspace,
    )


def test_no_channel_start_registers_actual_claude_without_ingress_and_reload_keeps_owner(
    native, monkeypatch
):
    monkeypatch.setattr(
        "git_harness.harnesses.claude.channel_server.Ingress",
        lambda *a: pytest.fail("startup created ingress"),
    )
    assert hooks.handle(json.dumps(native.payload).encode()) is None
    data = read_registration(native.target)
    owner, alive = registered_owner(native.target, data)
    assert data["harness"] == "claude" and data["claude"] == {"session_id": SID}
    assert data["codex"] == {"session_id": "previous"}
    assert alive is True and owner.process == ProcessIdentity(
        native.child.pid, native.process.create_time()
    )
    assert read_context.home(native_session(native.target, data)) == native.home
    # Only this same Native process/SID may retain its previously published endpoint.
    current = native_session(native.target, data)
    current = replace(
        current,
        endpoints={"url": "http://127.0.0.1:1234/existing"},
        history_context=read_context.encode(
            current, native.home, client_version="observed-release"
        ),
    )
    register(native.target, current, HARNESSES["claude"], 1)
    assert hooks.handle(json.dumps(native.payload).encode()) is None
    repeated = read_registration(native.target)
    assert (
        repeated["agent_id"] == owner.agent_id
        and repeated["claude"]["url"] == current.endpoints["url"]
    )
    assert native_session(native.target, repeated).history_context == current.history_context


@pytest.mark.parametrize("reload", [False, True])
def test_start_keeps_endpoint_published_before_hook_lock_acquisition(native, monkeypatch, reload):
    from contextlib import contextmanager

    from git_harness import session
    from git_harness.harnesses.claude.channel import endpoint

    if reload:
        hooks.handle(json.dumps(native.payload).encode())
        initial = native_session(native.target, read_registration(native.target))
    else:
        identity = ProcessIdentity(native.child.pid, native.process.create_time())
        runtime = channel_binding._runtime(
            native.target, native.workspace.work, native.home, SID, identity
        )
        initial = NativeSession(
            "claude", SID, native.workspace.work, owner=RuntimeOwner("", identity, runtime)
        )
        initial = replace(initial, history_context=read_context.encode(initial, native.home))
    url = (
        f"http://127.0.0.1:1234/claude-channel/v1/{native.child.pid}/"
        + native.process.create_time().hex()
        + "/"
        + "a" * 32
    )
    endpoint(url)
    actual_lock = session.mutation_lock
    published = []
    entering = False

    @contextmanager
    def publish_before_hook_lock(target, timeout):
        nonlocal entering
        if not entering:
            entering = True
            # A legal competing commit before the hook acquires the OS lock.
            # No concurrent writer may bypass a held lock or use a scheduling sleep.
            register(target, replace(initial, endpoints={"url": url}), HARNESSES["claude"], timeout)
            published.append(native_session(target, read_registration(target)))
        with actual_lock(target, timeout):
            yield

    monkeypatch.setattr(session, "mutation_lock", publish_before_hook_lock)
    monkeypatch.setattr(channel_binding, "mutation_lock", publish_before_hook_lock, raising=False)
    hooks.handle(json.dumps(native.payload).encode())
    assert len(published) == 1 and published[0].endpoints["url"] == url
    current = native_session(native.target, read_registration(native.target))
    assert current.owner == published[0].owner
    assert current.session_id == published[0].session_id
    assert current.history_context == published[0].history_context
    assert current.endpoints.get("url") == url


def test_actual_metadata_sid_change_keeps_label_and_old_end_cannot_borrow_generation(native):
    hooks.handle(json.dumps(native.payload).encode())
    current = native_session(native.target, read_registration(native.target))
    current = replace(
        current,
        history_context=read_context.encode(current, native.home, client_version="prior-release"),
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
    assert refreshed.owner.generation != current.owner.generation
    assert json.loads(refreshed.history_context)["session_id"] == NEXT
    assert (
        hooks.handle(json.dumps({**native.payload, "hook_event_name": "SessionEnd"}).encode())
        is None
    )
    assert read_registration(native.target) == second and native.child.poll() is None


def test_start_cannot_borrow_same_pid_sid_context_from_another_profile(native):
    hooks.handle(json.dumps(native.payload).encode())
    current = native_session(native.target, read_registration(native.target))
    foreign = native.home.parent / "another-profile"
    foreign.mkdir(mode=0o700)
    current = replace(
        current,
        owner=replace(
            current.owner,
            runtime_id=channel_binding._runtime(
                native.target, native.workspace.work, foreign, SID, current.owner.process
            ),
        ),
        history_context=read_context.encode(current, foreign, client_version="prior-release"),
        endpoints={"url": "http://127.0.0.1:1234/foreign"},
    )
    register(native.target, current, HARNESSES["claude"], 1)
    before = native.target.path.read_bytes()
    from git_harness.harnesses.claude.supervisor import OwnedUnknown

    with pytest.raises(OwnedUnknown, match="profile differs"):
        hooks.handle(json.dumps(native.payload).encode())
    assert native.target.path.read_bytes() == before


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
def test_sid_only_end_after_same_process_aba_cannot_stop_successor(native, processes, reload):
    import select
    from pathlib import Path

    from git_harness import processes as workers
    from git_harness.harnesses.claude import supervisor

    hooks.handle(json.dumps(native.payload).encode())
    original, environment = channel_binding.ending(SID, native.workspace.work, 1)
    for sid in (NEXT, SID):
        native.publish(sid)
        hooks.handle(json.dumps({**native.payload, "session_id": sid}).encode())
    if reload:
        hooks.handle(json.dumps(native.payload).encode())
    current = registered_owner(native.target, read_registration(native.target))[0]
    assert current.agent_id == original.owner.agent_id
    assert current.generation != original.owner.generation
    program = Path(__file__).resolve().parents[1] / "support/worker_program.py"
    child = processes.spawn([sys.executable, str(program), "--target", str(native.target.path)])
    assert select.select([child.stdout], [], [], 2)[0]
    assert json.loads(child.stdout.readline())["pid"] == child.pid
    before = native.target.path.read_bytes()
    assert channel_binding.ending(SID, native.workspace.work, 1) is None
    assert supervisor.finalize(original, HARNESSES, environment, checkpoint=False) is False
    assert (
        hooks.handle(json.dumps({**native.payload, "hook_event_name": "SessionEnd"}).encode())
        is None
    )
    assert native.target.path.read_bytes() == before
    assert workers.read_workers(native.target, "watchers")[0]["status"] == "running"
    workers.stop_workers(native.target, 2, expected_owner=current, adapters=HARNESSES)
    child.wait(timeout=2)


@pytest.mark.parametrize("mode", ["idle", "busy", "no-view", "changed", "wrong-target", "ended"])
def test_direct_probe_needs_current_metadata_and_exact_visible_input(native, monkeypatch, mode):
    from dataclasses import replace

    from git_harness.harnesses.base import Activity, ProbeRequest
    from git_harness.harnesses.claude import managed

    hooks.handle(json.dumps(native.payload).encode())
    current = native_session(native.target, read_registration(native.target))
    request = ProbeRequest(
        current, 1, expected_input="literal 世界", registration_path=native.target.path
    )
    calls = []

    def view(request, transport):
        calls.append(request.expected_input)
        if mode == "changed":
            native.publish(NEXT)
        return None if mode == "no-view" else object()

    monkeypatch.setattr(managed.observation, "capture_visible", view)
    if mode == "busy":
        data = json.loads(native.path.read_bytes())
        native.path.write_text(json.dumps({**data, "status": "busy"}))
    if mode == "wrong-target":
        request = replace(request, registration_path=native.target.path.with_name("other.json"))
    if mode == "ended":
        native.child.terminate()
        native.child.wait(timeout=2)
    result = managed.probe(request)
    expected = {"idle": Activity.IDLE, "busy": Activity.BUSY, "ended": Activity.OFFLINE}
    assert result.status == expected.get(mode, Activity.UNKNOWN)
    assert result.safe_terminal is (mode == "idle")
    assert calls == (["literal 世界"] if mode in {"idle", "no-view", "changed"} else [])
