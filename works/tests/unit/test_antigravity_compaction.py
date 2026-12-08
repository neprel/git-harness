"""Pinned checkpoint summary wires, exact prefix and normalized new-candidate boundaries."""

import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.antigravity import history, wire
from git_harness.history import CompactionContent, EventKind, HistoryConflict, MessageContent, Role
from tests.unit.test_antigravity_tools import (
    SID,
    TIME,
    TRAJECTORY,
    call,
    event,
    fixture,
    generic,
    planner,
)


def checkpoint(summary="summary λ 世界"):
    return 23, 3, wire.text_field(5, summary), None


def test_native_summary_projects_in_order_without_flattening_other_checkpoint_context(capsys):
    payload = checkpoint()[2] + wire.text_field(4, "OTHER INTENT")
    payload += wire.text_field(8, "PRIVATE MEMORY") + wire.bytes_field(14, b"PRIVATE SNAPSHOT")
    payload += wire.text_field(255, "PRIVATE_NATIVE_VALUE")
    result = history.decode(fixture([(23, 3, payload, None)]), SID)
    assert result.events[-1].kind is EventKind.COMPACTION
    assert result.events[-1].content == CompactionContent("summary λ 世界")
    assert result.events[-1].role is None
    assert result.events[-1].provenance.record_index == 1
    assert result.cursor.record_count == 2
    assert {v.reason: v.count for v in result.losses}["antigravity.omitted_compaction_fields"] == 4
    assert "PRIVATE" not in repr(result) and "OTHER INTENT" not in repr(result)
    assert history.decode(fixture([(23, 3, payload, None)]), SID, result.cursor).events == ()
    captured = capsys.readouterr()
    assert not captured.out and "255" in captured.err and "Antigravity read_history" in captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


def test_summary_is_not_checkpointed_past_an_unresolved_linked_tool():
    linked = call("A")
    raw = fixture([planner(linked), checkpoint()])
    pending = history.decode(raw, SID)
    assert pending.cursor.record_count == 1
    assert len(pending.events) == 1
    complete = history.decode(
        fixture([planner(linked), checkpoint(), generic(linked)]), SID, pending.cursor
    )
    assert [e.kind for e in complete.events] == [
        EventKind.TOOL_CALL,
        EventKind.COMPACTION,
        EventKind.TOOL_RESULT,
    ]


def test_summary_append_is_stable_and_rewrite_or_v5_cursor_conflicts():
    first = history.decode(fixture([checkpoint("first")]), SID)
    full = fixture([checkpoint("first"), checkpoint("second")])
    delta = history.decode(full, SID, first.cursor)
    assert [e.content for e in delta.events] == [CompactionContent("second")]
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(fixture([checkpoint("replaced"), checkpoint("second")]), SID, first.cursor)
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(
            full,
            SID,
            replace(first.cursor, format_version="antigravity-1.5.20-sqlite-step-prefix-v5"),
        )


@pytest.mark.parametrize(
    "payload",
    [
        wire.integer_field(5, 7),
        wire.bytes_field(5, b"\xff"),
        wire.text_field(5, "one") + wire.text_field(5, "two"),
    ],
)
def test_malformed_summary_refuses_instead_of_checkpointing(payload):
    with pytest.raises(HistoryConflict):
        history.decode(fixture([(23, 3, payload, None)]), SID)


def test_checkpoint_without_session_summary_is_a_counted_omission():
    result = history.decode(fixture([(23, 3, wire.text_field(4, "intent only"), None)]), SID)
    assert len(result.events) == 1
    assert any(
        v.reason == "antigravity.compaction_without_session_summary" and v.count == 1
        for v in result.losses
    )
    assert "intent only" not in repr(result)


def test_writer_preserves_summary_order_and_raw_prior_rows_with_local_ordinals():
    source = (
        event(EventKind.MESSAGE, MessageContent("user"), Role.USER),
        event(EventKind.COMPACTION, CompactionContent("first"), None, 1),
        event(EventKind.COMPACTION, CompactionContent("second"), Role.ASSISTANT, 2),
    )
    raw, losses = history.serialize_candidate(source, SID, TRAJECTORY, Path("/generated"), TIME)
    assert [e.content for e in history.decode(raw, SID).events] == [e.content for e in source]
    assert {v.reason: v.count for v in losses} == {
        "antigravity.compaction_boundary_normalized": 2,
        "antigravity.compaction_role_normalized": 1,
    }
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        rows = db.execute("SELECT step_type,status,step_payload FROM steps ORDER BY idx").fetchall()
    assert [r[:2] for r in rows] == [(14, 3), (23, 3), (23, 3)]
    for ordinal, row in enumerate(rows[1:]):
        outer = wire.fields(row[2])
        payload = wire.fields(wire.one(outer, 30, 2))
        assert wire.one(payload, 1, 0) == ordinal
        assert wire.one(payload, 5, 2).decode() == ["first", "second"][ordinal]
        assert not any(n in (3, 11, 12) for n, _, _ in payload)


def test_failed_native_checkpoint_is_not_a_completed_compaction_summary():
    result = history.decode(fixture([(23, 7, wire.text_field(5, "failed summary"), None)]), SID)
    assert len(result.events) == 1
    assert any(
        v.reason == "antigravity.unsuccessful_compaction" and v.count == 1 for v in result.losses
    )
    assert "failed summary" not in repr(result)
