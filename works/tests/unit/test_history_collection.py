"""Event files survive stale indexes and interrupted multi-file collection."""

import json
from dataclasses import asdict, replace
from datetime import UTC, datetime

import pytest

from git_harness import history
from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    LossCounter,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    canonical_event_id,
)
from git_harness.session import Target

pytestmark = pytest.mark.unit
A = SourceIdentity("synthetic", "A")
B = SourceIdentity("synthetic", "B")


def event(index, hour, source=A):
    origin = Provenance(source.harness, source.session_id, index, f"record-{index}")
    return PortableEvent(
        canonical_event_id(origin),
        origin,
        EventKind.MESSAGE,
        MessageContent("same literal"),
        Role.USER,
        f"2026-12-26T{hour:02}:00:00Z",
    )


@pytest.fixture
def store(tmp_path):
    return HistoryStore(
        Target(tmp_path / "state" / "agent.json", tmp_path),
        clock=lambda: datetime(2026, 12, 26, tzinfo=UTC),
    )


def collect(store, source, events, losses=()):
    with store.writer(create=True) as writer:
        return writer.collect(source, events, losses=losses)


def files(store):
    return {
        p.relative_to(store.root): (p.read_bytes(), p.stat().st_mtime_ns)
        for p in store.root.rglob("*")
        if p.is_file()
    }


def test_two_continuations_and_late_arrivals_keep_physical_prefix_and_deduplicate(store):
    first, late, earlier = event(0, 1), event(1, 4), event(0, 2, B)
    collect(store, A, (first, late))
    segment = next(store.root.glob("*.jsonl"))
    prefix = segment.read_bytes()
    result = collect(store, B, (earlier,))
    assert result.events == (first, earlier, late)
    assert segment.read_bytes().startswith(prefix)
    before = files(store)
    assert collect(store, A, (first, late)).events == result.events
    assert files(store) == before
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()
    index = json.loads(store.index_path.read_bytes())
    assert set(index) == {"version", "segments", "event_count", "sessions", "losses"}
    assert index["sessions"] == {}  # no loss-free source registry/progress


def test_stale_derived_index_and_unindexed_complete_segment_rebuild_without_loss_reset(store):
    loss = (LossCounter("unsupported.synthetic", 3),)
    collect(store, A, (event(0, 1),), loss)
    index = json.loads(store.index_path.read_bytes())
    index.update(segments=[], event_count=999)
    store.index_path.write_text(json.dumps(index))
    extra = store.root / "2026-12-26.002.jsonl"
    extra.write_bytes(history.encode_event(event(0, 2, B)))
    before = files(store)
    assert len(store.snapshot().events) == 2
    assert files(store) == before  # inspection never rebuilds
    collect(store, A, (event(0, 1),), loss)
    assert store.snapshot().losses == loss
    assert json.loads(store.index_path.read_bytes())["event_count"] == 2
    assert extra.read_bytes() == before[extra.relative_to(store.root)][0]
    collect(store, A, (event(0, 1),), loss)
    assert store.snapshot().losses == loss


def test_missing_index_recovers_existing_event_content_without_creating_progress(store):
    collect(store, A, (event(0, 1),))
    store.index_path.unlink()
    assert store.snapshot().events == (event(0, 1),)
    collect(store, A, (event(0, 1),))
    assert store.snapshot().events == (event(0, 1),)
    assert not store.runtime.exists()


def test_conflict_and_malformed_published_data_preserve_originals(store):
    original = event(0, 1)
    collect(store, A, (original,))
    before = files(store)
    with pytest.raises(HistoryConflict, match="conflicting"):
        collect(store, A, (replace(original, content=MessageContent("different")),))
    assert files(store) == before
    path = next(store.root.glob("*.jsonl"))
    path.write_bytes(path.read_bytes() + b'{"unfinished":')
    bad = files(store)
    with pytest.raises(history.GitHarnessError, match="LF"):
        store.snapshot()
    assert files(store) == bad


def test_preview_never_writes_or_converts_and_real_collection_reconciles_losses(store):
    collect(store, A, (event(0, 1),), (LossCounter("unsupported.synthetic", 3),))
    before = files(store)
    with store.preview() as writer:
        future = writer.collect(B, (event(0, 2, B),), losses=(LossCounter("other", 2),))
        assert len(future.events) == 2 and sum(v.count for v in future.losses) == 5
    assert files(store) == before
    collect(store, A, (event(0, 1),), (LossCounter("unsupported.synthetic", 4),))
    assert store.snapshot().losses == (LossCounter("unsupported.synthetic", 4),)


def test_interrupted_multi_segment_save_is_completed_by_rescan_not_journal(store, monkeypatch):
    store.environment = replace(store.environment, history_max_size=1)
    write = history._private_write
    published = []

    def interrupted(path, raw, **kwargs):
        if path.suffix == ".jsonl":
            if published:
                raise OSError("injected between atomic segment replacements")
            published.append(path)
        return write(path, raw, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(history, "_private_write", interrupted)
        with pytest.raises(OSError, match="injected"):
            collect(store, A, (event(0, 1), event(1, 2)))
    assert len(list(store.root.glob("*.jsonl"))) == 1
    assert not store.runtime.exists()
    assert collect(store, A, (event(0, 1), event(1, 2))).events == (event(0, 1), event(1, 2))
    assert sum(p.read_bytes().count(b"\n") for p in store.root.glob("*.jsonl")) == 2


def old_pending_save(store):
    """An actual v1 transaction layout, not a new writer issuing old receipts."""
    source_event = event(0, 1)
    source_cursor = history.NativeCursor(
        A.harness, A.session_id, "synthetic-v1", 1, history._hash(b"native")
    )
    boundary = history.ProjectionBoundary(1, 1, source_event.event_id)
    raw = history.encode_event(source_event)
    name = "2026-12-26.001.jsonl"
    index = history._empty_index()
    index.update(
        revision=1,
        event_count=1,
        source=asdict(A),
        sessions={
            A.key: history._checkpoint_record(
                history.SessionCheckpoint(
                    A,
                    source_cursor,
                    boundary,
                    generation=1,
                    source_losses=(LossCounter("unsupported.synthetic", 2),),
                )
            )
        },
        losses=[{"reason": "unsupported.synthetic", "count": 2}],
        segments=[asdict(history.Segment(name, len(raw), history._hash(raw), 1, False))],
        identities={source_event.event_id: history._payload_digest(source_event)},
        last_date="2026-12-26",
    )
    identifier = "123456781234423483451234567890ab"
    stage = store.runtime / f"stage-{identifier}"
    stage.mkdir(parents=True)
    (stage / "000000.data").write_bytes(raw)
    journal = {
        "version": 1,
        "id": identifier,
        "base_sha256": None,
        "index": index,
        "files": [
            {
                "name": name,
                "stage": "000000.data",
                "old_size": 0,
                "old_sha256": None,
                "new_size": len(raw),
                "new_sha256": history._hash(raw),
            }
        ],
    }
    store.journal.write_text(json.dumps(journal))
    return stage


def test_valid_old_pending_save_finishes_before_new_metadata_and_ambiguous_bytes_remain(store):
    stage = old_pending_save(store)
    before = files(store)
    with pytest.raises(HistoryConflict, match="recovery"):
        store.snapshot()
    assert files(store) == before
    collect(store, A, (event(0, 1),))
    assert not stage.exists() and not store.journal.exists()
    assert store.snapshot().events == (event(0, 1),)
    assert store.snapshot().losses == (LossCounter("unsupported.synthetic", 2),)
    assert "cursor" not in store.index_path.read_text()


def test_damaged_old_pending_save_never_resets_or_discards_evidence(store):
    stage = old_pending_save(store)
    (stage / "000000.data").write_bytes(b"damaged")
    before = files(store)
    with pytest.raises(HistoryConflict, match="incomplete"):
        collect(store, A, (event(0, 1),))
    after = files(store)
    assert {path: after[path] for path in before} == before
    assert set(after) - set(before) == {
        store.lock_target.path.with_name("." + store.lock_target.path.name + ".lock").relative_to(
            store.root
        )
    }


def test_interrupted_tool_pair_cannot_be_exposed_but_next_full_read_repairs_once(
    store, monkeypatch
):
    call = replace(
        event(0, 1),
        kind=history.EventKind.TOOL_CALL,
        role=None,
        content=history.ToolCallContent("tool-A", "tool", {}),
    )
    result = replace(
        event(1, 2),
        kind=history.EventKind.TOOL_RESULT,
        role=history.Role.TOOL,
        content=history.ToolResultContent("tool-A", "result"),
    )
    store.environment = replace(store.environment, history_max_size=1)
    write = history._private_write
    written = []

    def interrupted(path, raw, **kwargs):
        if path.suffix == ".jsonl":
            if written:
                raise OSError("between linked segments")
            written.append(path)
        return write(path, raw, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(history, "_private_write", interrupted)
        with pytest.raises(OSError, match="linked"):
            collect(store, A, (call, result))
    with pytest.raises(HistoryConflict, match="incomplete tool"):
        store.snapshot()
    assert collect(store, A, (call, result)).events == (call, result)
    assert sum(p.read_bytes().count(b"\n") for p in store.root.glob("*.jsonl")) == 2


class SourceAdapter:
    name = "synthetic"

    def __init__(self, events):
        from git_harness.harnesses.base import Capabilities

        self.events = events
        self.capabilities = Capabilities()
        self.calls = 0
        self.before_read = lambda: None

    def discover(self, request):
        from git_harness.harnesses.base import Capability, Unsupported

        return Unsupported(Capability.DISCOVER, "no living recipient is required for a saved read")

    def read_history(self, request):
        from git_harness.harnesses.base import ReadHistoryResult

        assert request.cursor is None
        self.calls += 1
        self.before_read()
        return ReadHistoryResult(
            request.session,
            self.events,
            history.NativeCursor(
                "synthetic", "A", "synthetic-v1", len(self.events), history._hash(b"native")
            ),
        )


def selected_source(store):
    from git_harness.session import atomic_json

    store.target.path.parent.mkdir(parents=True, exist_ok=True)
    data = {"agent_id": "owned-synthetic", "harness": "synthetic", "synthetic": {"session_id": "A"}}
    atomic_json(store.target.path, data)
    return data


def test_real_sync_entry_reads_outside_locks_and_saves_origin_in_descriptor(store, monkeypatch):
    from contextlib import contextmanager

    from git_harness import session

    selected_source(store)
    adapter = SourceAdapter((event(0, 1), event(1, 2)))
    original = session.mutation_lock
    held = []

    @contextmanager
    def observe(target, timeout):
        with original(target, timeout):
            held.append(target)
            try:
                yield
            finally:
                held.pop()

    def read_unlocked():
        assert not held

    adapter.before_read = read_unlocked
    monkeypatch.setattr(session, "mutation_lock", observe)
    result = history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert result.added_count == 2 and adapter.calls == 1
    record = session.read_registration(store.target)["synthetic"]
    assert record == {"session_id": "A", "history_cwd": str(store.target.launch_directory)}
    assert session.action_endpoints(record) == {}
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()
    before = files(store)
    assert (
        history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5)).added_count
        == 0
    )
    assert files(store) == before


def test_actual_sync_repairs_interrupted_tool_pair_without_strict_snapshot_admission(
    store, monkeypatch
):
    call = replace(
        event(0, 1),
        kind=EventKind.TOOL_CALL,
        role=None,
        content=history.ToolCallContent("tool-A", "tool", {}),
    )
    result = replace(
        event(1, 2),
        kind=EventKind.TOOL_RESULT,
        role=Role.TOOL,
        content=history.ToolResultContent("tool-A", "result"),
    )
    selected_source(store)
    store.environment = replace(store.environment, history_max_size=1)
    write = history._private_write
    published = []

    def fail_after_call(path, raw, **kwargs):
        if path.suffix == ".jsonl":
            if published:
                raise OSError("interrupted after call segment")
            published.append(path)
        return write(path, raw, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(history, "_private_write", fail_after_call)
        with pytest.raises(OSError, match="after call"):
            collect(store, A, (call, result))
    adapter = SourceAdapter((call, result))
    synced = history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert synced.added_count == 1 and adapter.calls == 1
    assert store.snapshot().events == (call, result)
    assert (
        history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5)).added_count
        == 0
    )


def test_selection_changed_during_native_read_never_publishes_old_source(store):
    from git_harness.session import atomic_json, read_registration

    data = selected_source(store)
    adapter = SourceAdapter((event(0, 1),))
    newer = {**data, "synthetic": {"session_id": "B"}}
    adapter.before_read = lambda: atomic_json(store.target.path, newer)
    with pytest.raises(HistoryConflict, match="changed"):
        history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert not list(store.root.glob("*.jsonl")) and not store.index_path.exists()
    assert read_registration(store.target) == newer


def test_real_sync_preview_does_not_save_descriptor_or_create_history(store):
    from git_harness.session import read_registration

    selected = selected_source(store)
    adapter = SourceAdapter((event(0, 1),))
    result = history.synchronize(
        store, {"synthetic": adapter}, {}, history.SyncRequest(5, dry_run=True)
    )
    assert result.added_count == 1 and result.dry_run and adapter.calls == 1
    assert read_registration(store.target) == selected
    assert not store.root.exists() and not store.target.runtime_directory.exists()


class DestinationAdapter:
    name = "destination"

    def __init__(self, directory):
        from git_harness.harnesses.base import Capabilities

        self.capabilities = Capabilities()
        self.directory = directory
        self.created = []
        self.fail_creation = False
        self.fail_readback = False
        self.own_before_readback = False
        self.attempt_marker = None
        self.target = None

    def discover(self, request):
        from git_harness.harnesses.base import Capability, Unsupported

        return Unsupported(Capability.DISCOVER, "file-only synthetic source")

    def read_history(self, request):
        from git_harness.harnesses.base import ReadHistoryResult

        if self.fail_readback:
            raise OSError("injected readback unavailable")
        path = self.directory / (request.session.session_id + ".jsonl")
        values = tuple(
            history.decode_event(line) for line in path.read_bytes().splitlines(keepends=True)
        )
        return ReadHistoryResult(
            replace(request.session, history_path=path),
            values,
            history.NativeCursor(
                self.name,
                request.session.session_id,
                "synthetic-v1",
                len(values),
                history._hash(path.read_bytes()),
            ),
        )

    def write_history(self, request):
        from git_harness.harnesses.base import WriteHistoryResult
        from git_harness.history_origins import import_metadata
        from git_harness.session import NativeSession, read_registration

        self.attempt_marker = import_metadata(read_registration(self.target)[self.name])
        assert self.attempt_marker["unresolved"]["candidate"] is None
        sid = f"created-{len(self.created) + 1}"
        self.created.append(sid)
        copied = []
        for position, original in enumerate(request.events):
            origin = Provenance(self.name, sid, position, f"copy-{position}")
            copied.append(replace(original, provenance=origin, event_id=canonical_event_id(origin)))
        copied = tuple(copied)
        path = self.directory / (sid + ".jsonl")
        path.write_bytes(b"".join(history.encode_event(event) for event in copied))
        native = NativeSession(self.name, sid, request.launch_directory, history_path=path)
        if self.fail_creation:
            raise OSError("injected unknown after Native creation")
        if self.own_before_readback:
            own = event(len(copied), 6, SourceIdentity(self.name, sid))
            path.write_bytes(path.read_bytes() + history.encode_event(own))
        return WriteHistoryResult(native, request.projection, True, (), copied)


def import_setup(store, tmp_path):
    selected_source(store)
    original = SourceAdapter((event(0, 1),))
    destination = DestinationAdapter(tmp_path)
    destination.target = store.target
    adapters = {original.name: original, destination.name: destination}
    return original, destination, adapters


def sync_to_destination(store, adapters, **kwargs):
    return history.synchronize(
        store,
        adapters,
        {},
        history.SyncRequest(5, harness="destination", **kwargs),
        before_materialize=lambda *_: None,
    )


def test_exact_import_identity_reuses_new_own_turn_without_reexporting_copied_context(
    store, tmp_path
):
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    original, destination, adapters = import_setup(store, tmp_path)
    destination.own_before_readback = True
    first = sync_to_destination(store, adapters)
    assert first.target_session_id == "created-1" and len(destination.created) == 1
    saved = store.snapshot()
    assert len(saved.events) == 2 and saved.events[0] == original.events[0]
    assert saved.events[1].provenance.session_id == "created-1"
    metadata = import_metadata(read_registration(store.target)["destination"])
    imported = metadata["imports"]["created-1"]
    assert len(imported["native"]) == 1 and imported["canonical"] == [original.events[0].event_id]
    assert metadata["unresolved"] is None
    before = files(store)
    again = sync_to_destination(store, adapters)
    assert again.direction == "reuse" and again.target_session_id == first.target_session_id
    assert again.added_count == 0 and len(destination.created) == 1 and files(store) == before
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()


def test_second_unknown_import_preserves_old_alias_map_and_does_not_recreate_on_next_invocation(
    store, tmp_path
):
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    original, destination, adapters = import_setup(store, tmp_path)
    sync_to_destination(store, adapters)
    original.events += (event(1, 3),)
    destination.fail_creation = True
    with pytest.raises(history.GitHarnessError, match="unknown"):
        sync_to_destination(store, adapters)
    assert len(destination.created) == 2
    old_map = import_metadata(read_registration(store.target)["destination"])
    assert set(old_map["imports"]) == {"created-1"} and old_map["unresolved"]["candidate"] is None
    assert (tmp_path / "created-2.jsonl").is_file()  # unknown outcome's real data is preserved
    before = files(store)
    # Source collection and explicit known-session resume remain usable.
    history.synchronize(store, adapters, {}, history.SyncRequest(5))
    explicit = sync_to_destination(store, adapters, session_id="created-1")
    assert explicit.target_session_id == "created-1" and explicit.direction == "reuse"
    assert len(store.snapshot().events) == 2 and files(store) == before
    with pytest.raises(HistoryConflict, match="unresolved"):
        sync_to_destination(store, adapters)
    assert (
        len(destination.created) == 2
        and import_metadata(read_registration(store.target)["destination"]) == old_map
    )


def test_copied_payload_mutation_refuses_without_changing_saved_history_or_creating_again(
    store, tmp_path
):
    _, destination, adapters = import_setup(store, tmp_path)
    sync_to_destination(store, adapters)
    path = tmp_path / "created-1.jsonl"
    copied = history.decode_event(path.read_bytes())
    path.write_bytes(history.encode_event(replace(copied, content=MessageContent("changed copy"))))
    before = files(store)
    with pytest.raises(HistoryConflict, match="changed its contents"):
        sync_to_destination(store, adapters)
    assert files(store) == before and len(destination.created) == 1


def test_known_candidate_map_survives_later_core_readback_failure_and_resolves_once(
    store, tmp_path
):
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    _, destination, adapters = import_setup(store, tmp_path)
    destination.fail_readback = True
    with pytest.raises(history.GitHarnessError, match="could not be read"):
        sync_to_destination(store, adapters)
    pending = import_metadata(read_registration(store.target)["destination"])
    assert pending["unresolved"]["candidate"] == "created-1"
    assert pending["imports"]["created-1"]["native"]
    destination.fail_readback = False
    result = sync_to_destination(store, adapters)
    assert result.direction == "reuse" and len(destination.created) == 1
    assert import_metadata(read_registration(store.target)["destination"])["unresolved"] is None
    assert len(store.snapshot().events) == 1


def test_real_process_death_inside_second_creation_preserves_old_import_and_blocks_recreation(
    store, tmp_path
):
    import os
    import signal
    import subprocess
    import sys

    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    original, destination, adapters = import_setup(store, tmp_path)
    sync_to_destination(store, adapters)
    original.events += (event(1, 3),)
    script = r"""
import os, signal, sys
from pathlib import Path
from git_harness.history import HistoryStore
from git_harness.session import Target
from tests.unit.test_history_collection import (
    SourceAdapter, DestinationAdapter, event, sync_to_destination,
)
root, target, cwd = map(Path, sys.argv[1:])
store = HistoryStore(Target(target, cwd))
source = SourceAdapter((event(0,1), event(1,3)))
destination = DestinationAdapter(root)
destination.target = store.target
destination.created = ["created-1"]
create = destination.write_history
def killed(request):
    create(request)
    os.kill(os.getpid(), signal.SIGKILL)
destination.write_history = killed
sync_to_destination(store, {source.name:source, destination.name:destination})
"""
    child = subprocess.Popen(
        [
            sys.executable,
            "-c",
            script,
            str(tmp_path),
            str(store.target.path),
            str(store.target.launch_directory),
        ],
        env=dict(os.environ),
        cwd=__import__("pathlib").Path(__file__).resolve().parents[2],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        stdout, stderr = child.communicate(timeout=5)
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)
    assert child.returncode == -signal.SIGKILL, (stdout, stderr)
    pending = import_metadata(read_registration(store.target)["destination"])
    assert set(pending["imports"]) == {"created-1"}
    assert pending["unresolved"]["candidate"] is None
    assert (tmp_path / "created-2.jsonl").is_file()
    # A new invocation keeps the old copied-ID mapping and cannot automatically
    # invoke the writer again merely because the killed call returned no SID.
    destination.write_history = lambda *_: pytest.fail("unknown creation must not be repeated")
    history.synchronize(store, adapters, {}, history.SyncRequest(5))
    assert len(store.snapshot().events) == 2
    with pytest.raises(HistoryConflict, match="unresolved"):
        sync_to_destination(store, adapters)
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()


def test_definite_noncreation_clears_only_current_uncertainty(store, tmp_path):
    from git_harness.harnesses.base import Capability, Unsupported
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    original, destination, adapters = import_setup(store, tmp_path)
    sync_to_destination(store, adapters)
    previous = import_metadata(read_registration(store.target)["destination"])
    original.events += (event(1, 3),)
    destination.write_history = lambda *_: Unsupported(
        Capability.WRITE_HISTORY, "not representable"
    )
    with pytest.raises(history.GitHarnessError, match="not representable"):
        sync_to_destination(store, adapters)
    assert import_metadata(read_registration(store.target)["destination"]) == previous
    assert len(store.snapshot().events) == 2


def test_conversion_never_discards_only_v1_source_or_import_coordinates(store):
    old_pending_save(store)
    with store.writer(create=True):
        pass  # validated old save finishes without converting its source metadata
    old = json.loads(store.index_path.read_bytes())
    old["sessions"][A.key]["history_context"] = "opaque sole Native location"
    store.index_path.write_text(json.dumps(old))
    before = files(store)
    with pytest.raises(HistoryConflict, match="source location needs recovery"):
        collect(store, A, (event(0, 1),))
    assert files(store) == before
    old["sessions"][A.key]["history_context"] = None
    old["sessions"][A.key]["imported_cursor"] = old["sessions"][A.key]["cursor"]
    store.index_path.write_text(json.dumps(old))
    before = files(store)
    with pytest.raises(HistoryConflict, match="import identities need recovery"):
        collect(store, A, (event(0, 1),))
    assert files(store) == before


class LegacySourceAdapter(SourceAdapter):
    def __init__(self, directory):
        super().__init__((event(0, 1), event(1, 3)))
        self.path = directory / "legacy-native.jsonl"
        self.path.write_bytes(b"".join(history.encode_event(value) for value in self.events))
        self.prefix = history.NativeCursor(
            "synthetic", "A", "synthetic-v1", 1, history._hash(b"prefix")
        )
        self.full = replace(self.prefix, record_count=2, prefix_sha256=history._hash(b"full"))
        self.projection = history.ProjectionBoundary(1, 1, event(0, 1, B).event_id)
        self.bad_prefix = False
        self.reads_with_cursor = 0

    def read_history(self, request):
        from git_harness.harnesses.base import ReadHistoryResult

        self.calls += 1
        values = self.events
        if request.cursor is not None:
            self.reads_with_cursor += 1
            if self.bad_prefix or request.cursor != self.prefix:
                raise HistoryConflict("legacy Native prefix changed")
            values = values[1:]
        native = replace(request.session, history_path=self.path)
        return ReadHistoryResult(native, values, self.full, projection=None)

    def legacy_import_evidence(self, native, timeout):
        return self.prefix, self.projection


def legacy_import_layout(store, adapter, *, pending=False):
    from git_harness.session import atomic_json

    selected_source(store)
    original = event(0, 1, B)
    raw = history.encode_event(original)
    boundary = adapter.projection
    name = "2026-12-26.001.jsonl"
    store.root.mkdir(parents=True)
    (store.root / name).write_bytes(raw)
    original_cursor = replace(adapter.prefix, session_id=B.session_id)
    entries = {
        B.key: history._checkpoint_record(
            history.SessionCheckpoint(B, original_cursor, boundary, generation=1)
        )
    }
    if not pending:
        entries[A.key] = history._checkpoint_record(
            history.SessionCheckpoint(
                A,
                adapter.full,
                boundary,
                imported_cursor=adapter.prefix,
                projection=boundary,
                generation=1,
                history_context="legacy Native location",
            )
        )
    index = history._empty_index()
    index.update(
        revision=1,
        event_count=1,
        source=history.asdict(B if pending else A),
        sessions=entries,
        segments=[history.asdict(history.Segment(name, len(raw), history._hash(raw), 1, False))],
        identities={original.event_id: history._payload_digest(original)},
        last_date="2026-12-26",
    )
    store.index_path.write_bytes(history._encode(index) + b"\n")
    if pending:
        store.runtime.mkdir(mode=0o700)
        atomic_json(
            store.import_path,
            {
                "version": 1,
                "id": "123456781234423483451234567890ab",
                "harness": "synthetic",
                "boundary": history.asdict(boundary),
                "candidate": {
                    "source": history.asdict(A),
                    "losses": [],
                    "verified": True,
                    "history_context": "legacy Native location",
                },
            },
        )
    return original


@pytest.mark.parametrize("pending", [False, True])
@pytest.mark.parametrize("local_pair", [False, True])
def test_real_sync_recovers_old_import_ids_and_collects_own_suffix_once(
    store, tmp_path, pending, local_pair
):
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    adapter = LegacySourceAdapter(tmp_path)
    original = legacy_import_layout(store, adapter, pending=pending)
    if local_pair:
        make_legacy_pair(store)
    result = history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert result.added_count == 1 and adapter.reads_with_cursor == 1
    assert store.snapshot().events == (original, adapter.events[1])
    imported = import_metadata(read_registration(store.target)["synthetic"])
    assert imported["imports"]["A"]["native"] == {
        adapter.events[0].event_id: history._payload_digest(adapter.events[0])
    }
    assert imported["imports"]["A"]["canonical"] == [original.event_id]
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()
    assert (
        "cursor" not in store.index_path.read_text()
        and "prefix_sha256" not in store.target.path.read_text()
    )
    before = files(store)
    assert (
        history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5)).added_count
        == 0
    )
    assert files(store) == before and adapter.reads_with_cursor == 1


def test_changed_legacy_import_prefix_preserves_all_old_recovery_bytes(store, tmp_path):
    adapter = LegacySourceAdapter(tmp_path)
    legacy_import_layout(store, adapter)
    adapter.bad_prefix = True
    before = files(store)
    registration = store.target.path.read_bytes()
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert store.target.path.read_bytes() == registration
    # The only permitted addition is the empty adjacent kernel anchor.
    assert {path: files(store)[path] for path in before} == before
    assert json.loads(store.index_path.read_bytes())["version"] == 1


def make_legacy_pair(store):
    old = json.loads(store.index_path.read_bytes())
    entries = old["sessions"]
    shared = {
        **old,
        "version": 2,
        "sessions": {key: history._portable_record(entry) for key, entry in entries.items()},
    }
    raw = history._encode(shared) + b"\n"
    store.runtime.mkdir(mode=0o700, exist_ok=True)
    store.index_path.write_bytes(raw)
    source_events = tuple(
        history.decode_event(line)
        for path in sorted(store.root.glob("*.jsonl"))
        for line in path.read_bytes().splitlines(keepends=True)
    )
    local = {
        "version": 1,
        "shared_sha256": history._hash(raw),
        "boundary": history.asdict(
            history.ProjectionBoundary(1, len(source_events), source_events[-1].event_id)
        ),
        "canonical_sha256": history._hash(
            b"".join(history.encode_event(event) for event in source_events)
        ),
        "sessions": entries,
    }
    store.local_path.write_bytes(history._encode(local) + b"\n")


@pytest.mark.parametrize("pending", [False, True])
def test_legacy_preview_validates_recovery_but_changes_no_descriptor_or_runtime_bytes(
    store, tmp_path, pending
):
    adapter = LegacySourceAdapter(tmp_path)
    legacy_import_layout(store, adapter, pending=pending)
    make_legacy_pair(store)
    before, descriptor = files(store), store.target.path.read_bytes()
    result = history.synchronize(
        store, {"synthetic": adapter}, {}, history.SyncRequest(5, dry_run=True)
    )
    assert result.dry_run and result.added_count == 1 and adapter.reads_with_cursor == 1
    assert files(store) == before and store.target.path.read_bytes() == descriptor
    assert store.runtime.exists()


def test_successful_sync_recovers_old_source_data_and_retires_agent_runtime_without_old_liveness(
    store, tmp_path, monkeypatch
):
    from git_harness import session

    selected_source(store)
    adapter = LegacySourceAdapter(tmp_path)
    root = store.target.runtime_directory
    root.mkdir(mode=0o700)
    (root / "mutation.lock").touch(mode=0o600)
    inode = (root / "mutation.lock").stat().st_ino
    (root / ".gitignore").write_bytes(b"*\n")
    (root / "owners.json").write_text(
        json.dumps(
            {
                "version": 2,
                "target": str(store.target.path),
                "current": {"entry": {"owner": "invalid obsolete proof", "boot": "prior boot"}},
                "previous": None,
                "launch": {"obsolete generation": "never admission"},
                "bindings": [
                    {
                        "harness": "synthetic",
                        "session_id": "A",
                        "launch_directory": str(store.target.launch_directory),
                        "history_context": "legacy Native location",
                        "owner": "unusable old PID",
                    }
                ],
            }
        )
    )
    monkeypatch.setattr(
        session, "process_alive", lambda *_: pytest.fail("old Native liveness admission")
    )
    result = history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert result.added_count == 2 and store.snapshot().events == adapter.events
    assert not root.exists() and not store.runtime.exists()
    assert (
        store.target.path.with_name("." + store.target.path.name + ".lock").stat().st_ino == inode
    )
    saved = session.read_registration(store.target)["synthetic"]
    assert saved["history_context"] == "legacy Native location"
    assert (
        "generation" not in store.target.path.read_text()
        and "PID" not in store.index_path.read_text()
    )


def test_unknown_old_runtime_data_is_retained_even_after_current_events_are_collected(store):
    selected_source(store)
    root = store.target.runtime_directory
    root.mkdir(mode=0o700)
    pending = root / "activation-intent.json"
    pending.write_bytes(b"unknown old data; never delete or treat as empty")
    original = pending.read_bytes()
    adapter = SourceAdapter((event(0, 1),))
    with pytest.raises(HistoryConflict, match="unresolved or unknown"):
        history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert pending.read_bytes() == original and root.is_dir()
    assert (
        store.snapshot().events == adapter.events
    )  # truthful partial operation, not universal no-write


def test_actual_pi_writer_core_import_append_and_repeat_need_no_persisted_prefix(store, workspace):
    from git_harness.harnesses.pi.adapter import Adapter
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    selected_source(store)
    original = SourceAdapter((event(0, 1),))
    adapters = {"synthetic": original, "pi": Adapter()}
    request = history.SyncRequest(5, harness="pi")
    first = history.synchronize(
        store, adapters, workspace.environment, request, before_materialize=lambda *_: None
    )
    record = read_registration(store.target)["pi"]
    identity = import_metadata(record)["imports"][first.target_session_id]
    from pathlib import Path

    path = Path(identity["location"]["path"])
    raw = path.read_bytes()
    native_records = [json.loads(line) for line in raw.splitlines()]
    occupied = {row.get("id") for row in native_records}
    actual_id = next(f"{number:08x}" for number in range(100) if f"{number:08x}" not in occupied)
    own = {
        "type": "message",
        "id": actual_id,
        "parentId": native_records[-1]["id"],
        "timestamp": "2026-12-26T02:00:00Z",
        "message": {
            "role": "user",
            "content": [{"type": "text", "text": "new own turn"}],
            "timestamp": 1798250400000,
        },
    }
    path.write_bytes(raw + (json.dumps(own) + "\n").encode())
    second = history.synchronize(
        store,
        adapters,
        workspace.environment,
        request,
        before_materialize=lambda *_: pytest.fail("unchanged materialization must reuse"),
    )
    assert second.direction == "reuse" and second.target_session_id == first.target_session_id
    assert second.added_count == 1
    assert [event.content.text for event in store.snapshot().events] == [
        "same literal",
        "new own turn",
    ]
    before, native_bytes = files(store), path.read_bytes()
    assert history.synchronize(store, adapters, workspace.environment, request).added_count == 0
    assert files(store) == before and path.read_bytes() == native_bytes
    assert (
        "cursor" not in store.target.path.read_text()
        and "prefix_sha256" not in store.target.path.read_text()
    )
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()


def test_saved_scan_cache_avoids_body_reads_until_actual_segment_changes(store, monkeypatch):
    first = collect(store, A, (event(0, 1),))
    assert store.snapshot().events == first.events
    original = history._read_regular
    reads = []

    def read(path):
        reads.append(path)
        return original(path)

    monkeypatch.setattr(history, "_read_regular", read)
    assert store.snapshot() == store.snapshot() and reads == []
    segment = next(store.root.glob("*.jsonl"))
    segment.write_bytes(segment.read_bytes() + history.encode_event(event(1, 2)))
    assert len(store.snapshot().events) == 2 and reads == [segment]


@pytest.mark.parametrize("change", ["common", "import"])
def test_unchanged_native_cache_never_hides_changed_common_data_or_import_identity(
    store, monkeypatch, change
):
    from git_harness.session import atomic_json, read_registration

    selected_source(store)
    adapter = SourceAdapter((event(0, 1),))
    original_read = adapter.read_history
    retained = []

    def read(request):
        if not retained:
            retained.append(original_read(request))
        return retained[0]

    monkeypatch.setattr(adapter, "read_history", read)
    arguments = (store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    history.synchronize(*arguments, _poll=True)
    calls = []
    original_collect = history.HistoryWriter.collect

    def merge(*args, **kwargs):
        calls.append(None)
        return original_collect(*args, **kwargs)

    monkeypatch.setattr(history.HistoryWriter, "collect", merge)
    assert history.synchronize(*arguments, _poll=True).added_count == 0 and calls == []
    if change == "common":
        segment = next(store.root.glob("*.jsonl"))
        segment.write_bytes(segment.read_bytes() + history.encode_event(event(0, 2, B)))
        assert history.synchronize(*arguments, _poll=True).added_count == 0
        assert calls and len(store.snapshot().events) == 2
    else:
        data = read_registration(store.target)
        data["synthetic"]["history_import"] = json.dumps(
            {
                "imports": {
                    "A": {
                        "canonical": [event(0, 1).event_id],
                        "native": {event(0, 1).event_id: "0" * 64},
                        "location": {
                            "cwd": str(store.target.launch_directory),
                            "context": None,
                            "path": None,
                        },
                    }
                },
                "unresolved": None,
            }
        )
        atomic_json(store.target.path, data)
        before = files(store)
        with pytest.raises(HistoryConflict, match="changed its contents"):
            history.synchronize(*arguments, _poll=True)
        assert files(store) == before


def test_collection_cache_never_binds_a_post_unlock_unvalidated_common_observation(
    store, monkeypatch
):
    from contextlib import contextmanager

    from git_harness import session

    selected_source(store)
    adapter = SourceAdapter((event(0, 1),))
    original_read = adapter.read_history
    retained, replaced = [], []

    def read(request):
        if not retained:
            retained.append(original_read(request))
        return retained[0]

    original_lock = session.mutation_lock

    @contextmanager
    def lock(target, timeout):
        with original_lock(target, timeout):
            yield
        if target == store.lock_target and not replaced:
            segments = tuple(store.root.glob("*.jsonl"))
            if segments:
                row = replace(
                    event(0, 1),
                    content=MessageContent("other writer's conflicting body"),
                )
                segments[0].write_bytes(history.encode_event(row))
                replaced.append(True)

    monkeypatch.setattr(session, "mutation_lock", lock)
    monkeypatch.setattr(adapter, "read_history", read)
    arguments = (store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    history.synchronize(*arguments, _poll=True)
    assert replaced
    with pytest.raises(HistoryConflict, match="identity"):
        history.synchronize(*arguments, _poll=True)


def test_copied_context_missing_from_actual_pi_source_cannot_count_as_unchanged_reuse(
    store, workspace
):
    from pathlib import Path

    from git_harness.harnesses.pi.adapter import Adapter
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    selected_source(store)
    original = SourceAdapter((event(0, 1),))
    adapters = {"synthetic": original, "pi": Adapter()}
    request = history.SyncRequest(5, harness="pi")
    first = history.synchronize(
        store,
        adapters,
        workspace.environment,
        request,
        before_materialize=lambda *_: None,
    )
    identity = import_metadata(read_registration(store.target)["pi"])["imports"][
        first.target_session_id
    ]
    path = Path(identity["location"]["path"])
    raw = path.read_bytes()
    path.write_bytes(raw.split(b"\n", 1)[0] + b"\n")
    before = files(store)
    with pytest.raises(HistoryConflict, match="import|identity|copied"):
        history.synchronize(
            store,
            adapters,
            workspace.environment,
            request,
            before_materialize=lambda *_: pytest.fail("silent replacement of changed import"),
        )
    assert files(store) == before


def test_known_candidate_survives_descriptor_fsync_failure_without_recreation(
    store,
    tmp_path,
    monkeypatch,
):
    from git_harness import session
    from git_harness.history_origins import import_metadata

    original, destination, adapters = import_setup(store, tmp_path)
    atomic = session.atomic_json
    fail = [True]

    def interrupted(path, data):
        atomic(path, data)
        record = data.get("destination", {})
        pending = import_metadata(record)["unresolved"]
        if fail[0] and path == store.target.path and pending and pending["candidate"] is not None:
            fail[0] = False
            raise OSError("after actual candidate descriptor replacement")

    monkeypatch.setattr(session, "atomic_json", interrupted)
    with pytest.raises(OSError):
        sync_to_destination(store, adapters)
    metadata = import_metadata(session.read_registration(store.target)["destination"])
    assert metadata["unresolved"]["candidate"] == "created-1"
    assert metadata["imports"]["created-1"]["native"]
    assert len(destination.created) == 1
    # Reopen with only durable descriptor/Native/common bytes, no old service object.
    reopened = HistoryStore(store.target, clock=store.clock)
    result = sync_to_destination(reopened, adapters)
    assert result.target_session_id == "created-1" and result.direction == "reuse"
    assert reopened.snapshot().events == original.events and len(destination.created) == 1
    assert (
        import_metadata(session.read_registration(store.target)["destination"])["unresolved"]
        is None
    )
    assert not reopened.runtime.exists() and not reopened.target.runtime_directory.exists()


def test_unbound_read_establishes_actual_cwd_then_known_ownerless_source_stays_exact(
    store,
    tmp_path,
    monkeypatch,
):
    from git_harness import session

    selected_source(store)
    actual = tmp_path / "actual-native-cwd"
    actual.mkdir()
    adapter = SourceAdapter((event(0, 1),))
    read = adapter.read_history
    observed_cwd = [actual]

    def source(request):
        result = read(request)
        if adapter.calls == 1:
            assert request.session.history_context is None and request.session.owner is None
            assert request.session.launch_directory != actual
        return replace(
            result,
            session=replace(
                result.session,
                launch_directory=observed_cwd[0],
                history_context="owning source location",
            ),
        )

    monkeypatch.setattr(adapter, "read_history", source)
    history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    record = session.read_registration(store.target)["synthetic"]
    assert record["history_cwd"] == str(actual)
    assert record["history_context"] == "owning source location"
    before = files(store), store.target.path.read_bytes()
    observed_cwd[0] = actual.parent
    with pytest.raises(HistoryConflict, match="another source or launch target"):
        history.synchronize(store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    assert (files(store), store.target.path.read_bytes()) == before


@pytest.mark.parametrize("mode", ["ready", "foreign-cwd", "selection"])
def test_actual_receiving_association_wins_over_copied_origin_without_import(
    store,
    tmp_path,
    monkeypatch,
    mode,
):
    import os

    import psutil

    from git_harness import session
    from git_harness.harnesses.base import DiscoverResult

    data = selected_source(store)
    old = tmp_path / "original-computer-cwd"
    old.mkdir()
    data["synthetic"].update(history_cwd=str(old), history_context="copied old context")
    session.atomic_json(store.target.path, data)
    adapter = SourceAdapter((event(0, 1),))
    collect(store, A, adapter.events)
    identity = session.ProcessIdentity(os.getpid(), psutil.Process().create_time())
    observed = []

    def discover(request):
        observed.append(request)
        assert request.history_context is None
        assert request.launch_directory == store.target.launch_directory
        if mode == "selection":
            session.atomic_json(
                store.target.path,
                {
                    **session.read_registration(store.target),
                    "synthetic": {"session_id": "B"},
                },
            )
        cwd = (
            store.target.launch_directory
            if mode != "foreign-cwd"
            else store.target.launch_directory.parent
        )
        return DiscoverResult(
            session.NativeSession(
                "synthetic",
                "A",
                cwd,
                history_context="actual receiving location",
                owner=session.RuntimeOwner("", identity),
            ),
            ("actual owned Python association",),
        )

    monkeypatch.setattr(adapter, "discover", discover)
    read = adapter.read_history

    def local(request):
        assert request.session.owner.process == identity
        assert request.session.history_context == "actual receiving location"
        return read(request)

    monkeypatch.setattr(adapter, "read_history", local)
    before = files(store), store.target.path.read_bytes()
    if mode != "ready":
        with pytest.raises(session.GitHarnessError) as error:
            history.synchronize(
                store, {"synthetic": adapter}, {}, history.SyncRequest(5, harness="synthetic")
            )
        assert error.value.code == ("owner_changed" if mode == "selection" else "uncertain_owner")
        assert adapter.calls == 0 and len(observed) == 1 and files(store) == before[0]
        if mode == "foreign-cwd":
            assert store.target.path.read_bytes() == before[1]
        return
    result = history.synchronize(
        store, {"synthetic": adapter}, {}, history.SyncRequest(5, harness="synthetic")
    )
    assert result.direction == "reuse" and result.target_session_id == "A"
    assert len(observed) == 1 and adapter.calls == 1
    assert store.snapshot().events == adapter.events
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()


@pytest.mark.parametrize("pending", [False, True])
@pytest.mark.parametrize("outcome", ["ready", "unavailable", "missing", "foreign-cwd", "mutated"])
def test_import_readback_precedes_receiving_alias_without_current_origin_discovery(
    store,
    tmp_path,
    monkeypatch,
    pending,
    outcome,
):
    _, destination, adapters = import_setup(store, tmp_path)
    destination.fail_readback = pending
    if pending:
        with pytest.raises(history.GitHarnessError, match="could not be read"):
            sync_to_destination(store, adapters)
    else:
        sync_to_destination(store, adapters)
    destination.fail_readback = outcome == "unavailable"
    if outcome == "mutated":
        path = tmp_path / "created-1.jsonl"
        copied = history.decode_event(path.read_bytes())
        path.write_bytes(
            history.encode_event(
                replace(
                    copied,
                    content=MessageContent("changed imported payload"),
                )
            )
        )
    original_read = destination.read_history
    reads = []

    def read(request):
        reads.append(request.session)
        assert request.session.launch_directory == store.target.launch_directory
        assert request.session.history_path == tmp_path / "created-1.jsonl"
        if outcome == "missing":
            from git_harness.harnesses.base import MissingHistory

            return MissingHistory(request.session)
        result = original_read(request)
        if outcome == "foreign-cwd":
            return replace(
                result,
                session=replace(
                    result.session,
                    launch_directory=store.target.launch_directory.parent,
                ),
            )
        return result

    monkeypatch.setattr(destination, "read_history", read)
    monkeypatch.setattr(
        destination,
        "discover",
        lambda _: pytest.fail(
            "known import readback must not discover using copied origins",
        ),
    )
    alias = HistoryStore(Target(store.target.path, store.target.launch_directory.parent))
    before = files(store), store.target.path.read_bytes()
    if outcome == "ready":
        result = sync_to_destination(alias, adapters)
        assert result.direction == "reuse" and result.target_session_id == "created-1"
        assert alias.snapshot().events == store.snapshot().events
        assert sync_to_destination(alias, adapters).direction == "reuse"
    else:
        with pytest.raises(history.GitHarnessError):
            sync_to_destination(alias, adapters)
        assert (files(store), store.target.path.read_bytes()) == before
    assert reads and len(destination.created) == 1


@pytest.mark.parametrize("coordinate", ["context", "path"])
def test_cached_read_never_bypasses_changed_captured_coordinates(
    store, tmp_path, monkeypatch, coordinate
):
    from git_harness.session import atomic_json, read_registration

    selected_source(store)
    adapter = SourceAdapter((event(0, 1),))
    original = adapter.read_history
    cached = []

    def read(request):
        if not cached:
            cached.append(original(request))
        return cached[0]

    monkeypatch.setattr(adapter, "read_history", read)
    arguments = (store, {"synthetic": adapter}, {}, history.SyncRequest(5))
    history.synchronize(*arguments, _poll=True)
    data = read_registration(store.target)
    if coordinate == "context":
        data["synthetic"]["history_context"] = "another owning source location"
    else:
        alternate = tmp_path / "another-native.jsonl"
        alternate.write_bytes(b"another exact Native location\n")
        data["synthetic"]["history_path"] = str(alternate)
    atomic_json(store.target.path, data)
    before = files(store), store.target.path.read_bytes()
    with pytest.raises(HistoryConflict, match="captured read location"):
        history.synchronize(*arguments, _poll=True)
    assert (files(store), store.target.path.read_bytes()) == before


@pytest.mark.parametrize(
    "damage",
    [
        "malformed",
        "future-field",
        "import-shape",
        "duplicate-original",
        "bad-copied-digest",
        "unknown-with-location",
        "relative-location",
    ],
)
def test_damaged_actual_import_identity_preserves_data_without_native_recreation(
    store,
    tmp_path,
    monkeypatch,
    damage,
):
    from git_harness.history_origins import import_metadata
    from git_harness.session import atomic_json, read_registration

    _, destination, adapters = import_setup(store, tmp_path)
    sync_to_destination(store, adapters)
    data = read_registration(store.target)
    metadata = import_metadata(data["destination"])
    identity = metadata["imports"]["created-1"]
    if damage == "future-field":
        metadata["future-data"] = {"preserve": True}
    elif damage == "import-shape":
        identity.pop("native")
    elif damage == "duplicate-original":
        identity["canonical"] *= 2
    elif damage == "bad-copied-digest":
        key = next(iter(identity["native"]))
        identity["native"][key] = "not a verified digest"
    elif damage == "unknown-with-location":
        metadata["unresolved"] = {
            "canonical": identity["canonical"],
            "candidate": None,
            "location": identity["location"],
        }
    elif damage == "relative-location":
        identity["location"]["cwd"] = "relative"
    data["destination"]["history_import"] = (
        "{malformed" if damage == "malformed" else json.dumps(metadata)
    )
    atomic_json(store.target.path, data)
    before = files(store), store.target.path.read_bytes()
    native = (tmp_path / "created-1.jsonl").read_bytes()
    for adapter in adapters.values():
        monkeypatch.setattr(
            adapter, "read_history", lambda _: pytest.fail("corrupt-map Native read")
        )
    monkeypatch.setattr(
        destination, "write_history", lambda _: pytest.fail("corrupt-map recreation")
    )
    reopened = HistoryStore(store.target)
    with pytest.raises(HistoryConflict, match="import identity is invalid"):
        sync_to_destination(reopened, adapters)
    assert (files(store), store.target.path.read_bytes()) == before
    assert (tmp_path / "created-1.jsonl").read_bytes() == native and len(destination.created) == 1


def test_unknown_legacy_import_holds_until_exact_candidate_can_be_proven(store, tmp_path):
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    adapter = LegacySourceAdapter(tmp_path)
    original = legacy_import_layout(store, adapter, pending=True)
    pending = json.loads(store.import_path.read_bytes())
    pending.pop("candidate")  # Released unknown intents omit this optional field.
    store.import_path.write_bytes(history._encode(pending) + b"\n")
    before = files(store)
    adapters = {adapter.name: adapter}
    with pytest.raises(HistoryConflict, match="outcome is unknown"):
        history.synchronize(store, adapters, {}, history.SyncRequest(5, harness=adapter.name))
    assert {path: files(store)[path] for path in before} == before
    # An explicit wrong SID is a read selector, never permission to substitute
    # the candidate returned for another source or repeat the old creation.
    with pytest.raises(HistoryConflict, match="another source"):
        history.synchronize(
            store,
            adapters,
            {},
            history.SyncRequest(5, harness=adapter.name, session_id="wrong"),
        )
    assert {path: files(store)[path] for path in before} == before
    result = history.synchronize(
        store,
        adapters,
        {},
        history.SyncRequest(5, harness=adapter.name, session_id="A"),
    )
    assert result.direction == "reuse" and result.target_session_id == "A"
    assert store.snapshot().events == (original, adapter.events[1])
    imported = import_metadata(read_registration(store.target)[adapter.name])
    assert imported["imports"]["A"]["canonical"] == [original.event_id]
    assert imported["unresolved"] is None and adapter.reads_with_cursor == 1
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()
    assert history.synchronize(store, adapters, {}, history.SyncRequest(5)).added_count == 0


@pytest.mark.parametrize(
    "evidence",
    [
        "unverified-candidate",
        "no-owning-proof",
        "other-canonical-projection",
        "source-changes",
    ],
)
def test_legacy_import_without_owning_copy_proof_preserves_all_data(
    store,
    tmp_path,
    monkeypatch,
    evidence,
):
    adapter = LegacySourceAdapter(tmp_path)
    original = legacy_import_layout(store, adapter, pending=True)
    changed = []
    if evidence == "unverified-candidate":
        pending = json.loads(store.import_path.read_bytes())
        pending["candidate"]["verified"] = False
        store.import_path.write_bytes(history._encode(pending) + b"\n")
    elif evidence == "no-owning-proof":
        adapter.legacy_import_evidence = None
    elif evidence == "other-canonical-projection":
        adapter.projection = replace(adapter.projection, last_event_id="different-original")
    else:
        read = adapter.read_history

        def changing(request):
            if request.cursor is not None and not changed:
                adapter.events += (event(2, 4),)
                adapter.path.write_bytes(
                    b"".join(history.encode_event(value) for value in adapter.events)
                )
                adapter.full = replace(
                    adapter.full,
                    record_count=3,
                    prefix_sha256=history._hash(adapter.path.read_bytes()),
                )
                changed.append(True)
            return read(request)

        monkeypatch.setattr(adapter, "read_history", changing)
    before = files(store), store.target.path.read_bytes(), adapter.path.read_bytes()
    with pytest.raises(
        HistoryConflict,
        match=(
            "cannot be recovered safely|no supported prefix recovery|another recorded projection|"
            "source changed during import identity recovery"
        ),
    ):
        history.synchronize(store, {adapter.name: adapter}, {}, history.SyncRequest(5))
    assert {path: files(store)[path] for path in before[0]} == before[0]
    assert store.target.path.read_bytes() == before[1]
    if evidence == "source-changes":
        assert changed and adapter.path.read_bytes() != before[2]
        actual_native = adapter.path.read_bytes()
        recovered = history.synchronize(store, {adapter.name: adapter}, {}, history.SyncRequest(5))
        assert recovered.added_count == 2
        assert store.snapshot().events == (original, *adapter.events[1:])
        assert adapter.path.read_bytes() == actual_native
        assert (
            history.synchronize(
                store, {adapter.name: adapter}, {}, history.SyncRequest(5)
            ).added_count
            == 0
        )
    else:
        assert adapter.path.read_bytes() == before[2]


@pytest.mark.parametrize("readback", ["ready", "different-contents"])
def test_known_unverified_creation_is_retained_then_only_exact_readback_can_complete(
    store,
    tmp_path,
    monkeypatch,
    readback,
):
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    original, destination, adapters = import_setup(store, tmp_path)
    create = destination.write_history

    def unverified(request):
        written = create(request)
        return replace(written, verified=False, imported_events=None)

    monkeypatch.setattr(destination, "write_history", unverified)
    with pytest.raises(history.GitHarnessError, match="not verified"):
        sync_to_destination(store, adapters)
    metadata = import_metadata(read_registration(store.target)["destination"])
    assert metadata["imports"] == {} and metadata["unresolved"]["candidate"] == "created-1"
    path = tmp_path / "created-1.jsonl"
    correct = path.read_bytes()
    assert len(destination.created) == 1 and store.snapshot().events == original.events
    if readback == "different-contents":
        copied = history.decode_event(correct)
        path.write_bytes(
            history.encode_event(replace(copied, content=MessageContent("not the copy")))
        )
        before = files(store), store.target.path.read_bytes(), path.read_bytes()
        with pytest.raises(HistoryConflict, match="cannot yet verify"):
            sync_to_destination(HistoryStore(store.target), adapters)
        assert (files(store), store.target.path.read_bytes(), path.read_bytes()) == before
        path.write_bytes(correct)
    monkeypatch.setattr(destination, "write_history", lambda _: pytest.fail("repeated creation"))
    result = sync_to_destination(HistoryStore(store.target), adapters)
    completed = import_metadata(read_registration(store.target)["destination"])
    assert result.direction == "reuse" and result.target_session_id == "created-1"
    assert completed["unresolved"] is None
    assert completed["imports"]["created-1"]["canonical"] == [original.events[0].event_id]
    assert completed["imports"]["created-1"]["native"]
    assert store.snapshot().events == original.events and path.read_bytes() == correct
    assert sync_to_destination(HistoryStore(store.target), adapters).direction == "reuse"
    assert len(destination.created) == 1
