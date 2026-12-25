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
from git_harness.session import Target, atomic_json, native_session, register
from tests.unit.test_pi_managed import scope as scope

pytestmark = pytest.mark.integration


def register_legacy_origin(target, session, adapter):
    """Model an existing released read binding, never a new runtime publication."""
    atomic_json(
        target.path,
        {
            "agent_id": "keep-logical",
            "harness": "pi",
            "pi": {"session_id": session.session_id, "socket": session.endpoints["socket"]},
        },
    )
    target.runtime_directory.mkdir(mode=0o700, exist_ok=True)
    atomic_json(
        target.runtime_directory / "owners.json",
        {
            "version": 2,
            "target": str(target.path),
            "bindings": [
                {
                    "harness": "pi",
                    "session_id": session.session_id,
                    "launch_directory": str(session.launch_directory),
                    "history_context": session.history_context,
                }
            ],
        },
    )
    return register(target, session, adapter, 2)


@pytest.fixture
def cold_scope(scope, monkeypatch):
    from git_harness.harnesses.pi import protocol

    exchange = protocol.exchange

    def owned_exchange(selected, operation, timeout, **options):
        # Retain the real transport's preflight before the synthetic SDK reply.
        # An ended exact owner cannot keep answering through this fixture.
        protocol._owner(selected)
        return exchange(selected, operation, timeout, **options)

    monkeypatch.setattr(protocol, "exchange", owned_exchange)
    return scope


@pytest.mark.parametrize("inactive_branch", [False, True])
def test_legacy_ended_writer_checkpoint_preserves_branch_and_gates_cold_resume(
    scope,
    processes,
    workspace,
    inactive_branch,
    monkeypatch,
):
    session, value, file, calls = scope
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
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
    from git_harness.harnesses.pi import read_context
    from git_harness.session import local_boot

    session = replace(
        session, history_context=read_context.with_backend(session, process, local_boot())
    )
    data = register_legacy_origin(target, session, adapter)
    owner = replace(session.owner, agent_id=data["agent_id"])
    session = native_session(target, data, owner)
    from git_harness.harnesses.base import DiscoverResult

    monkeypatch.setattr(
        adapter,
        "discover",
        lambda request: DiscoverResult(session, ("captured actual Python SDK owner",)),
    )
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    snapshot = store.snapshot()
    cursor = snapshot.sessions[SourceIdentity("pi", session.session_id).key].cursor
    assert cursor.branch_head == "00000005"
    assert cursor.last_record_id == ("00000006" if inactive_branch else "00000005")
    original = file.read_bytes(), store.index_path.read_bytes()
    child.terminate()
    child.wait()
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
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.base import ProbeRequest
    from git_harness.harnesses.pi import read_context, registration
    from git_harness.launch import inactive
    from git_harness.runtime import Budget
    from git_harness.session import local_boot, retained_native_sessions

    session, value, file, _ = scope
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=identity))
    if backend_state != "missing":
        session = replace(
            session, history_context=read_context.with_backend(session, identity, local_boot())
        )
    value["pid"] = child.pid
    adapter = HARNESSES["pi"]
    target = Target(workspace.work / "selected.json", workspace.work)
    data = register_legacy_origin(target, session, adapter)
    session = native_session(target, data, replace(session.owner, agent_id=data["agent_id"]))
    from git_harness.harnesses.base import DiscoverResult

    monkeypatch.setattr(
        adapter,
        "discover",
        lambda request: DiscoverResult(session, ("captured actual Python SDK owner",)),
    )
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    checkpoint = store.snapshot().sessions[SourceIdentity("pi", session.session_id).key]
    child.terminate()
    child.wait()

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
    base_b = replace(session, session_id=sid_b, owner=scope[0].owner)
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
    assert {ref.session_id for ref in retained_native_sessions(target, "pi")} == {
        session.session_id,
        sid_b,
    }
    value.update(
        session_id=sid_b, pid=base_b.owner.process.pid, session_file=str(file.parent / "b.jsonl")
    )
    former = replace(session, owner=None, history_context=checkpoint.history_context)
    if backend_state == "malformed":
        context = json.loads(former.history_context)
        context["backend"]["process"]["created_at"] = True
        former = replace(former, history_context=json.dumps(context))
    result = adapter.probe(ProbeRequest(former, 2, registration_path=target.path))
    # A saved old backend, including a positively ended one, is no live action query.
    assert result.available is None
    with pytest.raises(GitHarnessError, match="activity is unknown"):
        inactive(former, {"pi": adapter}, 2, registration_path=target.path)


def test_actual_core_restores_missing_ended_source_to_fresh_pi_and_reuses(
    cold_scope, processes, workspace, monkeypatch
):
    from git_harness.harnesses.base import MissingHistory, ProbeRequest
    from git_harness.harnesses.pi import read_context
    from git_harness.session import local_boot

    session, value, file, calls = cold_scope
    adapter = HARNESSES["pi"]
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=identity))
    session = replace(
        session, history_context=read_context.with_backend(session, identity, local_boot())
    )
    value["pid"] = child.pid
    target = Target(workspace.work / "selected.json", workspace.work)
    data = register_legacy_origin(target, session, adapter)
    session = native_session(target, data, replace(session.owner, agent_id=data["agent_id"]))
    from git_harness.harnesses.base import DiscoverResult

    monkeypatch.setattr(
        adapter,
        "discover",
        lambda request: DiscoverResult(session, ("captured actual Python SDK owner",)),
    )
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    checkpoint = store.snapshot().sessions[SourceIdentity("pi", session.session_id).key]
    original = file.read_bytes()
    child.terminate()
    child.wait()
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
        adapter.probe(ProbeRequest(receiving, 2, registration_path=target.path)).available is None
    )
    again = synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, harness="pi"))
    assert again.target_session_id == result.target_session_id
    assert not file.exists() and preserved.read_bytes() == original
    assert len(calls) == observed  # Cold restore does not query or launch native SDK.


@pytest.mark.parametrize("registered_turn", [False, True])
def test_actual_core_explicit_file_restore_distinct_cwd_exercises_driver(
    cold_scope, workspace, processes, monkeypatch, registered_turn
):
    from dataclasses import replace
    from pathlib import Path

    import psutil

    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.pi import read_context
    from git_harness.history import (
        HistoryConflict,
        HistoryStore,
        SourceIdentity,
        SyncRequest,
        synchronize,
    )
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, Target, local_boot, register

    session, value, file, calls = cold_scope
    monkeypatch.chdir(workspace.work)
    for key, value_env in workspace.environment.items():
        monkeypatch.setenv(key, value_env)
    selected = workspace.work / "selected"
    selected.mkdir()
    target = Target(selected / "agent.json", workspace.work)
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=identity))
    session = replace(
        session, history_context=read_context.with_backend(session, identity, local_boot())
    )
    value["pid"] = child.pid
    adapter = HARNESSES["pi"]
    register_legacy_origin(target, session, adapter)
    from git_harness.harnesses.base import DiscoverResult

    monkeypatch.setattr(
        adapter,
        "discover",
        lambda request: DiscoverResult(session, ("captured actual Python SDK owner",)),
    )
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    child.terminate()
    child.wait()
    file.rename(file.with_suffix(".preserved"))
    observed = len(calls)
    command = ["sync", "--harness", "pi", "--target", str(target.path), "--timeout", "5s"]
    assert main(command) == 0
    snapshot = store.snapshot()
    checkpoint = next(v for v in snapshot.sessions.values() if v.import_id is not None)
    sid = checkpoint.source.session_id
    assert sid != session.session_id
    origin = json.loads(checkpoint.history_context)
    receiving = NativeSession(
        "pi", sid, Path(origin["launch_directory"]), history_context=checkpoint.history_context
    )
    prefix = read_context.decode(receiving)["session_file"]
    assert receiving.launch_directory == selected != session.launch_directory
    assert prefix.is_file()
    with pytest.raises(HistoryConflict):
        read_context.decode(
            replace(session, session_id=sid, history_context=checkpoint.history_context)
        )
    index = store.index_path.read_bytes()
    assert main(command) == 0
    assert store.index_path.read_bytes() == index
    assert store.snapshot().sessions[SourceIdentity("pi", sid).key] == checkpoint
    assert len(calls) == observed
    if not registered_turn:
        return
    # Simulate only SDK replies/native file records, then use actual Core register
    # and sync. The original A backend and checkpoint stay unchanged.
    receiving = replace(
        receiving,
        endpoints=cold_scope[0].endpoints,
        owner=cold_scope[0].owner,
    )
    leaf = checkpoint.cursor.branch_head
    with prefix.open("ab") as stream:
        for ident, role, text in [
            ("bbbb0001", "user", "restored new turn"),
            ("bbbb0002", "assistant", "restored reply"),
        ]:
            record = {
                "type": "message",
                "id": ident,
                "parentId": leaf,
                "timestamp": "2026-01-02T00:00:00.000Z",
                "message": {
                    "role": role,
                    "content": [{"type": "text", "text": text}],
                    "timestamp": 1767312000000,
                },
            }
            if role == "assistant":
                record["message"].update(
                    stopReason="stop", api="openai-completions", provider="mock", model="mock"
                )
            stream.write(json.dumps(record).encode() + b"\n")
            leaf = ident
    value.update(
        session_id=sid,
        pid=receiving.owner.process.pid,
        launch_directory=str(receiving.launch_directory),
        agent_directory=str(read_context.decode(receiving)["agent_directory"]),
        session_directory=str(prefix.parent),
        session_file=str(prefix),
        leaf_id=leaf,
    )
    register(target, receiving, adapter, 2)
    monkeypatch.setattr(adapter, "discover", lambda request: DiscoverResult(
        receiving, ("captured actual receiving SDK owner",)))
    assert main(command) == 0
    settled = store.snapshot()
    assert settled.events[: len(snapshot.events)] == snapshot.events
    assert [event.content.text for event in settled.events[len(snapshot.events) :]] == [
        "restored new turn",
        "restored reply",
    ]
    assert settled.source == SourceIdentity("pi", sid)
