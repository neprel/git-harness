"""Identity union and Native clock/dependency ordering, without source checkpoints."""

from dataclasses import replace

import pytest

from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
    canonical_event_id,
    chronological_union,
    encode_event,
)

pytestmark = pytest.mark.unit


def message(index, hour=None, *, source="A", text="same literal"):
    origin = Provenance("synthetic", source, index, f"record-{index}")
    return PortableEvent(
        canonical_event_id(origin),
        origin,
        EventKind.MESSAGE,
        MessageContent(text),
        Role.USER,
        f"2026-12-26T{hour:02}:00:00Z" if hour is not None else None,
    )


def test_late_arrival_and_two_continuations_union_by_identity_not_text_or_tail():
    first, left, right = message(0, 1), message(1, 3), message(2, 2)
    assert chronological_union((first, left), (first, right)) == (first, right, left)
    assert chronological_union((first, right, left), (left, first, right)) == (first, right, left)
    assert len({e.event_id for e in (first, left, right)}) == 3


def test_equal_clocks_use_native_order_then_stable_source_identity():
    a0, a1, b0 = message(0, 2), message(1, 2), message(0, 2, source="B")
    assert chronological_union((b0, a1, a0)) == (a0, a1, b0)
    assert chronological_union((a1,), (b0, a0)) == (a0, a1, b0)


def test_missing_and_invalid_clocks_retain_native_neighbors_without_fabricated_time():
    first, missing, last = message(0, 3), message(1), message(2, 1)
    invalid = replace(missing, timestamp="not-a-time")
    merged = chronological_union((last, invalid, first))
    assert merged == (first, missing, last)
    assert merged[1].timestamp is None and b"timestamp" not in encode_event(merged[1])


def test_tool_result_cannot_sort_before_its_call_on_a_reversed_clock():
    call = replace(
        message(0, 5),
        kind=EventKind.TOOL_CALL,
        role=None,
        content=ToolCallContent("call-A", "tool", {"literal": "kept"}),
    )
    result = replace(
        message(1, 1),
        kind=EventKind.TOOL_RESULT,
        role=Role.TOOL,
        content=ToolResultContent("call-A", "result"),
    )
    other = message(0, 3, source="B")
    assert chronological_union((result, other, call)) == (other, call, result)
    with pytest.raises(HistoryConflict, match="no preceding call"):
        chronological_union((result,))
    with pytest.raises(HistoryConflict, match="incomplete tool"):
        chronological_union((call,))


def test_conflicting_identity_is_an_error_and_inputs_are_not_mutated():
    original = message(0, 1, text="original")
    changed = replace(original, content=MessageContent("conflicting"))
    with pytest.raises(HistoryConflict, match="conflicting content"):
        chronological_union((original,), (changed,))
    assert original.content.text == "original" and changed.content.text == "conflicting"
