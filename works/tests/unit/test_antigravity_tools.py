"""Pinned native tool wire fixtures: linking, terminal errors and complete-pair cursors."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from git_harness.harnesses.antigravity import history, wire
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
)

SID = "11111111-1111-4111-8111-111111111111"
TRAJECTORY = "22222222-2222-4222-8222-222222222222"
TIME = "2026-11-30T00:00:00Z"


def event(kind, content, role, index=0):
    return PortableEvent("fixture", Provenance("source", "A", index), kind, content, role)


def call(identity, arguments=None):
    args = {"path": "λ/世界", "options": [True, 3]} if arguments is None else arguments
    return (
        wire.text_field(1, identity)
        + wire.text_field(2, "read")
        + wire.text_field(3, json.dumps(args, ensure_ascii=False))
    )


def fixture(rows):
    """Manual native fields verified in probes/TASK-026/tool-schema-proof.json."""
    user = event(EventKind.MESSAGE, MessageContent("seed"), Role.USER)
    raw = history.serialize_candidate((user,), SID, TRAJECTORY, Path("/generated"), TIME)[0]
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        for index, (step_type, status, payload, linked) in enumerate(rows, 1):
            payload_number = {14: 19, 15: 20, 23: 30, 132: 140, 8: 14, 21: 28, 38: 47, 112: 127}[
                step_type
            ]
            metadata = wire.bytes_field(4, linked) if linked is not None else b""
            envelope = (
                wire.integer_field(1, step_type)
                + wire.integer_field(4, status)
                + wire.bytes_field(5, metadata)
                + wire.bytes_field(payload_number, payload)
            )
            db.execute(
                "INSERT INTO steps VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (index, step_type, status, 0, metadata, None, None, None, None, envelope, 0),
            )
        db.commit()
        return db.serialize()


def planner(*values, text=None):
    payload = b"" if text is None else wire.text_field(1, text)
    return 15, 3, payload + b"".join(wire.bytes_field(7, v) for v in values), None


def generic(linked, text="result", status=3):
    return 132, status, wire.bytes_field(2, wire.text_field(1, text)), linked


def test_multi_call_native_row_out_of_order_results_keep_ids_arguments_error_and_provenance():
    a, b = call("A"), call("B", {"command": "Привет\nλ🙂"})
    snapshot = history.decode(
        fixture([planner(a, b, text="plan"), generic(b, "failed", 7), generic(a)]), SID
    )
    events = snapshot.events
    assert [e.kind for e in events] == [
        EventKind.MESSAGE,
        EventKind.MESSAGE,
        EventKind.TOOL_CALL,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
        EventKind.TOOL_RESULT,
    ]
    assert events[2].content == ToolCallContent(
        "A", "read", {"path": "λ/世界", "options": [True, 3]}
    )
    assert events[3].content.arguments == {"command": "Привет\nλ🙂"}
    assert events[4].content == ToolResultContent("B", "failed", is_error=True)
    assert events[5].content == ToolResultContent("A", "result")
    assert [events[i].provenance.block_index for i in (1, 2, 3)] == [None, 0, 1]
    assert len({e.event_id for e in events}) == 6 and snapshot.cursor.record_count == 4
    assert (
        history.decode(
            fixture([planner(a, b, text="plan"), generic(b, "failed", 7), generic(a)]),
            SID,
            snapshot.cursor,
        ).events
        == ()
    )


def test_pending_pair_holds_whole_planner_row_and_completed_sibling_until_last_result():
    a, b = call("A"), call("B")
    pending = history.decode(
        fixture([planner(a, b, text="plan"), generic(b), generic(a, status=1)]), SID
    )
    assert pending.cursor.record_count == 1 and len(pending.events) == 1
    complete = fixture([planner(a, b, text="plan"), generic(b), generic(a)])
    suffix = history.decode(complete, SID, pending.cursor)
    assert len(suffix.events) == 5 and suffix.cursor.record_count == 4
    assert [e.kind for e in suffix.events].count(EventKind.TOOL_RESULT) == 2


@pytest.mark.parametrize("variant", ["duplicate", "mismatch", "bool_vs_number"])
def test_ambiguous_or_unlinked_completed_tools_conflict_without_fifo_guess(variant):
    a = call("A", {"x": True})
    rows = [planner(a)]
    if variant == "duplicate":
        rows = [planner(a, a)]
    if variant == "mismatch":
        linked = call("A", {"x": "changed"})
    elif variant == "bool_vs_number":
        linked = call("A", {"x": 1})
    elif variant == "missing_link":
        linked = None
    else:
        linked = a
    rows.append(generic(linked))
    with pytest.raises(HistoryConflict):
        history.decode(fixture(rows), SID)


@pytest.mark.parametrize("arguments", ['{"x":1,"x":2}', "[]", '{"x":NaN}', '{"x":1e999}'])
def test_nonportable_or_ambiguous_arguments_are_not_replayed(arguments):
    malformed = wire.text_field(1, "A") + wire.text_field(2, "read") + wire.text_field(3, arguments)
    with pytest.raises(HistoryConflict, match="tool call is invalid"):
        history.decode(fixture([planner(malformed), generic(malformed)]), SID)


def test_standalone_native_result_reconstructs_linked_pair_from_full_metadata_identity():
    result = history.decode(fixture([generic(call("A"))]), SID)
    assert [e.kind for e in result.events[1:]] == [EventKind.TOOL_CALL, EventKind.TOOL_RESULT]
    assert [e.provenance.block_index for e in result.events[1:]] == [0, 1]
    assert any(loss.reason == "antigravity.reconstructed_tool_call" for loss in result.losses)


@pytest.mark.parametrize(
    "step_type, payload",
    [
        (8, wire.text_field(4, "file contents")),
        (21, wire.bytes_field(21, wire.text_field(1, "command output"))),
        (112, wire.text_field(3, "shell output")),
        (38, wire.bytes_field(2, call("A")) + wire.text_field(3, "mcp output")),
    ],
)
def test_current_pin_builtin_and_mcp_results_use_explicit_call_metadata(step_type, payload, capsys):
    source = fixture([planner(call("A")), (step_type, 3, payload, call("A"))])
    value = history.decode(source, SID)
    assert value.events[-1].kind == EventKind.TOOL_RESULT
    assert value.events[-1].content.call_id == "A" and value.events[-1].content.text
    capsys.readouterr()
    changed = fixture(
        [
            planner(call("A")),
            (step_type, 3, payload + wire.text_field(255, "PRIVATE_NATIVE_VALUE"), call("A")),
        ]
    )
    after = history.decode(changed, SID)
    assert after.events == value.events and history.decode(changed, SID, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(changed, SID, value.cursor)
    captured = capsys.readouterr()
    assert not captured.out and "255" in captured.err and "Antigravity read_history" in captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


@pytest.mark.parametrize("position", ["call", "payload", "result", "run_result"])
def test_existing_tool_structural_metadata_warns_without_traversing_arguments(position, capsys):
    linked = call("A", {"futureArgumentField": "PRIVATE_ARGUMENT_VALUE"})
    row = (
        (21, 3, wire.bytes_field(21, wire.text_field(1, "result")), linked)
        if position == "run_result"
        else generic(linked)
    )
    before = history.decode(fixture([planner(linked), row]), SID)
    if position == "call":
        rows = [planner(linked + wire.text_field(255, "PRIVATE_NATIVE_VALUE")), row]
    elif position == "payload":
        rows = [
            planner(linked),
            (row[0], row[1], row[2] + wire.text_field(255, "PRIVATE_NATIVE_VALUE"), row[3]),
        ]
    else:
        kind, number = (21, 21) if position == "run_result" else (132, 2)
        rows = [
            planner(linked),
            (
                kind,
                3,
                wire.bytes_field(
                    number,
                    wire.text_field(1, "result") + wire.text_field(255, "PRIVATE_NATIVE_VALUE"),
                ),
                linked,
            ),
        ]
    capsys.readouterr()
    changed = fixture(rows)
    after = history.decode(changed, SID)
    assert after.events == before.events
    assert history.decode(changed, SID, after.cursor).events == ()
    captured = capsys.readouterr()
    assert not captured.out and "255" in captured.err and "Antigravity read_history" in captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err and "futureArgumentField" not in captured.err
    assert "PRIVATE_ARGUMENT_VALUE" not in captured.err


@pytest.mark.parametrize("column", [False, True])
def test_existing_tool_metadata_envelope_warns_without_changing_call_identity(column, capsys):
    source = fixture([planner(call("A")), generic(call("A"))])
    before = history.decode(source, SID)
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(source)
        if column:
            metadata = db.execute("SELECT metadata FROM steps WHERE idx=2").fetchone()[0]
            db.execute(
                "UPDATE steps SET metadata=? WHERE idx=2",
                (metadata + wire.text_field(255, "PRIVATE_NATIVE_VALUE"),),
            )
        else:
            raw = db.execute("SELECT step_payload FROM steps WHERE idx=2").fetchone()[0]
            parts = []
            for number, kind, value in wire.fields(raw):
                if (number, kind) == (5, 2):
                    value += wire.text_field(255, "PRIVATE_NATIVE_VALUE")
                parts.append(
                    wire.integer_field(number, value)
                    if kind == 0
                    else wire.bytes_field(number, value)
                )
            db.execute("UPDATE steps SET step_payload=? WHERE idx=2", (b"".join(parts),))
        db.commit()
        changed = db.serialize()
    capsys.readouterr()
    after = history.decode(changed, SID)
    assert after.events == before.events and history.decode(changed, SID, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(changed, SID, before.cursor)
    captured = capsys.readouterr()
    assert (
        not captured.out
        and "255" in captured.err
        and "Antigravity read_history tool metadata" in captured.err
    )
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


def test_truncated_command_output_is_explicit_loss_and_empty_default_is_not_truncation():
    for output, expected in [(wire.text_field(2, "partial"), True), (b"", False)]:
        payload = wire.bytes_field(21, output)
        value = history.decode(fixture([planner(call("A")), (21, 3, payload, call("A"))]), SID)
        assert (
            any(x.reason == "antigravity.truncated_tool_result" for x in value.losses) is expected
        )


def test_writer_native_result_replay_link_and_error_status_preserve_complete_portable_pair():
    values = (
        event(EventKind.MESSAGE, MessageContent("seed"), Role.USER),
        event(EventKind.TOOL_CALL, ToolCallContent("A", "read", {"path": "λ"}), Role.ASSISTANT, 1),
        event(EventKind.TOOL_RESULT, ToolResultContent("A", "failed", is_error=True), Role.TOOL, 2),
    )
    raw, losses = history.serialize_candidate(values, SID, TRAJECTORY, Path("/generated"), TIME)
    decoded = history.decode(raw, SID)
    assert [e.content for e in decoded.events] == [e.content for e in values]
    assert not losses
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        row = db.execute("SELECT status,metadata,step_payload FROM steps WHERE idx=2").fetchone()
    assert row[0] == 7
    linked = wire.one(wire.fields(row[1]), 4, 2)
    assert wire.one(wire.fields(linked), 1, 2) == b"A"
    assert wire.one(wire.fields(row[2]), 140, 2)
    error = wire.one(wire.fields(row[2]), 31, 2)
    assert wire.one(wire.fields(error), 1, 2) == b"failed"
    # Actual pinned ERROR consumer selects ShortError, not Generic.result or fields1/9.
    assert wire.one(wire.fields(error), 2, 2) == b"failed"
    assert wire.one(wire.fields(error), 9, 2) == b"failed"
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        assert db.execute("SELECT error_details FROM steps WHERE idx=2").fetchone() == (error,)
        assert db.execute(
            "SELECT count(*) FROM steps WHERE error_details IS NOT NULL"
        ).fetchone() == (1,)


@pytest.mark.parametrize("variant", ["pending", "orphan", "duplicate"])
def test_writer_refuses_incomplete_or_reused_call_identity(variant):
    user = event(EventKind.MESSAGE, MessageContent("seed"), Role.USER)
    planned = event(EventKind.TOOL_CALL, ToolCallContent("A", "read", {}), Role.ASSISTANT, 1)
    result = event(EventKind.TOOL_RESULT, ToolResultContent("A", "ok"), Role.TOOL, 2)
    values = {
        "pending": (user, planned),
        "orphan": (user, result),
        "duplicate": (user, planned, result, planned, result),
    }[variant]
    with pytest.raises(HistoryConflict):
        history.serialize_candidate(values, SID, TRAJECTORY, Path("/generated"), TIME)


def test_unlinked_context_step_is_explicit_loss_and_never_adopts_a_pending_call():
    unlinked = fixture([generic(None)])
    result = history.decode(unlinked, SID)
    assert len(result.events) == 1 and result.cursor.record_count == 2
    assert any(x.reason == "antigravity.unlinked_tool_step" for x in result.losses)
    pending = history.decode(fixture([planner(call("A")), generic(None)]), SID)
    assert len(pending.events) == 1 and pending.cursor.record_count == 1


def test_writer_namespaces_colliding_call_ids_from_different_sources_with_explicit_loss():
    from dataclasses import replace

    user = event(EventKind.MESSAGE, MessageContent("seed"), Role.USER)
    first = event(EventKind.TOOL_CALL, ToolCallContent("A", "read", {}), Role.ASSISTANT, 1)
    result = event(EventKind.TOOL_RESULT, ToolResultContent("A", "first"), Role.TOOL, 2)
    second = replace(first, provenance=Provenance("another", "B", 0))
    second_result = replace(
        result, content=ToolResultContent("A", "second"), provenance=Provenance("another", "B", 1)
    )
    source = (user, first, result, second, second_result)
    raw, losses = history.serialize_candidate(source, SID, TRAJECTORY, Path("/generated"), TIME)
    values = history.decode(raw, SID).events
    ids = [e.content.call_id for e in values if e.kind == EventKind.TOOL_CALL]
    assert ids[0] == "A" and ids[1] != "A" and len(set(ids)) == 2
    assert [e.content.call_id for e in values if e.kind == EventKind.TOOL_RESULT] == ids
    assert any(x.reason == "antigravity.renamed_tool_call_id" and x.count == 1 for x in losses)
    assert first.content.call_id == second.content.call_id == "A"


def test_native_invalid_argument_marker_is_not_fabricated_as_an_empty_object():
    invalid = wire.text_field(1, "A") + wire.text_field(2, "read") + wire.text_field(4, "bad JSON")
    with pytest.raises(HistoryConflict, match="tool call is invalid"):
        history.decode(fixture([planner(invalid), generic(invalid)]), SID)


def test_native_tool_prefix_rewrite_conflicts_even_when_rewritten_pairs_are_consistent():
    first = fixture([planner(call("A", {"x": 1})), generic(call("A", {"x": 1}))])
    cursor = history.decode(first, SID).cursor
    changed = fixture([planner(call("A", {"x": 2})), generic(call("A", {"x": 2}))])
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(changed, SID, cursor)


@pytest.mark.parametrize("mismatch", [False, True])
def test_metadata_link_agrees_semantically_without_requiring_unknown_fields_identical(mismatch):
    a = call("A")
    raw = fixture([planner(a), generic(a)])
    metadata = wire.bytes_field(4, call("B") if mismatch else a) + wire.integer_field(99, 1)
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        db.execute("UPDATE steps SET metadata=? WHERE idx=2", (metadata,))
        db.commit()
        changed = db.serialize()
    if mismatch:
        with pytest.raises(HistoryConflict, match="metadata columns disagree"):
            history.decode(changed, SID)
    else:
        assert history.decode(changed, SID).events[-1].content.call_id == "A"


@pytest.mark.parametrize("missing", ["column", "envelope"])
def test_tool_identity_from_present_metadata_copy_does_not_require_optional_duplication(missing):
    raw = fixture([planner(call("A")), generic(call("A"))])
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        if missing == "column":
            db.execute("UPDATE steps SET metadata=NULL WHERE idx=2")
        else:
            payload = (
                wire.integer_field(1, 132)
                + wire.integer_field(4, 3)
                + wire.bytes_field(140, generic(call("A"))[2])
            )
            db.execute("UPDATE steps SET step_payload=? WHERE idx=2", (payload,))
        db.commit()
        changed = db.serialize()
    assert history.decode(changed, SID).events[-1].content.call_id == "A"


def test_interleaved_calls_hold_crossing_resolved_span_and_commit_complete_suffix(tmp_path):
    from git_harness.history import HistoryStore, SourceIdentity
    from git_harness.session import Target

    a, b = call("A"), call("B")
    prefix_rows = [planner(a), planner(b), generic(a)]
    pending = history.decode(fixture(prefix_rows), SID)
    assert pending.cursor.record_count == 1
    assert [e.kind for e in pending.events] == [EventKind.MESSAGE]
    store = HistoryStore(Target(tmp_path / "agent.json", tmp_path))
    source = SourceIdentity("antigravity", SID)
    with store.writer(create=True) as writer:
        writer.checkpoint(source, pending.events, pending.cursor)
    complete = fixture([*prefix_rows, generic(b)])
    suffix = history.decode(complete, SID, pending.cursor)
    assert [e.kind for e in suffix.events] == [
        EventKind.TOOL_CALL,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
        EventKind.TOOL_RESULT,
    ]
    with store.writer() as writer:
        value = writer.checkpoint(
            source, suffix.events, suffix.cursor, validated_from=pending.cursor
        )
    assert len(value.events) == 5 and suffix.cursor.record_count == 5
    assert history.decode(complete, SID, suffix.cursor).events == ()


def test_safe_prefix_propagates_through_multiple_crossing_pairs():
    a, b, c = call("A"), call("B"), call("C")
    value = history.decode(
        fixture([planner(a), planner(b), planner(c), generic(a), generic(b)]), SID
    )
    assert value.cursor.record_count == 1 and len(value.events) == 1


def test_safe_prefix_keeps_earlier_closed_pair_while_holding_later_crossing_pair():
    a, b, c = call("A"), call("B"), call("C")
    value = history.decode(
        fixture([planner(a), generic(a), planner(b), planner(c), generic(b)]), SID
    )
    assert value.cursor.record_count == 3
    assert [e.kind for e in value.events] == [
        EventKind.MESSAGE,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
    ]
