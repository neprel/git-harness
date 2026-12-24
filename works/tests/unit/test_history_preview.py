"""Read-only storage simulation shares validation and retains no target artifacts."""

import hashlib
from dataclasses import replace

import pytest

from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    LossCounter,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
)
from git_harness.session import Target

pytestmark = pytest.mark.unit
A, B = SourceIdentity("fake", "source-A"), SourceIdentity("other", "source-B")


def cursor(source=A, count=1):
    return NativeCursor(
        source.harness,
        source.session_id,
        "v1",
        count,
        hashlib.sha256(str(count).encode()).hexdigest(),
    )


def event(index=0):
    return PortableEvent(
        "incoming",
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
        writer.checkpoint(A, (event(0),), cursor())
        expected = writer.checkpoint(A, (event(1),), cursor(count=2), validated_from=cursor())
        assert len(expected.events) == 2
    assert tree(workspace.root) == before and store.snapshot() is None
    with pytest.raises(HistoryConflict):
        _ = writer.snapshot
    with store.writer(create=True) as writer:
        writer.checkpoint(A, (event(0),), cursor())
        actual = writer.checkpoint(A, (event(1),), cursor(count=2), validated_from=cursor())
    assert expected.version == 1 and actual.version == 2
    assert actual == replace(expected, version=2)


def test_existing_preview_rotates_and_rejects_rollback_without_mutating_files(
    store, workspace, fake_clock
):
    with store.writer(create=True) as writer:
        writer.checkpoint(A, (event(),), cursor())
    before = tree(workspace.root)
    fake_clock.advance(86400)
    with store.preview() as writer:
        updated = writer.checkpoint(A, (event(1),), cursor(count=2), validated_from=cursor())
        assert len(updated.segments) == 2 and updated.segments[0].closed
        fake_clock.jump_wall(-86400)
        with pytest.raises(HistoryConflict):
            writer.checkpoint(A, (event(2),), cursor(count=3), validated_from=cursor(count=2))
    assert tree(workspace.root) == before and len(store.snapshot().events) == 1


def test_preview_import_and_resolution_never_publish_private_intent_or_mapping(store, workspace):
    with store.writer(create=True) as writer:
        writer.checkpoint(A, (event(),), cursor())
    before = tree(workspace.root)
    with store.preview() as writer:
        intent = writer.begin_import(B.harness)
        writer.record_import_result(
            intent["id"], B, verified=True, losses=(LossCounter("unsupported_image", 1),)
        )
        result = writer.complete_import(
            intent["id"],
            B,
            cursor(B),
            writer.snapshot.boundary,
            verified=True,
            losses=(LossCounter("unsupported_image", 1),),
        )
        assert B.key in result.sessions and not result.pending_import
    assert tree(workspace.root) == before and B.key not in store.snapshot().sessions


def test_preview_detects_concurrent_index_change(store):
    with store.preview() as preview:
        store.enable()
        with pytest.raises(HistoryConflict):
            preview.checkpoint(A, (event(),), cursor())
    assert store.snapshot().events == ()


def test_preview_detects_private_intent_change_even_when_index_is_identical(store):
    with store.writer(create=True) as writer:
        writer.checkpoint(A, (event(),), cursor())
    with store.preview() as preview:
        with store.writer() as writer:
            writer.begin_import(B.harness)
        with pytest.raises(HistoryConflict):
            _ = preview.snapshot
    assert store.status()["status"] == "import_pending"


def test_preview_never_performs_recovery_of_pending_publication(store, monkeypatch, workspace):
    from git_harness import history

    original = history._private_write

    def crash(path, raw, **kwargs):
        original(path, raw, **kwargs)
        if path == store.index_path:
            raise OSError("after index publication")

    monkeypatch.setattr(history, "_private_write", crash)
    with pytest.raises(OSError):
        store.enable()
    before = tree(workspace.root)
    with pytest.raises(HistoryConflict), store.preview():
        pytest.fail("read-only planning recovered a transaction")
    assert tree(workspace.root) == before and store.journal.exists()


def test_cumulative_loss_only_preview_predicts_real_commit_without_writing(store, workspace):
    with store.writer(create=True) as writer:
        first = writer.checkpoint(
            A, (event(),), cursor(), losses=(LossCounter("aux", 4),), history_context="profile"
        )
    before = tree(workspace.root)
    with store.preview() as writer:
        expected = writer.checkpoint(
            A,
            (),
            cursor(),
            validated_from=cursor(),
            losses=(LossCounter("aux", 8),),
            losses_cumulative=True,
            history_context="profile",
        )
        assert expected.events == first.events and expected.revision == first.revision
        assert expected.losses == (LossCounter("aux", 8),)
    assert tree(workspace.root) == before and store.snapshot() == first
    with store.writer() as writer:
        actual = writer.checkpoint(
            A,
            (),
            cursor(),
            validated_from=cursor(),
            losses=(LossCounter("aux", 8),),
            losses_cumulative=True,
            history_context="profile",
        )
    assert actual == expected
