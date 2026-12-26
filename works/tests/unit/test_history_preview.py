"""Read-only storage simulation shares validation and retains no target artifacts."""

from dataclasses import replace

import pytest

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
A, B = SourceIdentity("fake", "source-A"), SourceIdentity("other", "source-B")




def event(index=0):
    return PortableEvent(
        canonical_event_id(Provenance(A.harness, A.session_id, index)),
        Provenance(A.harness, A.session_id, index),
        EventKind.MESSAGE,
        MessageContent("repeated 世界"),
        Role.USER,
    )


def tree(root):
    return {
        p: (p.is_dir(), p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
        for p in root.rglob("*")
    }


@pytest.fixture
def store(workspace, fake_clock):
    return HistoryStore(Target(workspace.work / "agent.json", workspace.work), clock=fake_clock.now)


def test_disabled_preview_creates_nothing_and_matches_subsequent_real_checkpoints(store, workspace):
    before = tree(workspace.root)
    with store.preview() as writer:
        writer.collect(A, (event(0),))
        expected = writer.collect(A, (event(1),))
        assert len(expected.events) == 2
    assert tree(workspace.root) == before and store.snapshot() is None
    with pytest.raises(HistoryConflict):
        _ = writer.snapshot
    with store.writer(create=True) as writer:
        writer.collect(A, (event(0),))
        actual = writer.collect(A, (event(1),))
    assert expected.version == 2 and actual.version == 2
    assert actual == replace(expected, version=2)


def test_existing_preview_rotates_and_rejects_rollback_without_mutating_files(
    store, workspace, fake_clock
):
    with store.writer(create=True) as writer:
        writer.collect(A, (event(),))
    before = tree(workspace.root)
    fake_clock.advance(86400)
    with store.preview() as writer:
        updated = writer.collect(A, (event(1),))
        assert len(updated.segments) == 2 and updated.segments[0].closed
        fake_clock.jump_wall(-86400)
        with pytest.raises(HistoryConflict):
            writer.collect(A, (event(2),))
    assert tree(workspace.root) == before and len(store.snapshot().events) == 1




def test_preview_detects_concurrent_index_change(store):
    with store.preview() as preview:
        store.enable()
        with pytest.raises(HistoryConflict):
            preview.collect(A, (event(),))
    assert store.snapshot().events == ()






def test_cumulative_loss_only_preview_predicts_real_commit_without_writing(store, workspace):
    with store.writer(create=True) as writer:
        first = writer.collect(A, (event(),), losses=(LossCounter('aux', 4),))
    before = tree(workspace.root)
    with store.preview() as writer:
        expected = writer.collect(A, (), losses=(LossCounter('aux', 8),))
        assert expected.events == first.events and expected.revision == first.revision
        assert expected.losses == (LossCounter("aux", 8),)
    assert tree(workspace.root) == before and store.snapshot() == first
    with store.writer() as writer:
        actual = writer.collect(A, (), losses=(LossCounter('aux', 8),))
    assert actual == expected
