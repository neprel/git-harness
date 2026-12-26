"""Captured post-exit checkpoints; fake boundaries never qualify Native behavior."""

import json
import os
import socket
import subprocess
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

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
    canonical_event_id,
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
                canonical_event_id(Provenance("fake", source_id, 0)),
                Provenance("fake", source_id, 0),
                EventKind.MESSAGE,
                MessageContent("known turn"),
                Role.USER,
            ),
        )
        if known == "other-source":
            with store.writer() as writer:
                writer.collect(SourceIdentity("fake", source_id), adapter.events)
        else:
            synchronize(store, {adapter.name: adapter}, {}, SyncRequest(1))
    before = store.snapshot()
    adapter.read_history = lambda request: MissingHistory(request.session, missing_reason)
    adapter.write_history = lambda request: pytest.fail("lost history triggered native import")
    with pytest.raises(HistoryConflict, match="captured Native history is missing"):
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


@pytest.fixture
def closed_frontend(workspace, processes, fake_harness):
    from git_harness import session
    from git_harness.harnesses.claude import supervisor
    from git_harness.runtime import peer_identity

    with tempfile.TemporaryDirectory(prefix="gh-close-", dir="/tmp") as directory:
        endpoint = Path(directory).resolve() / "native.sock"
        child = processes.spawn(
            [
                sys.executable,
                "-I",
                "-c",
                "import socket,sys; s=socket.socket(socket.AF_UNIX); s.bind(sys.argv[1]);"
                "s.listen(); print('ready',flush=True); assert input()=='exit'; s.close()",
                str(endpoint),
            ],
            stdin=subprocess.PIPE,
        )
        assert child.stdout.readline() == b"ready\n"
        identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        with socket.socket(socket.AF_UNIX) as peer:
            peer.connect(str(endpoint))
            assert peer_identity(peer) == (identity.pid, os.geteuid())
        inode = endpoint.stat().st_dev, endpoint.stat().st_ino
        target = Target(workspace.work / "selected.json", workspace.work)
        native = NativeSession(
            "claude",
            "10000000-0000-4000-8000-000000000001",
            workspace.work,
            {"socket": str(endpoint)},
            owner=RuntimeOwner("", identity),
        )
        native = replace(
            native,
            history_context=claude_context.encode(
                native,
                claude_storage.native_home(workspace.environment),
            ),
        )
        fake_harness.name = "claude"
        data = register(target, native, fake_harness, 1)
        native = replace(native, owner=replace(native.owner, agent_id=data["agent_id"]))
        source = SourceIdentity(native.harness, native.session_id)
        first = PortableEvent(
            canonical_event_id(Provenance("claude", native.session_id, 0)),
            Provenance("claude", native.session_id, 0),
            EventKind.MESSAGE,
            MessageContent("persisted original USER"),
            Role.USER,
        )
        reply = PortableEvent(
            canonical_event_id(Provenance("claude", native.session_id, 1)),
            Provenance("claude", native.session_id, 1),
            EventKind.MESSAGE,
            MessageContent("persisted original reply"),
            Role.ASSISTANT,
        )
        fake_harness.events = (first,)
        store = HistoryStore(target)
        store.enable()
        request = SyncRequest(1, enable=False, expected_owner=native.owner, expected_source=source)
        synchronize(store, {"claude": fake_harness}, {}, request)
        before = store.snapshot()
        data["claude"]["session_id"] = "20000000-0000-4000-8000-000000000002"
        session.atomic_json(target.path, data)
        descriptor = target.path.read_bytes()
        child.stdin.write(b"exit\n")
        child.stdin.flush()
        assert child.wait(timeout=2) == 0
        fake_harness.events = (first, reply)
        fake_harness.write_history = lambda request: pytest.fail("exit attempted materialization")
        receipt = supervisor.Receipt(
            target, native.session_id, native.owner, native=native, socket_identity=inode
        )

        def listen(path):
            replacement = processes.spawn(
                [
                    sys.executable,
                    "-I",
                    "-c",
                    "import socket,sys,threading; s=socket.socket(socket.AF_UNIX);"
                    "s.bind(sys.argv[1]);"
                    "s.listen(); print('ready',flush=True); threading.Event().wait()",
                    str(path),
                ]
            )
            assert replacement.stdout.readline() == b"ready\n"
            return replacement

        yield SimpleNamespace(**locals())


@pytest.mark.parametrize("removed", [False, True])
def test_captured_exit_checkpoints_original_source_after_same_frontend_clear(
    closed_frontend,
    removed,
):
    case = closed_frontend
    if removed:
        case.endpoint.unlink()
    assert (
        case.supervisor.finalize(
            case.receipt, {"claude": case.fake_harness}, case.workspace.environment
        )
        is True
    )
    final = case.store.snapshot()
    assert final.source == case.source
    assert final.events[: len(case.before.events)] == case.before.events
    assert [event.content.text for event in final.events] == [
        "persisted original USER",
        "persisted original reply",
    ]
    assert case.target.path.read_bytes() == case.descriptor


def test_generic_checkpoint_guard_alone_does_not_allow_old_sid_write(closed_frontend):
    case = closed_frontend
    with pytest.raises(HistoryConflict, match="exact current owner"):
        synchronize(
            case.store,
            {"claude": case.fake_harness},
            {},
            case.request,
            _checkpoint_guard=lambda: None,
        )
    assert case.store.snapshot() == case.before


@pytest.mark.parametrize("same_sid", [False, True])
def test_other_frontend_selection_without_new_history_skips_old_write(closed_frontend, same_sid):
    case = closed_frontend
    data = json.loads(case.descriptor)
    other = case.endpoint.with_name("different-frontend.sock")
    case.listen(other)
    data["claude"]["socket"] = str(other)
    if same_sid:
        data["claude"]["session_id"] = case.native.session_id
    case.session.atomic_json(case.target.path, data)
    case.fake_harness.read_history = lambda request: pytest.fail("superseded source was read")
    assert (
        case.supervisor.finalize(
            case.receipt, {"claude": case.fake_harness}, case.workspace.environment
        )
        is True
    )
    assert case.store.snapshot() == case.before
    assert json.loads(case.target.path.read_bytes()) == data


@pytest.mark.parametrize("change", ["endpoint", "presentation"])
def test_different_frontend_during_read_cannot_commit_old_source(closed_frontend, capsys, change):
    case = closed_frontend
    original = case.fake_harness.read_history
    other = case.endpoint.with_name("other-frontend.sock")
    if change == "endpoint":
        case.listen(other)

    def changed(request):
        result = original(request)
        data = json.loads(case.descriptor)
        if change == "endpoint":
            data["claude"]["socket"] = str(other)
        else:
            data["tmux"] = {"pane_id": "%999"}
        case.session.atomic_json(case.target.path, data)
        return result

    case.fake_harness.read_history = changed
    assert (
        case.supervisor.finalize(
            case.receipt, {"claude": case.fake_harness}, case.workspace.environment
        )
        is False
    )
    assert case.store.snapshot() == case.before

    assert "final sync failed" in capsys.readouterr().err


@pytest.mark.parametrize("change", ["inode", "peer", "live", "context"])
def test_closed_source_refuses_changed_endpoint_or_unverifiable_basis(closed_frontend, change):
    case = closed_frontend
    receipt = case.receipt
    if change in {"inode", "peer"}:
        case.endpoint.unlink()
        case.listen(case.endpoint)
        if change == "peer":
            # Isolate the peer check: even matching the observed inode cannot
            # authorize another actual process as the captured frontend.
            receipt = replace(
                receipt, socket_identity=(case.endpoint.stat().st_dev, case.endpoint.stat().st_ino)
            )
    elif change == "live":
        receipt = replace(
            receipt,
            native=replace(
                case.native,
                owner=replace(
                    case.native.owner,
                    process=ProcessIdentity(psutil.Process().pid, psutil.Process().create_time()),
                ),
            ),
        )
        receipt = replace(receipt, owner=receipt.native.owner)
    elif change == "context":
        receipt = replace(receipt, native=replace(case.native, history_context="different-origin"))
    assert (
        case.supervisor.finalize(receipt, {"claude": case.fake_harness}, case.workspace.environment)
        is False
    )
    assert case.store.snapshot() == case.before


@pytest.mark.parametrize("change", ["guard", "source", "owner", "enable", "preview"])
def test_captured_read_seam_requires_explicit_original_source_options(closed_frontend, change):
    from git_harness.errors import GitHarnessError

    case = closed_frontend
    source, request, guard = case.native, case.request, lambda: None
    if change == "guard":
        guard = None
    elif change == "source":
        source = replace(source, session_id="wrong-source")
    elif change == "owner":
        source = replace(source, owner=replace(source.owner, agent_id="another-agent"))
    elif change == "enable":
        request = replace(request, enable=True)
    else:
        request = replace(request, dry_run=True)
    with pytest.raises(GitHarnessError, match="original source and selection guard"):
        synchronize(
            case.store,
            {"claude": case.fake_harness},
            {},
            request,
            _checkpoint_guard=guard,
            _captured_read_source=source,
        )
    assert case.store.snapshot() == case.before


def test_mutable_trigger_edits_do_not_change_captured_frontend_authority(closed_frontend):
    case = closed_frontend
    original = case.fake_harness.read_history
    observed = []

    def changed(request):
        observed.append(request.session)
        data = json.loads(case.descriptor)
        data["triggers"] = {}
        case.session.atomic_json(case.target.path, data)
        return original(request)

    case.fake_harness.read_history = changed
    assert (
        case.supervisor.finalize(
            case.receipt, {"claude": case.fake_harness}, case.workspace.environment
        )
        is True
    )
    assert len(observed) == 1 and observed[0] == case.native
    assert len(case.store.snapshot().events) == 2
    assert json.loads(case.target.path.read_bytes())["triggers"] == {}


def test_new_frontend_published_before_commit_is_caught_by_target_cas(closed_frontend, monkeypatch):
    from contextlib import contextmanager

    case = closed_frontend
    other = case.endpoint.with_name("commit-frontend.sock")
    case.listen(other)
    original = case.session.mutation_lock
    interleaved = []

    @contextmanager
    def lock(target, timeout=15):
        if target.path == case.target.path and not interleaved:
            with original(target, timeout):
                data = json.loads(case.descriptor)
                data["claude"]["socket"] = str(other)
                case.session.atomic_json(target.path, data)
                interleaved.append(True)
        with original(target, timeout):
            yield

    monkeypatch.setattr(case.session, "mutation_lock", lock)
    assert (
        case.supervisor.finalize(
            case.receipt, {"claude": case.fake_harness}, case.workspace.environment
        )
        is False
    )
    assert interleaved == [True] and case.store.snapshot() == case.before


def test_endpointless_closed_guard_keeps_legacy_presentation_and_sid_checks(closed_frontend):
    from git_harness.runtime import Budget

    case = closed_frontend
    data = json.loads(case.descriptor)
    data["claude"].pop("socket")
    data["claude"]["session_id"] = case.native.session_id
    data["tmux"] = {"pane_id": "%0"}
    case.session.atomic_json(case.target.path, data)
    receipt = replace(case.receipt, native=replace(case.native, endpoints={}))
    with pytest.raises(case.supervisor.Superseded):
        case.supervisor.closed_selection_guard(receipt, Budget(1))
    receipt = replace(receipt, native=replace(receipt.native, endpoints={"tmux_pane_id": "%0"}))
    guard = case.supervisor.closed_selection_guard(receipt, Budget(1))
    guard()
    data["claude"]["session_id"] = "30000000-0000-4000-8000-000000000003"
    case.session.atomic_json(case.target.path, data)
    with pytest.raises(case.supervisor.OwnedUnknown):
        case.supervisor.closed_selection_guard(receipt, Budget(1))
