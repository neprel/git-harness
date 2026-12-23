"""Real owner death/worker lease ordering and guarded canonical final checkpoint."""

import sys

import psutil
import pytest

from git_harness import processes as service
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SyncRequest,
    synchronize,
)
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
    registered_owner,
)
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


def assert_closed_worker(monitor):
    records = service.read_workers(monitor.spec.target, "timers")
    assert len(records) == 1
    record = service._record(records[0], "timers")
    proof = service._worker_state(monitor.spec.target, record)
    assert proof["state"] == "closed"
    path = monitor.spec.target.runtime_directory / f"worker-{proof['fingerprint']}.lock"
    with service._lease(path):
        pass  # Context/resource completion is distinct from this test process's exit.


def message(index):
    return PortableEvent(
        "fixture",
        Provenance("fixture", "source", index),
        EventKind.MESSAGE,
        MessageContent(f"message {index}"),
        Role.USER,
    )


@pytest.fixture
def context(workspace, processes, monkeypatch):
    for key, value in workspace.environment.items():
        monkeypatch.setenv(key, value)
    native = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    process = psutil.Process(native.pid)
    owner = RuntimeOwner("", service.ProcessIdentity(process.pid, process.create_time()), "native")
    adapter = HistoryHarness("fake", workspace.root / "native")
    adapter.create("A", [message(0)])
    adapter.active.add("A")
    target = Target(workspace.work / ".sessions/agent.json", workspace.work)
    register(target, NativeSession("fake", "A", workspace.work, owner=owner), adapter, 1)
    owner = registered_owner(target, read_registration(target))[0]
    spec = service.WorkerSpec(
        target, "timers", owner, {}, ("git-harness", "timer", "--every", "1h")
    )
    monitor = service.WorkerSession(spec, {"fake": adapter}, 1, 600)
    store = HistoryStore(target, Environment.from_environ(workspace.environment))
    return native, adapter, monitor, store, workspace.environment


@pytest.mark.parametrize("enabled", [True, False])
def test_owner_death_closes_own_lease_before_original_sync_and_keeps_history_opt_in(
    context, monkeypatch, enabled
):
    native, adapter, monitor, store, environment = context
    if enabled:
        synchronize(store, monitor.adapters, environment, SyncRequest(1))
    observed = []
    read = adapter.read_history

    def after_own_lease(request):
        assert_closed_worker(monitor)
        observed.append(request.session.session_id)
        return read(request)

    adapter.read_history = after_own_lease

    def run(_):
        adapter.append("A", message(1))
        native.terminate()
        native.wait()
        adapter.active.remove("A")
        # A later environment mutation must not alter the captured finalizer.
        monkeypatch.setenv("GIT_HARNESS_HISTORY_MAX_SIZE", "invalid later value")
        monitor.check_owner()

    try:
        with pytest.raises(GitHarnessError, match="owner changed"):
            service.run_foreground(monitor.spec, monitor.check, run, adapters=monitor.adapters)
    finally:
        monitor.finish()
    assert_closed_worker(monitor)
    if enabled:
        assert [e.content.text for e in store.snapshot().events] == ["message 0", "message 1"]
        assert observed == ["A"]
        monitor.finish()
        assert observed == ["A"]
    else:
        assert observed == [] and not store.root.exists()


@pytest.mark.parametrize("change", ["removed", "successor", "unknown", "manual"])
def test_removed_successor_unknown_and_manual_stop_do_not_checkpoint(context, monkeypatch, change):
    native, adapter, monitor, store, environment = context
    synchronize(store, monitor.adapters, environment, SyncRequest(1))
    before = store.index_path.read_bytes()

    def run(_):
        adapter.append("A", message(1))
        if change == "manual":
            return
        native.terminate()
        native.wait()
        adapter.active.remove("A")
        monitor.check_owner()

    try:
        if change == "manual":
            service.run_foreground(monitor.spec, monitor.check, run, adapters=monitor.adapters)
        else:
            with pytest.raises(GitHarnessError):
                service.run_foreground(monitor.spec, monitor.check, run, adapters=monitor.adapters)
    finally:
        if change == "removed":
            monitor.spec.target.path.unlink()
        elif change == "successor":
            data = read_registration(monitor.spec.target)
            data["agent_id"] = "successor"
            atomic_json(monitor.spec.target.path, data)
        elif change == "unknown":
            monkeypatch.setattr("git_harness.session.process_alive", lambda _: None)
        monitor.finish()
    assert store.index_path.read_bytes() == before
    assert_closed_worker(monitor)


def test_failed_final_sync_leaves_own_lease_closed_and_does_not_stop_other_workers(context, capsys):
    native, adapter, monitor, store, environment = context
    synchronize(store, monitor.adapters, environment, SyncRequest(1))
    before = store.index_path.read_bytes()

    def run(_):
        adapter.append("A", message(1))
        adapter.fail_reads.add("A")
        native.terminate()
        native.wait()
        monitor.check_owner()

    try:
        with pytest.raises(GitHarnessError):
            service.run_foreground(monitor.spec, monitor.check, run, adapters=monitor.adapters)
    finally:
        monitor.finish()
    assert store.index_path.read_bytes() == before
    assert_closed_worker(monitor)
    diagnostic = capsys.readouterr().err
    assert "original worker history checkpoint failed" in diagnostic
    assert "sensitive marker" not in diagnostic


@pytest.mark.parametrize("operation", ["stop", "gc", "register", "remove", "claude-start"])
@pytest.mark.parametrize("stop_before_finish", [False, True])
def test_closed_worker_final_checkpoint_is_not_blocked_by_stop_wait(
    context, processes, monkeypatch, stop_before_finish, operation
):
    import json
    import select
    import subprocess
    from pathlib import Path

    native, adapter, monitor, store, environment = context
    if operation == "remove":
        from git_harness import triggers
        from tests.unit.test_trigger_definitions import timer

        triggers.save(monitor.spec.target, "timers", "closing", timer(), monitor.spec.owner, 1)
    synchronize(store, monitor.adapters, environment, SyncRequest(1))
    script = """import json,sys
from pathlib import Path
sys.path[:0]=[sys.argv[1],str(Path(sys.argv[1])/'src')]
from git_harness import processes as service
from git_harness.errors import GitHarnessError
from git_harness.session import Target,read_registration,registered_owner
from tests.support.history_harness import HistoryHarness
target=Target(Path(sys.argv[2]),Path.cwd())
owner,_=registered_owner(target,read_registration(target))
adapter=HistoryHarness('fake',Path(sys.argv[3]))
adapter.active.add('A')
configuration=read_registration(target).get('triggers',{}).get('timers',{}).get('closing')
definition={'name':'closing','configuration':configuration} if configuration else None
spec=service.WorkerSpec(target,'timers',owner,configuration or {},
 ('fixture-worker',),definition=definition)
monitor=service.WorkerSession(spec,{'fake':adapter},0.2,600)
monitor.check()
import git_harness.history as history
original_sync=history.synchronize
def synchronize(*args,**kwargs):
 try:
  return original_sync(*args,**kwargs)
 except GitHarnessError as error:
  print('checkpoint-'+error.code,flush=True)
  raise
history.synchronize=synchronize
try:
 with service.worker(spec,lambda:None) as (record,duplicate):
  print(json.dumps({'id':record.identifier}),flush=True)
  sys.stdin.buffer.read(1)
  adapter.active.remove('A')
  monitor.check_owner()
except GitHarnessError:
 pass
print('closed-context',flush=True)
sys.stdin.buffer.read(1)
monitor.finish()
"""
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            script,
            str(Path(__file__).resolve().parents[2]),
            str(monitor.spec.target.path),
            str(adapter.root.parent),
        ],
        stdin=subprocess.PIPE,
    )
    assert select.select([child.stdout], [], [], 3)[0]
    record = json.loads(child.stdout.readline())
    adapter.append("A", message(1))
    native.terminate()
    native.wait(timeout=2)
    child.stdin.write(b"x")
    child.stdin.flush()
    assert select.select([child.stdout], [], [], 3)[0]
    assert child.stdout.readline() == b"closed-context\n"
    original_wait = psutil.Process.wait

    def wait(process, timeout=None):
        if process.pid == child.pid:
            child.stdin.write(b"x")
            child.stdin.flush()
        return original_wait(process, timeout=timeout)

    def complete_operation():
        target = monitor.spec.target
        if operation == "stop":
            assert service.stop_workers(target, 2, expected_owner=monitor.spec.owner) == [
                record["id"]
            ]
        elif operation == "gc":
            from git_harness import worker_gc

            with monkeypatch.context() as patch:
                patch.setattr(worker_gc.psutil, "process_iter", lambda attrs: iter(()))
                # This synthetic worker's parser is outside the lock-order concern.
                patch.setattr(worker_gc, "worker_arguments", lambda argv: ["timer"])
                result = worker_gc.collect(2, target)
            assert result.cleaned == [record["id"]] and not result.failed and not result.skipped
        elif operation == "remove":
            assert triggers.remove(target, "timers", "closing", 2)
        else:
            from git_harness.session import native_session

            with monkeypatch.context() as patch:
                patch.setitem(
                    processes.workspace.environment, "GIT_HARNESS_DIR", target.path.parent.name
                )
                successor = processes.spawn(
                    [sys.executable, "-I", "-c", "import threading;threading.Event().wait()"]
                )
            identity = service.ProcessIdentity(
                successor.pid, psutil.Process(successor.pid).create_time()
            )
            if operation == "register":
                adapter.create("B")
                register(
                    target,
                    NativeSession(
                        "fake",
                        "B",
                        target.launch_directory,
                        owner=RuntimeOwner("", identity, "next"),
                    ),
                    adapter,
                    2,
                    adapters=monitor.adapters,
                )
            else:
                import uuid
                from types import SimpleNamespace

                from git_harness.harnesses.claude import channel_binding

                with monkeypatch.context() as patch:
                    patch.setattr(
                        channel_binding, "_process", lambda pid: psutil.Process(successor.pid)
                    )
                    patch.setattr(channel_binding.os, "getppid", lambda: successor.pid)
                    patch.setattr(
                        channel_binding.metadata,
                        "observe",
                        lambda *a: SimpleNamespace(created_at=identity.created_at),
                    )
                    channel_binding.starting(str(uuid.uuid4()), target.launch_directory, 2)
            current = native_session(target, read_registration(target))
            assert current.owner.process == identity
            assert current.owner.generation != monitor.spec.owner.generation
            assert current.owner.agent_id == monitor.spec.owner.agent_id

    if stop_before_finish:
        with monkeypatch.context() as patch:
            patch.setattr(psutil.Process, "wait", wait)
            complete_operation()
    else:
        child.stdin.write(b"x")
        child.stdin.flush()
        child.wait(timeout=2)
        complete_operation()
    assert child.wait(timeout=2) == 0
    stdout, stderr = child.communicate()
    if stop_before_finish and stdout:
        assert stdout == b"checkpoint-lock_timeout\n"
        assert b"original worker history checkpoint failed" in stderr
    else:
        assert stdout == stderr == b""
    assert [event.content.text for event in store.snapshot().events] == ["message 0", "message 1"]
