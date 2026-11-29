"""Real Core checkpoint/resume planning with synthetic SDK and an owned Python PID."""

import json
import sys
from dataclasses import replace

import psutil
import pytest

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import LaunchRequest, ReadHistoryRequest
from git_harness.harnesses.pi import launch
from git_harness.history import (
    HistoryConflict,
    HistoryStore,
    SourceIdentity,
    SyncRequest,
    synchronize,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import Target, native_session, register, registered_owner
from tests.unit.test_pi_managed import scope as scope

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("inactive_branch", [False, True])
def test_ended_writer_checkpoint_preserves_known_branch_and_gates_cold_resume(
    scope,
    processes,
    workspace,
    inactive_branch,
):
    session, value, file, calls = scope
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(30)"])
    process = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=process))
    value["pid"] = child.pid
    if inactive_branch:
        extra = {
            "type": "message",
            "id": "00000006",
            "parentId": None,
            "timestamp": "2026-01-01T00:00:00.000Z",
            "message": {"role": "user", "content": "inactive branch", "timestamp": 1767225600000},
        }
        file.write_bytes(
            file.read_bytes() + json.dumps(extra, separators=(",", ":")).encode() + b"\n"
        )
    adapter = HARNESSES["pi"]
    target = Target(workspace.work / "selected.json", workspace.work)
    data = register(target, session, adapter, 2)
    owner = registered_owner(target, data)[0]
    session = native_session(target, data, owner)
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    snapshot = store.snapshot()
    cursor = snapshot.sessions[SourceIdentity("pi", session.session_id).key].cursor
    assert cursor.branch_head == "00000005"
    assert cursor.last_record_id == ("00000006" if inactive_branch else "00000005")
    original = file.read_bytes(), store.index_path.read_bytes()
    child.terminate()
    child.wait(timeout=2)
    observed = len(calls)
    cold = adapter.read_history(ReadHistoryRequest(session, 2, cursor))
    assert cold.cursor == cursor and not cold.events
    request = LaunchRequest(workspace.work, target.path, workspace.environment, session.session_id)
    if inactive_branch:
        with pytest.raises(HistoryConflict, match="captured active branch"):
            launch.route(request)
    else:
        cwd, environment, selected_file = launch.route(request)
        assert cwd == workspace.work and selected_file == file
        assert environment[launch.native.REGISTRATION] == str(target.path)
    assert len(calls) == observed  # No SDK query, client initialization or inference.
    assert (file.read_bytes(), store.index_path.read_bytes()) == original


@pytest.mark.parametrize("backend_state", ["ended", "live", "unknown", "missing", "malformed"])
def test_former_backend_survives_b_registration_and_reload(
    scope, processes, workspace, monkeypatch, backend_state
):
    from git_harness.activation import Budget
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.base import ProbeRequest
    from git_harness.harnesses.pi import activity, read_context, registration
    from git_harness.launch import inactive
    from git_harness.session import local_boot, retained_native_sessions

    session, value, file, _ = scope
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(30)"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=identity))
    if backend_state != "missing":
        session = replace(
            session, history_context=read_context.with_backend(session, identity, local_boot())
        )
    value["pid"] = child.pid
    adapter = HARNESSES["pi"]
    target = Target(workspace.work / "selected.json", workspace.work)
    data = register(target, session, adapter, 2)
    session = native_session(target, data, registered_owner(target, data)[0])
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    checkpoint = store.snapshot().sessions[SourceIdentity("pi", session.session_id).key]
    child.terminate()
    child.wait(timeout=2)

    # Same-SID resume must keep the original opaque context, including its first
    # backend. Current replacement evidence is separate from that stable value.
    replacement = replace(
        session, owner=replace(session.owner, process=ProcessIdentity(12345, 2.0))
    )
    replacement = replace(
        replacement,
        history_context=read_context.with_backend(
            replacement, replacement.owner.process, local_boot()
        ),
    )
    assert (
        registration.captured_origin(target, replacement, Budget(2)).history_context
        == checkpoint.history_context
    )

    # A different Pi SID takes the one configured target, then reloads. The Core
    # per-harness context and immediate prior owner now both describe B, not A.
    sid_b = "22222222-2222-4222-8222-222222222222"
    base_b = replace(
        session, session_id=sid_b, owner=replace(scope[0].owner, runtime_id="pi:" + sid_b)
    )
    origin = read_context.decode(session)
    base_b = replace(
        base_b,
        history_context=read_context.encode(
            base_b,
            agent_dir=origin["agent_directory"],
            session_file=file.parent / "b.jsonl",
            session_dir=file.parent,
        ),
    )
    register(target, base_b, adapter, 2)
    register(target, base_b, adapter, 2)
    assert all(ref.session_id == sid_b for ref in retained_native_sessions(target, "pi"))
    value.update(
        session_id=sid_b, pid=base_b.owner.process.pid, session_file=str(file.parent / "b.jsonl")
    )
    former = replace(session, owner=None, history_context=checkpoint.history_context)
    if backend_state in {"live", "unknown"}:
        actual = activity.process_alive
        monkeypatch.setattr(
            activity,
            "process_alive",
            lambda pid: (
                (True if backend_state == "live" else None) if pid == identity else actual(pid)
            ),
        )
    elif backend_state == "malformed":
        context = json.loads(former.history_context)
        context["backend"]["process"]["created_at"] = True
        former = replace(former, history_context=json.dumps(context))
    result = adapter.probe(ProbeRequest(former, 2, registration_path=target.path))
    assert result.available is (False if backend_state == "ended" else None)
    if backend_state == "ended":
        inactive(former, {"pi": adapter}, 2, registration_path=target.path)
        # A positive A death cannot excuse an unresolved current replacement.
        value["pid"] += 1
        assert (
            adapter.probe(ProbeRequest(former, 2, registration_path=target.path)).available is None
        )
    with pytest.raises(GitHarnessError, match="activity is unknown"):
        inactive(former, {"pi": adapter}, 2, registration_path=target.path)


def test_actual_core_restores_missing_ended_source_to_fresh_pi_and_reuses(
    scope, processes, workspace
):
    from git_harness.harnesses.base import MissingHistory, ProbeRequest
    from git_harness.harnesses.pi import read_context
    from git_harness.session import local_boot

    session, value, file, calls = scope
    adapter = HARNESSES["pi"]
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(30)"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=identity))
    session = replace(
        session, history_context=read_context.with_backend(session, identity, local_boot())
    )
    value["pid"] = child.pid
    target = Target(workspace.work / "selected.json", workspace.work)
    data = register(target, session, adapter, 2)
    session = native_session(target, data, registered_owner(target, data)[0])
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    checkpoint = store.snapshot().sessions[SourceIdentity("pi", session.session_id).key]
    original = file.read_bytes()
    child.terminate()
    child.wait(timeout=2)
    observed = len(calls)
    former = replace(session, owner=None)
    assert (
        adapter.read_history(ReadHistoryRequest(former, 2, checkpoint.cursor)).cursor
        == checkpoint.cursor
    )
    preserved = file.with_suffix(".preserved")
    file.rename(preserved)  # Keep fixture bytes; emulate a missing exact native source.
    assert isinstance(
        adapter.read_history(ReadHistoryRequest(session, 2, checkpoint.cursor)), MissingHistory
    )
    assert isinstance(
        adapter.read_history(ReadHistoryRequest(former, 2, checkpoint.cursor)), MissingHistory
    )
    result = synchronize(
        store, {"pi": adapter}, workspace.environment, SyncRequest(2, harness="pi")
    )
    assert result.target_session_id != session.session_id
    snapshot = store.snapshot()
    imported = snapshot.sessions[SourceIdentity("pi", result.target_session_id).key]
    receiving = replace(
        former, session_id=result.target_session_id, history_context=imported.history_context
    )
    receiving_file = read_context.decode(receiving)["session_file"]
    assert receiving_file != file and receiving_file.is_file()
    assert (
        adapter.probe(ProbeRequest(receiving, 2, registration_path=target.path)).available is False
    )
    again = synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, harness="pi"))
    assert again.target_session_id == result.target_session_id
    assert not file.exists() and preserved.read_bytes() == original
    assert len(calls) == observed  # Cold restore does not query or launch native SDK.
