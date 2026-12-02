"""Durable content-free candidates bind recovery to one verified native result."""

import hashlib
import json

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


def cursor(source):
    return NativeCursor(
        source.harness, source.session_id, "v1", 1, hashlib.sha256(b"prefix").hexdigest()
    )


@pytest.fixture
def store(workspace, fake_clock):
    result = HistoryStore(
        Target(workspace.work / "agent.json", workspace.work), clock=fake_clock.now
    )
    with result.writer(create=True) as writer:
        writer.checkpoint(
            A,
            (
                PortableEvent(
                    "input",
                    Provenance(A.harness, A.session_id, 0),
                    EventKind.MESSAGE,
                    MessageContent("private source contents"),
                    Role.USER,
                ),
            ),
            cursor(A),
        )
    return result


def test_known_result_survives_reopen_without_mapping_or_transcript_data(store):
    with store.writer() as writer:
        intent = writer.begin_import(B.harness)
        before = store.index_path.read_bytes()
        pending = writer.record_import_result(
            intent["id"], B, verified=True, losses=(LossCounter("unsupported_image", 1),)
        )
        assert store.index_path.read_bytes() == before
        private = store.import_path.read_bytes()
        assert b"private source contents" not in private
        writer.record_import_result(
            intent["id"], B, verified=True, losses=(LossCounter("unsupported_image", 1),)
        )
        assert store.import_path.read_bytes() == private
    with store.writer() as writer:
        assert writer.pending_import == pending and B.key not in writer.snapshot.sessions
        original = writer.snapshot
        with pytest.raises(HistoryConflict):
            writer.complete_import(intent["id"], B, cursor(B), original.boundary, verified=True)
        completed = writer.complete_import(
            intent["id"],
            B,
            cursor(B),
            original.boundary,
            verified=True,
            losses=(LossCounter("unsupported_image", 1),),
        )
        assert completed.events == original.events and not completed.pending_import
        assert completed.sessions[B.key].projection_losses == (LossCounter("unsupported_image", 1),)


def test_unverified_or_unrelated_result_cannot_replace_pending_candidate(store):
    with store.writer() as writer:
        intent = writer.begin_import(B.harness)
        before = store.import_path.read_bytes()
        for verified, source in [(False, B), (1, B), (True, A)]:
            with pytest.raises(HistoryConflict):
                writer.record_import_result(intent["id"], source, verified=verified)
            assert store.import_path.read_bytes() == before
        writer.record_import_result(intent["id"], B, verified=True)
        candidate = store.import_path.read_bytes()
        with pytest.raises(HistoryConflict):
            writer.record_import_result(
                intent["id"], SourceIdentity(B.harness, "other-id"), verified=True
            )
        assert store.import_path.read_bytes() == candidate


def test_recovery_preserves_candidate_if_private_fsync_failed_after_replace(store, monkeypatch):
    from git_harness import history

    original = history._private_write
    with store.writer() as writer:
        intent = writer.begin_import(B.harness)

        def crash(path, raw, **kwargs):
            original(path, raw, **kwargs)
            if path == store.import_path:
                raise OSError("after durable candidate replace")

        monkeypatch.setattr(history, "_private_write", crash)
        with pytest.raises(OSError):
            writer.record_import_result(intent["id"], B, verified=True)
    monkeypatch.setattr(history, "_private_write", original)
    with store.writer() as writer:
        assert writer.pending_import["candidate"]["source"]["session_id"] == B.session_id
        assert B.key not in writer.snapshot.sessions


def test_completed_mapping_with_disagreeing_restored_candidate_is_preserved_as_conflict(store):
    with store.writer() as writer:
        intent = writer.begin_import(B.harness)
        pending = writer.record_import_result(intent["id"], B, verified=True)
        writer.complete_import(intent["id"], B, cursor(B), writer.snapshot.boundary, verified=True)
    pending["candidate"]["source"]["session_id"] = "unrelated-native-result"
    store.import_path.write_text(json.dumps(pending))
    before = store.index_path.read_bytes()
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("unrelated restored candidate was discarded")
    assert store.index_path.read_bytes() == before and store.import_path.exists()
