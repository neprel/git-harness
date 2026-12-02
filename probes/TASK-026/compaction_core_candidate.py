"""Actual Core import/recovery/reuse of a public compatible summary; not a route."""

import hashlib
import json
from dataclasses import asdict

from compaction_fixture import REPLY, SEED, SUMMARY
from initialized_candidate import exclusive
from reference_create import _checked

from git_harness.activation import Budget
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity.history import decode
from git_harness.harnesses.antigravity.read_context import receipt_path
from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.history import (
    CompactionContent,
    EventKind,
    HistoryStore,
    HistoryWriter,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    SyncRequest,
    canonical_event_id,
    encode_event,
    synchronize,
)
from git_harness.session import NativeSession
from tests.support.history_harness import HistoryHarness


def source(root):
    return HistoryHarness("fixture", root / "portable-source")


def install(root, output, guard, timeout, target, environment):
    budget = Budget(timeout)
    guard()
    fixture = source(root)
    events = []
    for i, (role, kind, content) in enumerate(
        [
            (Role.USER, EventKind.MESSAGE, MessageContent(SEED)),
            (Role.ASSISTANT, EventKind.MESSAGE, MessageContent(REPLY)),
            (None, EventKind.COMPACTION, CompactionContent(SUMMARY)),
        ]
    ):
        provenance = Provenance("fixture", "source", i)
        events.append(
            PortableEvent(canonical_event_id(provenance), provenance, kind, content, role)
        )
    fixture.create("source", tuple(events))
    native = NativeSession("fixture", "source", target.launch_directory)
    prior = fixture.read_history(ReadHistoryRequest(native, budget.remaining()))
    store = HistoryStore(target)
    with store.writer(create=True, timeout=budget.remaining()) as writer:
        writer.checkpoint(
            SourceIdentity("fixture", "source"), prior.events, prior.cursor, initialize_source=True
        )
    before = store.snapshot()
    registry = {"fixture": fixture, "antigravity": HARNESSES["antigravity"]}
    complete = HistoryWriter.complete_import
    interrupted = [False]

    def stop_before_completion(self, *args, **kwargs):
        interrupted[0] = True
        raise OSError("controlled Core completion interruption")

    HistoryWriter.complete_import = stop_before_completion
    try:
        try:
            synchronize(
                store, registry, environment, SyncRequest(budget.remaining(), harness="antigravity")
            )
        except OSError as error:
            assert str(error) == "controlled Core completion interruption"
    finally:
        HistoryWriter.complete_import = complete
    assert interrupted[0]
    profile = root / "home/.gemini/antigravity-cli"
    candidates = sorted((profile / "conversations").glob("*.db"))
    assert len(candidates) == 1
    pending = store.import_path.read_bytes()
    recovered = synchronize(
        store, registry, environment, SyncRequest(budget.remaining(), harness="antigravity")
    )
    sid = recovered.target_session_id
    index_before = store.index_path.read_bytes()
    reused = synchronize(
        store, registry, environment, SyncRequest(budget.remaining(), harness="antigravity")
    )
    assert reused.target_session_id == sid and reused.direction == "reuse"
    assert store.index_path.read_bytes() == index_before
    assert sorted((profile / "conversations").glob("*.db")) == candidates
    assert not store.import_path.exists()
    after = store.snapshot()
    assert after.events == before.events and len(after.events) == 3
    checkpoint_entry = [
        entry
        for entry in after.sessions.values()
        if entry.source == SourceIdentity("antigravity", sid)
    ]
    assert len(checkpoint_entry) == 1
    context_omissions = [
        asdict(loss)
        for loss in checkpoint_entry[0].projection_losses
        if loss.reason == "antigravity.compaction_boundary_normalized"
    ]
    assert context_omissions == [
        {"reason": "antigravity.compaction_boundary_normalized", "count": 1}
    ]
    raw = (profile / "conversations" / (sid + ".db")).read_bytes()
    readback = decode(raw, sid)
    assert readback.cursor.record_count == 3
    for name, data in [
        ("candidate.db", raw),
        (
            "candidate-conversation_summaries.db",
            (profile / "conversation_summaries.db").read_bytes(),
        ),
        (
            "candidate-jetbox_summaries_proto.pb",
            (profile / "jetbox_summaries_proto.pb").read_bytes(),
        ),
        ("candidate.jsonl", b"".join(encode_event(e) for e in after.events)),
        ("core-import-index.json", index_before),
        ("core-pending-result.json", pending),
        (
            "core-import-receipt.json",
            receipt_path(
                NativeSession("antigravity", sid, target.launch_directory), root / "home"
            ).read_bytes(),
        ),
    ]:
        exclusive(
            output / name,
            _checked(data, environment.get("ANTIGRAVITY_CSRF_TOKEN", "task026-absent-token")),
        )
    evidence = {
        "interrupted_before_completion": True,
        "recovered_session": sid,
        "reused_session": reused.target_session_id,
        "native_candidates": 1,
        "canonical_events": 3,
        "canonical_prefix_unchanged": True,
        "reuse_index_bytes_unchanged": True,
        "pending_cleared": True,
        "context_omissions": context_omissions,
        "source": "synthetic portable fixture only; not a cross-harness route",
    }
    exclusive(output / "core-import.json", (json.dumps(evidence, indent=2) + "\n").encode())
    return {
        "native_id": sid,
        "trajectory_id": readback.events[0].provenance.source_id.rsplit(":", 1)[0],
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "cursor": asdict(readback.cursor),
        "candidate_created_exclusively": True,
        "native_admission_verified": False,
        "core_import": evidence,
    }


def checkpoint(root, output, target, environment, timeout):
    budget = Budget(timeout)
    store = HistoryStore(target)
    before = store.snapshot()
    registry = {"fixture": source(root), "antigravity": HARNESSES["antigravity"]}
    result = synchronize(
        store, registry, environment, SyncRequest(budget.remaining(), harness="antigravity")
    )
    after = store.snapshot()
    assert len(before.events) == 3 and len(after.events) == 5
    assert after.events[:3] == before.events
    assert result.added_count == 2
    once = store.index_path.read_bytes()
    repeat = synchronize(
        store, registry, environment, SyncRequest(budget.remaining(), harness="antigravity")
    )
    assert repeat.added_count == 0 and store.index_path.read_bytes() == once
    evidence = {
        "canonical_events": 5,
        "added_events": 2,
        "original_prefix_unchanged": True,
        "repeat_added_events": 0,
        "repeat_index_bytes_unchanged": True,
    }
    token = environment.get("ANTIGRAVITY_CSRF_TOKEN", "task026-absent-token")
    exclusive(output / "core-final-index.json", _checked(once, token))
    exclusive(
        output / "core-final.jsonl",
        _checked(b"".join(encode_event(e) for e in after.events), token),
    )
    exclusive(output / "core-final.json", (json.dumps(evidence, indent=2) + "\n").encode())
    return evidence
