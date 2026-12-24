"""Canonical source identities, durable publication and imported-prefix policy."""

import hashlib
import json
from dataclasses import replace

import pytest

from git_harness.history import (
    CompactionContent,
    EventKind,
    HistoryConflict,
    HistoryStore,
    Image,
    LossCounter,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    ToolCallContent,
    ToolResultContent,
)
from git_harness.session import Target

pytestmark = pytest.mark.unit
A = SourceIdentity("fake", "native-A")
B = SourceIdentity("other", "native-B")


def copy_shared(source, target):
    target.root.mkdir(parents=True, exist_ok=True)
    incoming = {segment.name for segment in source.snapshot().segments}
    if target.index_path.exists():
        for segment in json.loads(target.index_path.read_bytes())["segments"]:
            if segment["name"] not in incoming:
                (target.root / segment["name"]).unlink()
    for path in (
        source.index_path,
        *(source.root / segment.name for segment in source.snapshot().segments),
    ):
        (target.root / path.name).write_bytes(path.read_bytes())


def test_shared_copy_keeps_content_and_provenance_without_native_bindings(store, tmp_path):
    store.enable()
    text = "keep literal /Users/synthetic/project/path in conversation"
    with store.writer() as writer:
        original = writer.checkpoint(
            A, (event(text=text),), cursor(), history_context="/private/native-origin"
        )
    shared = json.loads(store.index_path.read_bytes())
    assert shared["version"] == 2
    assert (
        not {"cursor", "imported_cursor", "history_context", "import_id"}
        & shared["sessions"][A.key].keys()
    )
    assert b"/private/native-origin" not in store.index_path.read_bytes()
    assert store.snapshot().sessions[A.key].history_context == "/private/native-origin"
    receiving = HistoryStore(Target(tmp_path / "other" / "agent.json", tmp_path / "other"))
    copy_shared(store, receiving)
    copied = receiving.snapshot()
    assert copied.events == original.events and copied.source == A
    assert copied.portable_sessions == original.portable_sessions
    assert copied.sessions == {} and not receiving.runtime.exists()
    assert copied.events[0].content.text == text


def test_legacy_preview_preserves_bytes_and_normal_writer_converts_only_metadata(store):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor(), history_context="opaque-legacy")
    legacy = json.loads(store.index_path.read_bytes())
    legacy["version"] = 1
    legacy["sessions"] = json.loads(store.local_path.read_bytes())["sessions"]
    store.index_path.write_text(json.dumps(legacy))
    store.local_path.unlink()
    before = {p: p.read_bytes() for p in store.root.rglob("*") if p.is_file()}
    original = store.snapshot()
    with store.preview() as writer:
        assert writer.snapshot.sessions[A.key].history_context == "opaque-legacy"
    assert before == {p: p.read_bytes() for p in store.root.rglob("*") if p.is_file()}
    with store.writer():
        pass
    converted = store.snapshot()
    assert converted.version == 2 and converted.events == original.events
    assert converted.sessions == original.sessions
    assert converted.revision == original.revision
    assert converted.generation == original.generation + 1
    for segment in original.segments:
        assert (store.root / segment.name).read_bytes() == before[store.root / segment.name]
    assert (
        json.loads(store.local_path.read_bytes())["sessions"][A.key]["history_context"]
        == "opaque-legacy"
    )


def test_pull_extension_retains_older_local_binding_and_rejects_divergent_copy(store, tmp_path):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor(), history_context="local-A")
    receiving = HistoryStore(Target(tmp_path / "receiving" / "agent.json", tmp_path / "receiving"))
    copy_shared(store, receiving)
    with receiving.writer() as writer:
        original = writer.snapshot
        intent = writer.begin_import(B.harness)
        writer.complete_import(
            intent["id"], B, cursor(B), original.boundary, verified=True, history_context="local-B"
        )
        writer.checkpoint(B, (event(1, source=B),), cursor(B, 2), validated_from=cursor(B))
    local_before = store.local_path.read_bytes()
    copy_shared(receiving, store)
    pulled = store.snapshot()
    assert pulled.source == B and set(pulled.sessions) == {A.key}
    assert pulled.sessions[A.key].history_context == "local-A"
    assert store.local_path.read_bytes() == local_before
    assert B.key in pulled.portable_sessions
    divergent = HistoryStore(Target(tmp_path / "divergent" / "agent.json", tmp_path / "divergent"))
    divergent.enable()
    with divergent.writer() as writer:
        writer.checkpoint(A, (event(text="different branch"),), cursor())
    copy_shared(divergent, store)
    with pytest.raises(HistoryConflict, match="different canonical prefix"):
        store.snapshot()
    assert store.local_path.read_bytes() == local_before


def cursor(source=A, count=1, *, digest=None):
    return NativeCursor(
        source.harness,
        source.session_id,
        "synthetic-v1",
        count,
        digest or hashlib.sha256(f"prefix-{count}".encode()).hexdigest(),
        count * 10,
    )


def event(position=0, text="identical 世界", source=A):
    return PortableEvent(
        "caller-id",
        Provenance(source.harness, source.session_id, position),
        EventKind.MESSAGE,
        MessageContent(text),
        Role.USER,
    )


@pytest.fixture
def store(workspace, fake_clock):
    target = Target(workspace.work / "agent.json", workspace.work)
    target.path.write_text('{"agent_id":"test","harness":"fake","fake":{"session_id":"native-A"}}')
    return HistoryStore(target, clock=fake_clock.now)


def test_compatible_pull_pairs_independent_local_generations_without_losing_refs(store, tmp_path):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor(), history_context="local-A")
    remote = HistoryStore(Target(tmp_path / "remote/agent.json", tmp_path / "remote"))
    copy_shared(store, remote)
    for number in range(6):
        source = SourceIdentity("other", f"local-only-{number}")
        with store.writer() as writer:
            intent = writer.begin_import(source.harness)
            writer.complete_import(
                intent["id"],
                source,
                cursor(source),
                writer.snapshot.boundary,
                verified=True,
                history_context="retained-local-origin",
            )
    with remote.writer() as writer:
        intent = writer.begin_import(B.harness)
        writer.complete_import(intent["id"], B, cursor(B), writer.snapshot.boundary, verified=True)
        writer.checkpoint(B, (event(1, source=B),), cursor(B, 2), validated_from=cursor(B))
    saved = store.snapshot().sessions
    assert store.snapshot().generation == 8 and remote.snapshot().generation == 4
    copy_shared(remote, store)
    before = store.local_path.read_bytes()
    observed = store.snapshot()
    assert observed.sessions == saved and len(observed.events) == 2
    assert store.local_path.read_bytes() == before
    with store.writer():
        pass
    paired = store.snapshot()
    assert paired.sessions == saved and paired.events == observed.events
    assert paired.generation == observed.generation + 1
    shared = json.loads(store.index_path.read_bytes())
    assert all(value["generation"] <= shared["generation"] for value in shared["sessions"].values())
    assert (
        json.loads(store.local_path.read_bytes())["shared_sha256"]
        == hashlib.sha256(store.index_path.read_bytes()).hexdigest()
    )


def test_physical_pin_detects_local_only_context_change(store):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor(), history_context="captured-origin")
    pin = store.pin()
    shared = store.index_path.read_bytes()
    local = json.loads(store.local_path.read_bytes())
    local["sessions"][A.key]["history_context"] = "different-origin"
    store.local_path.write_text(json.dumps(local))
    assert store.index_path.read_bytes() == shared
    with pytest.raises(HistoryConflict, match="prepared history changed"):
        store.check_pin(pin)


def test_orphaned_local_checkpoint_is_not_disabled_or_empty_history(store):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (), cursor(A, 0), history_context="known-local-origin")
    store.index_path.unlink()
    before = {path: path.read_bytes() for path in store.root.rglob("*") if path.is_file()}
    assert store.status() == {"status": "conflict"}
    with pytest.raises(HistoryConflict):
        store.enable()
    assert before == {path: path.read_bytes() for path in store.root.rglob("*") if path.is_file()}


def test_optional_context_preserves_old_shape_and_round_trips_checkpoint(store):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor())
    assert "history_context" not in json.loads(store.index_path.read_text())["sessions"][A.key]
    assert store.snapshot().sessions[A.key].history_context is None
    with store.writer() as writer:
        writer.checkpoint(A, (), cursor(), validated_from=cursor(), history_context="opaque-origin")
    assert store.snapshot().sessions[A.key].history_context == "opaque-origin"
    before = store.index_path.read_bytes()
    with store.writer() as writer:
        writer.checkpoint(A, (), cursor(), validated_from=cursor(), history_context="opaque-origin")
        with pytest.raises(HistoryConflict, match="changed its saved read context"):
            writer.checkpoint(A, (), cursor(), validated_from=cursor(), history_context="different")
    assert store.index_path.read_bytes() == before


@pytest.mark.parametrize("bad", [None, 1, {}, "", "\0"])
def test_provided_invalid_checkpoint_context_is_not_treated_as_absent(store, bad):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor())
    value = json.loads(store.index_path.read_text())
    value["sessions"][A.key]["history_context"] = bad
    store.index_path.write_text(json.dumps(value))
    before = store.index_path.read_bytes()
    with pytest.raises(HistoryConflict):
        store.snapshot()
    assert store.index_path.read_bytes() == before


def test_import_candidate_context_requires_exact_completion_and_promotion(store):
    store.enable()
    with store.writer() as writer:
        first = writer.checkpoint(A, (event(),), cursor())
        intent = writer.begin_import(B.harness)
        writer.record_import_result(intent["id"], B, verified=True, history_context="opaque-import")
        before = store.import_path.read_bytes()
        for context in (None, "different"):
            with pytest.raises(HistoryConflict):
                writer.record_import_result(intent["id"], B, verified=True, history_context=context)
            with pytest.raises(HistoryConflict):
                writer.complete_import(
                    intent["id"],
                    B,
                    cursor(B),
                    first.boundary,
                    verified=True,
                    history_context=context,
                )
        assert store.import_path.read_bytes() == before
        result = writer.complete_import(
            intent["id"],
            B,
            cursor(B),
            first.boundary,
            verified=True,
            history_context="opaque-import",
        )
        assert result.sessions[B.key].history_context == "opaque-import"
    assert not store.import_path.exists()
    assert store.snapshot().sessions[B.key].history_context == "opaque-import"
    # Publication can complete before the pending intent is retired.
    store.import_path.write_bytes(before)
    with store.writer() as writer:
        assert writer.pending_import is None
    pending = json.loads(before)
    pending["candidate"]["history_context"] = "foreign"
    store.import_path.write_text(json.dumps(pending))
    unresolved = store.import_path.read_bytes()
    index = store.index_path.read_bytes()
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("mismatched committed candidate must not be retired")
    assert store.import_path.read_bytes() == unresolved and store.index_path.read_bytes() == index


def test_disabled_reader_never_creates_opt_in_or_auxiliary_files(store):
    before = set(store.target.path.parent.iterdir())
    assert store.snapshot() is None and store.status() == {"status": "disabled"}
    assert set(store.target.path.parent.iterdir()) == before
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("disabled store became writable")
    assert not store.root.exists()


def test_enable_checkpoint_repeated_text_and_read_only_snapshot(store):
    assert store.enable().revision == 0
    first_cursor = cursor(count=2)
    with store.writer() as writer:
        result = writer.checkpoint(A, (event(0), event(1)), first_cursor)
        assert result.revision == 1 and len(result.events) == 2
        assert result.events[0].event_id != result.events[1].event_id
        before = store.index_path.read_bytes()
        assert (
            writer.checkpoint(A, (event(0), event(1)), first_cursor, validated_from=first_cursor)
            == result
        )
        assert store.index_path.read_bytes() == before
    files = {
        p: (p.stat().st_mtime_ns, p.read_bytes()) for p in store.root.rglob("*") if p.is_file()
    }
    assert store.snapshot() == result
    assert files == {
        p: (p.stat().st_mtime_ns, p.read_bytes()) for p in store.root.rglob("*") if p.is_file()
    }
    with pytest.raises(HistoryConflict):
        _ = writer.snapshot


def test_exact_cursor_payload_and_source_guards_preserve_all_data(store):
    store.enable()
    old = cursor(count=1)
    with store.writer() as writer:
        first = writer.checkpoint(A, (event(),), old)
    before = store.index_path.read_bytes()
    cases = [
        (A, (event(1),), cursor(count=2), None),
        (B, (event(1, source=B),), cursor(B, 2), None),
        (A, (), cursor(count=0), old),
        (A, (), replace(old, prefix_sha256="0" * 64), old),
        (A, (event(0, "changed prior payload"),), cursor(count=2), old),
        (A, (event(2),), cursor(count=2), old),
    ]
    for source, events, new, previous in cases:
        with store.writer() as writer, pytest.raises(HistoryConflict):
            writer.checkpoint(source, events, new, validated_from=previous)
        assert store.index_path.read_bytes() == before and store.snapshot() == first


def test_imported_prefix_and_omitted_canonical_events_are_not_new_history(store):
    store.enable()
    with store.writer() as writer:
        original = writer.checkpoint(
            A,
            (
                replace(
                    event(0),
                    content=MessageContent("identical 世界", (Image("image/png", "aW1hZ2U="),)),
                ),
                event(1),
            ),
            cursor(count=2),
        )
        intent = writer.begin_import(B.harness)
        imported = cursor(
            B, 1
        )  # one native record represents a lossy projection of two canonical records
        result = writer.complete_import(
            intent["id"],
            B,
            imported,
            original.boundary,
            verified=True,
            losses=(LossCounter("unsupported_image", 1),),
        )
        assert result.revision == original.revision and len(result.events) == 2
        assert result.source == A
        assert result.events[0].content.images == original.events[0].content.images
        next_cursor = cursor(B, 2)
        updated = writer.checkpoint(
            B,
            (event(0, "native imported representation", B), event(1, source=B)),
            next_cursor,
            validated_from=imported,
        )
        assert len(updated.events) == 3 and updated.source == B
        assert [value.content.text for value in updated.events] == ["identical 世界"] * 3
        assert updated.sessions[B.key].projection_losses == (LossCounter("unsupported_image", 1),)
        with pytest.raises(HistoryConflict):
            writer.checkpoint(
                A,
                (event(2, "independent old-source extension"),),
                cursor(count=3),
                validated_from=cursor(count=2),
            )


def test_interrupted_unverified_native_import_blocks_retry_until_definite_resolution(store):
    store.enable()
    with store.writer() as writer:
        first = writer.checkpoint(A, (event(),), cursor())
        intent = writer.begin_import(B.harness)
    assert store.snapshot().events == first.events
    assert store.status()["status"] == "import_pending"
    with store.writer() as writer:
        with pytest.raises(HistoryConflict):
            writer.checkpoint(A, (), cursor(), validated_from=cursor())
        with pytest.raises(HistoryConflict):
            writer.complete_import(intent["id"], B, cursor(B), first.boundary, verified=False)
        with pytest.raises(HistoryConflict):
            writer.abort_import(intent["id"], definite_failure=False)
        writer.abort_import(intent["id"], definite_failure=True)
        assert not writer.snapshot.pending_import
    assert store.snapshot().events == first.events


def test_loss_counters_and_snapshot_arguments_are_independent(store):
    store.enable()
    with store.writer() as writer:
        first = writer.checkpoint(
            A, (event(),), cursor(), losses=(LossCounter("private_reasoning", 2),)
        )
        assert first.losses == (LossCounter("private_reasoning", 2),)
        second = writer.checkpoint(
            A,
            (),
            cursor(count=2),
            validated_from=cursor(),
            losses=(LossCounter("private_reasoning", 3),),
        )
        assert second.revision == first.revision and second.losses[0].count == 5
        assert (
            writer.checkpoint(
                A,
                (),
                cursor(count=2),
                validated_from=cursor(count=2),
                losses=(LossCounter("private_reasoning", 3),),
            )
            .losses[0]
            .count
            == 5
        )


def test_completed_tools_are_linked_in_order_and_incomplete_tools_never_publish(store):
    store.enable()
    call = PortableEvent(
        "call",
        Provenance(A.harness, A.session_id, 0),
        EventKind.TOOL_CALL,
        ToolCallContent("native-call", "read", {"path": "a"}),
        Role.ASSISTANT,
    )
    result = PortableEvent(
        "result",
        Provenance(A.harness, A.session_id, 1),
        EventKind.TOOL_RESULT,
        ToolResultContent("native-call", "read result"),
        Role.TOOL,
    )
    with store.writer() as writer:
        with pytest.raises(HistoryConflict):
            writer.checkpoint(A, (call,), cursor())
        snapshot = writer.checkpoint(A, (call, result), cursor(count=2))
        snapshot.events[0].content.arguments["path"] = "mutated external snapshot"
        assert writer.snapshot.events[0].content.arguments["path"] == "a"
    assert store.snapshot().events[1].content.call_id == "native-call"


def test_store_does_not_parse_native_files_or_create_other_auxiliary_records(store):
    source = store.target.path.parent / "native-transcript.jsonl"
    source.write_bytes(b"opaque source must remain untouched\n")
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor())
    assert source.read_bytes() == b"opaque source must remain untouched\n"
    assert not (store.target.path.parent / "watchers").exists()


@pytest.mark.parametrize("verified", [False, 1, "true"])
def test_materialization_requires_a_strict_verified_result(store, verified):
    store.enable()
    with store.writer() as writer:
        snapshot = writer.checkpoint(A, (event(),), cursor())
        intent = writer.begin_import(B.harness)
        with pytest.raises(HistoryConflict):
            writer.complete_import(intent["id"], B, cursor(B), snapshot.boundary, verified=verified)
        assert writer.pending_import["id"] == intent["id"]


def test_unrelated_import_identity_and_boundary_cannot_claim_projection(store):
    store.enable()
    with store.writer() as writer:
        first = writer.checkpoint(A, (event(0), event(1)), cursor(count=2))
        intent = writer.begin_import(B.harness)
        before = store.index_path.read_bytes()
        with pytest.raises(HistoryConflict):
            writer.complete_import(intent["id"], A, cursor(), first.boundary, verified=True)
        with pytest.raises(HistoryConflict):
            writer.complete_import(
                intent["id"],
                B,
                cursor(B),
                replace(first.boundary, canonical_revision=0),
                verified=True,
            )
        assert store.index_path.read_bytes() == before
        writer.abort_import(intent["id"], definite_failure=True)


def test_compaction_is_durable_and_does_not_replace_original_events(store):
    store.enable()
    compacted = PortableEvent(
        "summary",
        Provenance(A.harness, A.session_id, 1),
        EventKind.COMPACTION,
        CompactionContent("completed context summary"),
        Role.ASSISTANT,
    )
    with store.writer() as writer:
        result = writer.checkpoint(A, (event(0), compacted, event(2)), cursor(count=3))
    assert store.snapshot() == result
    assert result.events[0].content.text == result.events[2].content.text
    assert result.events[1].content.summary == "completed context summary"


@pytest.mark.parametrize("layout", ["root", "index_path", "runtime", "import_path"])
def test_history_aliases_fail_closed_without_touching_destination(store, workspace, layout):
    destination = workspace.root / "protected"
    destination.mkdir()
    sentinel = destination / "sentinel"
    sentinel.write_bytes(b"preserve")
    path = getattr(store, layout)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(destination, target_is_directory=True)
    assert store.status()["status"] == "conflict"
    with pytest.raises(HistoryConflict):
        store.enable()
    assert sentinel.read_bytes() == b"preserve"
    assert set(destination.iterdir()) == {sentinel}


@pytest.mark.parametrize(
    "mutation",
    [
        "version",
        "revision",
        "segments_type",
        "sessions_type",
        "identities",
        "segment_order",
        "segment_size",
        "segment_count",
        "segment_open",
        "segment_bytes",
        "last_date",
        "source_missing",
        "source_wrong",
        "checkpoint_key",
        "checkpoint_generation",
        "checkpoint_source",
        "checkpoint_rewind",
        "checkpoint_missing",
        "checkpoint_boundary",
        "projection_without_import",
        "projection_losses_without_import",
        "cursor_digest",
        "cursor_branch",
        "losses_type",
        "losses_duplicate",
        "losses_content",
    ],
)
def test_corrupt_index_never_changes_canonical_or_external_bytes(store, mutation):
    import json

    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(0), event(1)), cursor(count=2))
    index = json.loads(store.index_path.read_bytes())
    segment = index["segments"][0]
    checkpoint = index["sessions"][A.key]
    local = json.loads(store.local_path.read_bytes())
    local_mutation = mutation in {
        "checkpoint_source",
        "checkpoint_rewind",
        "cursor_digest",
        "cursor_branch",
    }
    if local_mutation:
        checkpoint = local["sessions"][A.key]
    match mutation:
        case "version":
            index["version"] = True
        case "revision":
            index["revision"] = 3
        case "segments_type":
            index["segments"] = {}
        case "sessions_type":
            index["sessions"] = []
        case "identities":
            index["identities"] = {}
        case "segment_order":
            index["segments"].append(dict(segment))
        case "segment_size":
            segment["size"] = 0
        case "segment_count":
            segment["events"] = 3
        case "segment_open":
            segment["closed"] = "true"
        case "segment_bytes":
            segment["sha256"] = "0" * 64
        case "last_date":
            index["last_date"] = "2020-01-01"
        case "source_missing":
            index["source"] = None
        case "source_wrong":
            index["source"]["session_id"] = "unknown"
        case "checkpoint_key":
            index["sessions"]["a" * 64] = index["sessions"].pop(A.key)
        case "checkpoint_generation":
            checkpoint["generation"] = index["generation"] + 1
        case "checkpoint_source":
            checkpoint["cursor"]["session_id"] = "another"
        case "checkpoint_rewind":
            checkpoint["cursor"]["record_count"] = 0
        case "checkpoint_missing":
            index["sessions"] = {}
        case "checkpoint_boundary":
            checkpoint["boundary"]["last_event_id"] = "unrelated"
        case "projection_without_import":
            checkpoint["projection"] = dict(checkpoint["boundary"])
        case "projection_losses_without_import":
            checkpoint["projection_losses"] = [{"reason": "lost", "count": 1}]
        case "cursor_digest":
            checkpoint["cursor"]["prefix_sha256"] = "bad"
        case "cursor_branch":
            checkpoint["cursor"]["branch_head"] = ""
        case "losses_type":
            index["losses"] = {}
        case "losses_duplicate":
            index["losses"] = [{"reason": "lost", "count": 1}] * 2
        case "losses_content":
            index["losses"] = [{"reason": "private output text", "count": 1}]
    if local_mutation:
        store.local_path.write_text(json.dumps(local))
    else:
        store.index_path.write_text(json.dumps(index))
    before = {p: p.read_bytes() for p in store.root.rglob("*") if p.is_file()}
    assert store.status()["status"] == "conflict"
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("corrupt index became writable")
    assert before == {p: p.read_bytes() for p in store.root.rglob("*") if p.is_file()}


@pytest.mark.parametrize("defect", ["orphan", "reused", "reverse"])
def test_tool_link_conflicts_preserve_the_previous_checkpoint(store, defect):
    store.enable()
    call = PortableEvent(
        "call",
        Provenance(A.harness, A.session_id, 0),
        EventKind.TOOL_CALL,
        ToolCallContent("same-call", "read", {}),
        Role.ASSISTANT,
    )
    result = PortableEvent(
        "result",
        Provenance(A.harness, A.session_id, 1),
        EventKind.TOOL_RESULT,
        ToolResultContent("same-call", "done"),
        Role.TOOL,
    )
    events = {
        "orphan": (result,),
        "reused": (
            call,
            result,
            replace(call, provenance=replace(call.provenance, record_index=2)),
        ),
        "reverse": (
            replace(result, provenance=call.provenance),
            replace(call, provenance=result.provenance),
        ),
    }[defect]
    before = store.index_path.read_bytes()
    with store.writer() as writer, pytest.raises(HistoryConflict):
        writer.checkpoint(A, events, cursor(count=3))
    assert store.index_path.read_bytes() == before


@pytest.mark.parametrize("failure_directory", ["parent", "history"])
def test_new_history_directory_durability_failure_does_not_publish_opt_in(
    store, monkeypatch, failure_directory
):
    from git_harness import history

    original = history._fsync_directory
    failed = store.root.parent if failure_directory == "parent" else store.root

    def interrupt(path):
        if path == failed:
            raise OSError("directory durability unavailable")
        original(path)

    monkeypatch.setattr(history, "_fsync_directory", interrupt)
    with pytest.raises(OSError):
        store.enable()
    assert not store.index_path.exists()
    assert store.status() == {"status": "disabled"}
    monkeypatch.setattr(history, "_fsync_directory", original)
    assert store.enable().events == ()


@pytest.mark.parametrize("missing", [False, True])
def test_past_source_checkpoint_must_still_cover_its_canonical_records(store, missing):
    import json

    store.enable()
    with store.writer() as writer:
        first = writer.checkpoint(A, (event(),), cursor())
        intent = writer.begin_import(B.harness)
        writer.complete_import(intent["id"], B, cursor(B), first.boundary, verified=True)
        writer.checkpoint(B, (event(1, source=B),), cursor(B, 2), validated_from=cursor(B))
    index = json.loads(store.index_path.read_bytes())
    if missing:
        del index["sessions"][A.key]
        store.index_path.write_text(json.dumps(index))
    else:
        local = json.loads(store.local_path.read_bytes())
        local["sessions"][A.key]["cursor"]["record_count"] = 0
        store.local_path.write_text(json.dumps(local))
    before = store.index_path.read_bytes()
    assert store.status()["status"] == "conflict"
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("old source records lost their exact checkpoint")
    assert store.index_path.read_bytes() == before


def test_deliberate_empty_source_transition_keeps_omissions_and_accepts_first_real_event(store):
    store.enable()
    old = cursor(A, 2)  # native records omitted from canonical storage
    empty_b = cursor(B, 0)
    with store.writer() as writer:
        original = writer.checkpoint(A, (), old, losses=(LossCounter("private_reasoning", 2),))
        before = store.index_path.read_bytes()
        with pytest.raises(HistoryConflict):
            writer.checkpoint(B, (), empty_b)
        with pytest.raises(HistoryConflict):
            writer.checkpoint(B, (), empty_b, validated_from=old, initialize_source=True)
        assert store.index_path.read_bytes() == before
        selected = writer.checkpoint(B, (), empty_b, initialize_source=True)
        assert selected.events == () and selected.revision == 0
        assert selected.source == B and selected.sessions[A.key] == original.sessions[A.key]
        assert selected.losses == original.losses == (LossCounter("private_reasoning", 2),)
        assert selected.sessions[B.key].cursor == empty_b
        assert selected.sessions[B.key].imported_cursor is None
        result = writer.checkpoint(B, (event(0, source=B),), cursor(B), validated_from=empty_b)
        assert len(result.events) == 1 and result.events[0].provenance.session_id == B.session_id
        assert result.sessions[A.key] == original.sessions[A.key]
        assert result.losses == original.losses
        with pytest.raises(HistoryConflict):
            writer.checkpoint(A, (event(2),), cursor(A, 3), validated_from=old)
    assert store.snapshot() == result


@pytest.mark.parametrize("source", [A, B])
def test_first_source_initialization_never_replaces_nonempty_history(store, source):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor())
        before = store.index_path.read_bytes()
        with pytest.raises(HistoryConflict):
            writer.checkpoint(source, (), cursor(source), initialize_source=True)
        assert store.index_path.read_bytes() == before


def test_first_source_initialization_does_not_bypass_pending_import(store):
    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (event(),), cursor())
        intent = writer.begin_import(B.harness)
        before = store.index_path.read_bytes()
        with pytest.raises(HistoryConflict):
            writer.checkpoint(B, (), cursor(B, 0), initialize_source=True)
        assert writer.pending_import == intent
        assert store.index_path.read_bytes() == before


@pytest.mark.parametrize("explicit", [None, 1, "true"])
def test_first_source_initialization_requires_an_explicit_boolean(store, explicit):
    from git_harness.errors import GitHarnessError

    store.enable()
    with store.writer() as writer:
        writer.checkpoint(A, (), cursor(A, 0))
        before = store.index_path.read_bytes()
        with pytest.raises(GitHarnessError):
            writer.checkpoint(B, (), cursor(B, 0), initialize_source=explicit)
        assert store.index_path.read_bytes() == before


def test_cumulative_losses_catch_up_same_cursor_without_event_rewrite_or_duplicate(store):
    store.enable()
    with store.writer() as writer:
        initial = writer.checkpoint(
            A,
            (event(),),
            cursor(),
            losses=(LossCounter("omitted_auxiliary", 4), LossCounter("other", 2)),
            history_context="exact-profile",
        )
        segments = {part.name: (store.root / part.name).read_bytes() for part in initial.segments}
        updated = writer.checkpoint(
            A,
            (),
            cursor(),
            validated_from=cursor(),
            losses=(LossCounter("omitted_auxiliary", 8), LossCounter("other", 2)),
            losses_cumulative=True,
            history_context="exact-profile",
        )
        assert updated.events == initial.events and updated.revision == initial.revision
        assert updated.generation == initial.generation + 1
        assert updated.sessions[A.key].cursor == initial.sessions[A.key].cursor
        assert {v.reason: v.count for v in updated.losses} == {"omitted_auxiliary": 8, "other": 2}
        assert updated.sessions[A.key].source_losses == updated.losses
        assert {
            part.name: (store.root / part.name).read_bytes() for part in updated.segments
        } == segments
        original = store.index_path.read_bytes(), store.local_path.read_bytes()
        repeated = writer.checkpoint(
            A,
            (),
            cursor(),
            validated_from=cursor(),
            losses=updated.sessions[A.key].source_losses,
            losses_cumulative=True,
            history_context="exact-profile",
        )
        assert repeated == updated
        assert (store.index_path.read_bytes(), store.local_path.read_bytes()) == original


@pytest.mark.parametrize(
    "losses", [(), (LossCounter("omitted_auxiliary", 3),), (LossCounter("different", 8),)]
)
def test_cumulative_counter_decrease_or_disappearance_refuses_without_write(store, losses):
    with store.writer(create=True) as writer:
        first = writer.checkpoint(
            A, (event(),), cursor(), losses=(LossCounter("omitted_auxiliary", 4),)
        )
    before = store.index_path.read_bytes(), store.local_path.read_bytes()
    with store.writer() as writer, pytest.raises(HistoryConflict, match="loss count decreased"):
        writer.checkpoint(
            A, (), cursor(), validated_from=cursor(), losses=losses, losses_cumulative=True
        )
    assert (store.index_path.read_bytes(), store.local_path.read_bytes()) == before
    assert store.snapshot() == first


@pytest.mark.parametrize("context", [None, "other-profile"])
def test_cumulative_mode_requires_exact_remembered_context(store, context):
    with store.writer(create=True) as writer:
        writer.checkpoint(
            A,
            (event(),),
            cursor(),
            losses=(LossCounter("lost", 1),),
            history_context="selected-profile",
        )
    before = store.index_path.read_bytes(), store.local_path.read_bytes()
    with store.writer() as writer, pytest.raises(HistoryConflict):
        writer.checkpoint(
            A,
            (),
            cursor(),
            validated_from=cursor(),
            losses=(LossCounter("lost", 2),),
            losses_cumulative=True,
            history_context=context,
        )
    assert (store.index_path.read_bytes(), store.local_path.read_bytes()) == before


def test_imported_source_loss_delta_preserves_other_sources_and_canonical_authority(store):
    with store.writer(create=True) as writer:
        first = writer.checkpoint(A, (event(),), cursor(), losses=(LossCounter("aux", 4),))
        intent = writer.begin_import(B.harness)
        imported = writer.complete_import(
            intent["id"],
            B,
            cursor(B),
            first.boundary,
            verified=True,
            native_losses=(LossCounter("aux", 7),),
            history_context="profile-B",
        )
        assert imported.source == A
        updated = writer.checkpoint(
            B,
            (),
            cursor(B),
            validated_from=cursor(B),
            losses=(LossCounter("aux", 9),),
            losses_cumulative=True,
            history_context="profile-B",
        )
        assert updated.losses == (LossCounter("aux", 13),)
        assert updated.sessions[A.key].source_losses == (LossCounter("aux", 4),)
        assert updated.sessions[B.key].source_losses == (LossCounter("aux", 9),)
        assert (
            updated.sessions[B.key].projection == first.boundary and updated.events == first.events
        )
        assert updated.source == A
        extended = writer.checkpoint(
            B,
            (event(1, source=B),),
            cursor(B, 2),
            validated_from=cursor(B),
            losses=(LossCounter("aux", 10),),
            losses_cumulative=True,
            history_context="profile-B",
        )
        assert extended.source == B and len(extended.events) == 2
        assert extended.losses == (LossCounter("aux", 14),)
        before = store.index_path.read_bytes()
        with pytest.raises(HistoryConflict, match="older canonical boundary"):
            writer.checkpoint(
                A,
                (),
                cursor(),
                validated_from=cursor(),
                losses=(LossCounter("aux", 5),),
                losses_cumulative=True,
            )
        assert store.index_path.read_bytes() == before and writer.snapshot == extended


def test_valid_legacy_loss_ledger_catches_up_without_cursor_or_event_migration(store):
    with store.writer(create=True) as writer:
        first = writer.checkpoint(A, (event(),), cursor(), losses=(LossCounter("lost", 4),))
    legacy = json.loads(store.index_path.read_bytes())
    legacy["version"] = 1
    legacy["sessions"] = json.loads(store.local_path.read_bytes())["sessions"]
    store.index_path.write_text(json.dumps(legacy))
    store.local_path.unlink()
    before = {s.name: (store.root / s.name).read_bytes() for s in first.segments}
    with store.writer() as writer:
        result = writer.checkpoint(
            A,
            (),
            cursor(),
            validated_from=cursor(),
            losses=(LossCounter("lost", 8),),
            losses_cumulative=True,
            history_context="verified-legacy-origin",
        )
    assert (
        result.version == 2 and result.events == first.events and result.revision == first.revision
    )
    assert result.sessions[A.key].cursor == first.sessions[A.key].cursor
    assert result.losses == (LossCounter("lost", 8),)
    assert {s.name: (store.root / s.name).read_bytes() for s in result.segments} == before


@pytest.mark.parametrize("legacy", [False, True])
def test_missing_recorded_loss_basis_is_not_guessed_zero(store, legacy):
    with store.writer(create=True) as writer:
        writer.checkpoint(A, (event(),), cursor())
    shared = json.loads(store.index_path.read_bytes())
    if legacy:
        shared["version"] = 1
        shared["sessions"] = json.loads(store.local_path.read_bytes())["sessions"]
        store.local_path.unlink()
    del shared["sessions"][A.key]["source_losses"]
    store.index_path.write_text(json.dumps(shared))
    before = store.index_path.read_bytes()
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("invalid missing basis accepted")
    assert store.index_path.read_bytes() == before


@pytest.mark.parametrize("bad", ["rewind", "prefix", "format", "source", "unvalidated"])
def test_cumulative_mode_does_not_bypass_existing_lineage_guards(store, bad):
    with store.writer(create=True) as writer:
        first = writer.checkpoint(A, (event(),), cursor(), losses=(LossCounter("aux", 1),))
    source = A
    future = cursor()
    validated = cursor()
    if bad == "rewind":
        future = cursor(count=0)
    elif bad == "prefix":
        future = replace(future, prefix_sha256="0" * 64)
    elif bad == "format":
        future = replace(future, format_version="unsupported")
    elif bad == "source":
        source, future, validated = B, cursor(B), None
    else:
        validated = None
    before = store.index_path.read_bytes(), store.local_path.read_bytes()
    with store.writer() as writer, pytest.raises(HistoryConflict):
        writer.checkpoint(
            source,
            (),
            future,
            validated_from=validated,
            losses=(LossCounter("aux", 2),),
            losses_cumulative=True,
        )
    assert (store.index_path.read_bytes(), store.local_path.read_bytes()) == before
    assert store.snapshot() == first


def test_valid_recorded_zero_basis_and_mixed_new_reason_totals_are_not_double_counted(store):
    with store.writer(create=True) as writer:
        first = writer.checkpoint(A, (event(),), cursor())
        totals = (LossCounter("first", 3), LossCounter("second", 2))
        next_snapshot = writer.checkpoint(
            A, (), cursor(), validated_from=cursor(), losses=totals, losses_cumulative=True
        )
        assert next_snapshot.losses == totals and next_snapshot.events == first.events
        updated = writer.checkpoint(
            A,
            (),
            cursor(),
            validated_from=cursor(),
            losses=(LossCounter("first", 4), LossCounter("second", 2), LossCounter("third", 1)),
            losses_cumulative=True,
        )
        assert {loss.reason: loss.count for loss in updated.losses} == {
            "first": 4,
            "second": 2,
            "third": 1,
        }
        assert updated.events == first.events and updated.revision == first.revision


def test_actual_sqlite_auxiliary_growth_updates_existing_ledger_and_shrink_refuses(store):
    from git_harness.harnesses.antigravity import history as adapter_history
    from tests.unit.test_antigravity_history import SID, candidate, edited

    raw = candidate()
    initial = adapter_history.decode(raw, SID)
    source = SourceIdentity("antigravity", SID)
    # Existing incremental checkpoints are a valid old basis; no cursor/index migration.
    with store.writer(create=True) as writer:
        first = writer.checkpoint(
            source,
            initial.events,
            initial.cursor,
            losses=initial.losses,
            history_context="captured-native-profile",
        )
    changed = edited(
        raw, "INSERT INTO gen_metadata(idx,data,size) VALUES(?,?,?)", (37, b"synthetic", 9)
    )
    result = adapter_history.decode(changed, SID, initial.cursor)
    assert result.events == () and result.cursor == initial.cursor
    with store.writer() as writer:
        updated = writer.checkpoint(
            source,
            result.events,
            result.cursor,
            validated_from=initial.cursor,
            losses=result.losses,
            losses_cumulative=True,
            history_context="captured-native-profile",
        )
        assert (
            updated.events == first.events and updated.sessions[source.key].cursor == initial.cursor
        )
        assert {v.reason: v.count for v in updated.losses}[
            "antigravity.omitted_auxiliary_records"
        ] == 2
        assert (
            updated.sessions[source.key].source_losses
            == adapter_history.decode(changed, SID).losses
        )
        assert (
            writer.checkpoint(
                source,
                (),
                result.cursor,
                validated_from=result.cursor,
                losses=result.losses,
                losses_cumulative=True,
                history_context="captured-native-profile",
            )
            == updated
        )
    shrunk = edited(changed, "DELETE FROM gen_metadata")
    shortened = adapter_history.decode(shrunk, SID, result.cursor)
    before = store.index_path.read_bytes(), store.local_path.read_bytes()
    with store.writer() as writer, pytest.raises(HistoryConflict, match="decreased"):
        writer.checkpoint(
            source,
            shortened.events,
            shortened.cursor,
            validated_from=result.cursor,
            losses=shortened.losses,
            losses_cumulative=True,
            history_context="captured-native-profile",
        )
    assert (store.index_path.read_bytes(), store.local_path.read_bytes()) == before
