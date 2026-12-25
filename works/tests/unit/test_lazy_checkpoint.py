"""Captured post-exit checkpoints; fake boundaries never qualify Native behavior."""

import sys
from dataclasses import replace

import psutil
import pytest

from git_harness.harnesses.base import MissingHistory, ReadHistoryRequest
from git_harness.harnesses.claude import read_context as claude_context
from git_harness.harnesses.claude import storage as claude_storage
from git_harness.harnesses.pi import managed as pi_managed
from git_harness.harnesses.pi import read_context as pi_context
from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    SyncRequest,
    synchronize,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register


@pytest.fixture
def ended(workspace, processes, fake_harness):
    child = processes.spawn([sys.executable, "-c", "import threading; threading.Event().wait()"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    native = NativeSession(
        "fake",
        "11111111-1111-4111-8111-111111111111",
        workspace.work,
        owner=RuntimeOwner("", identity),
    )
    target = Target(workspace.work / "selected.json", workspace.work)
    data = register(target, native, fake_harness, 1)
    native = replace(native, owner=replace(native.owner, agent_id=data["agent_id"]))
    child.terminate()
    child.wait(timeout=2)
    store = HistoryStore(target)
    store.enable()
    return native, store, fake_harness


@pytest.mark.parametrize("name", ["claude", "pi"])
def test_verified_fresh_ended_reader_accepts_absent_zero_turn_file(ended, workspace, name):
    native, _, _ = ended
    native = replace(native, harness=name)
    if name == "claude":
        context = claude_context.encode(native, claude_storage.native_home(workspace.environment))
        native = replace(native, history_context=context)

        def read(request):
            return claude_storage.read(request, workspace.environment)
    else:
        directory = workspace.root / "pi-native"
        directory.mkdir()
        context = pi_context.encode(
            native,
            agent_dir=directory,
            session_dir=directory,
            session_file=directory / "absent.jsonl",
        )
        native = replace(native, history_context=context)
        read = pi_managed.ManagedAdapter().read_history
    result = read(ReadHistoryRequest(native, 1, allow_empty=True))
    assert isinstance(result, MissingHistory) and result.reason == "empty"
    assert result.session.owner == native.owner
    try:
        ordinary = read(ReadHistoryRequest(native, 1))
    except HistoryConflict:
        pass
    else:
        assert isinstance(ordinary, MissingHistory) and ordinary.reason != "empty"


def test_zero_turn_final_checkpoint_never_materializes_a_native_replacement(ended):
    native, store, adapter = ended
    adapter.read_history = lambda request: MissingHistory(request.session, "empty")
    adapter.write_history = lambda request: pytest.fail("final checkpoint attempted an import")
    before = store.snapshot()
    result = synchronize(
        store,
        {adapter.name: adapter},
        {},
        SyncRequest(
            1,
            enable=False,
            require_owner=True,
            expected_owner=native.owner,
            expected_source=SourceIdentity(native.harness, native.session_id),
            allow_empty=True,
        ),
    )
    assert result.added_count == 0 and result.direction == "checkpoint"
    assert store.snapshot().events == before.events == ()


@pytest.mark.parametrize(
    "missing_reason,allow_empty,known",
    [
        ("not_found", False, False),
        ("empty", False, False),
        ("empty", True, True),
        ("empty", True, "other-source"),
    ],
)
def test_missing_or_previously_nonempty_history_is_never_erased_on_exit(
    ended, missing_reason, allow_empty, known
):
    native, store, adapter = ended
    if known:
        source_id = "other-source" if known == "other-source" else native.session_id
        adapter.events = (
            PortableEvent(
                "event",
                Provenance("fake", source_id, 0),
                EventKind.MESSAGE,
                MessageContent("known turn"),
                Role.USER,
            ),
        )
        if known == "other-source":
            from git_harness.history import NativeCursor

            with store.writer() as writer:
                writer.checkpoint(
                    SourceIdentity("fake", source_id),
                    adapter.events,
                    NativeCursor("fake", source_id, "1", 1, "a" * 64),
                )
        else:
            synchronize(store, {adapter.name: adapter}, {}, SyncRequest(1))
    before = store.snapshot()
    adapter.read_history = lambda request: MissingHistory(request.session, missing_reason)
    adapter.write_history = lambda request: pytest.fail("lost history triggered native import")
    with pytest.raises(HistoryConflict, match="captured native history is missing"):
        synchronize(
            store,
            {adapter.name: adapter},
            {},
            SyncRequest(
                1,
                enable=False,
                require_owner=True,
                expected_owner=native.owner,
                expected_source=SourceIdentity(native.harness, native.session_id),
                allow_empty=allow_empty,
            ),
        )
    assert store.snapshot() == before


def test_captured_exit_checkpoints_original_source_after_same_frontend_clear(ended):
    from git_harness import session

    native, store, adapter = ended
    source = SourceIdentity(native.harness, native.session_id)
    first = PortableEvent("first", Provenance("fake", native.session_id, 0), EventKind.MESSAGE,
                          MessageContent("persisted original USER"), Role.USER)
    reply = PortableEvent("reply", Provenance("fake", native.session_id, 1), EventKind.MESSAGE,
                          MessageContent("persisted original reply"), Role.ASSISTANT)
    adapter.events = (first,)
    request = SyncRequest(1, enable=False, expected_owner=native.owner, expected_source=source)
    synchronize(store, {adapter.name: adapter}, {}, request)
    before = store.snapshot()
    data = session.read_registration(store.target)
    data["fake"]["session_id"] = "after-clear"
    session.atomic_json(store.target.path, data)
    descriptor = store.target.path.read_bytes()
    adapter.events = (first, reply)
    adapter.write_history = lambda request: pytest.fail("exit checkpoint tried to materialize")
    result = synchronize(store, {adapter.name: adapter}, {}, request)
    final = store.snapshot()
    assert result.direction == "checkpoint" and result.source == source
    assert final.events[:len(before.events)] == before.events
    assert [event.content.text for event in final.events] == [
        "persisted original USER", "persisted original reply",
    ]
    assert store.target.path.read_bytes() == descriptor
