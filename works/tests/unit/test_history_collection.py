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
    assert set(index["sessions"][A.key]) == {"source", "source_losses", "projection_losses"}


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
