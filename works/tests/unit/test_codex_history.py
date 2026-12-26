"""Native-shaped codec cases, validated against pinned loopback transcripts."""

import json
from dataclasses import replace
from pathlib import Path
from uuid import uuid4

import pytest

from git_harness.diagnostics import run_with_diagnostics
from git_harness.harnesses.codex.history import decode, serialize
from git_harness.history import (
    CompactionContent,
    EventKind,
    HistoryConflict,
    Image,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
)
from git_harness.session import Target

pytestmark = pytest.mark.unit
FIXTURES = Path(__file__).parents[1] / "fixtures/codex-0.165.0"
WHEN = "2026-11-27T00:00:00Z"


def load(name):
    raw = (FIXTURES / name).read_bytes()
    meta = json.loads(raw.splitlines()[0])["payload"]
    return raw, meta["session_id"], Path(meta["cwd"])


def pack(records):
    return ("\n".join(json.dumps(record) for record in records) + "\n").encode()


@pytest.mark.parametrize("name", ["legacy.jsonl", "paginated.jsonl"])
def test_native_extra_and_missing_timestamp_warn_without_losing_history(capsys, name, tmp_path):
    raw, sid, cwd = load(name)
    before = decode(raw, sid, cwd)
    records = [json.loads(line) for line in raw.splitlines()]
    for record in records:
        record.pop("timestamp", None)
        record["futureField"] = "PRIVATE_NATIVE_VALUE"
        if record["type"] != "session_meta":
            record["payload"]["futurePayloadField"] = "PRIVATE_NATIVE_VALUE"
        payload = record["payload"]
        for message in (payload, payload.get("item", {})):
            for block in message.get("content", []):
                if isinstance(block, dict):
                    block["futureBlockField"] = "PRIVATE_NATIVE_VALUE"
    changed = pack(records)
    after = decode(changed, sid, cwd)
    assert [e.content for e in after.events] == [e.content for e in before.events]
    assert all(e.timestamp is None for e in after.events)
    assert decode(changed, sid, cwd, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        decode(raw, sid, cwd, after.cursor)
    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: decode(changed, sid, cwd))
    diagnostic = (target.path.parent / "diagnostics.log").read_text()
    warning = capsys.readouterr()
    assert not warning.out and not warning.err
    assert "Codex read_history" in diagnostic
    assert "futureField" in diagnostic and "timestamp" in diagnostic
    assert "futurePayloadField" in diagnostic
    assert "futureBlockField" in diagnostic
    assert "PRIVATE_NATIVE_VALUE" not in diagnostic


def test_missing_native_recipient_id_is_a_read_command_error():
    raw, sid, cwd = load("legacy.jsonl")
    records = [json.loads(line) for line in raw.splitlines()]
    records[0]["payload"].pop("id", None)
    records[0]["payload"].pop("session_id", None)
    with pytest.raises(HistoryConflict, match="requires native field session_meta.id/session_id"):
        decode(pack(records), sid, cwd)


def event(content, kind=EventKind.MESSAGE, role=Role.USER, index=0, timestamp=WHEN):
    return PortableEvent(
        str(index), Provenance("fake", "source", index), kind, content, role, timestamp
    )


@pytest.mark.parametrize("name,count", [("paginated.jsonl", 2), ("legacy.jsonl", 9)])
def test_actual_native_shapes_keep_canonical_content_and_exclude_runtime_context(name, count):
    raw, native_id, cwd = load(name)
    result = decode(raw, native_id, cwd)
    assert len(result.events) == count
    assert "PRIVATE_RUNTIME_CONTEXT_MUST_NOT_MIGRATE" not in str(result.events)
    assert result.cursor.byte_offset == len(raw)
    assert not result.losses
    unchanged = decode(raw, native_id, cwd, result.cursor)
    assert unchanged.cursor == result.cursor
    assert not unchanged.events and not unchanged.losses
    if name == "legacy.jsonl":
        repeats = [
            e
            for e in result.events
            if isinstance(e.content, MessageContent) and e.content.text == "TASK011_IMPORTED_REPEAT"
        ]
        assert len(repeats) == 2 and repeats[0].event_id != repeats[1].event_id
        call = next(e.content for e in result.events if isinstance(e.content, ToolCallContent))
        output = next(e.content for e in result.events if isinstance(e.content, ToolResultContent))
        assert call.call_id == output.call_id and output.text == "TASK011_IMPORTED_TOOL_RESULT"
        assert any(
            isinstance(e.content, MessageContent) and e.content.images for e in result.events
        )


@pytest.mark.parametrize(
    "mutation",
    [
        "partial",
        "duplicate",
        "ordinal",
        "rewind",
        "replacement",
        "root",
        "version",
        "branch",
        "cwd",
        "nested_root",
    ],
)
def test_invalid_native_boundaries_fail_closed(mutation):
    raw, native_id, cwd = load("paginated.jsonl")
    cursor = decode(raw, native_id, cwd).cursor
    records = [json.loads(line) for line in raw.splitlines()]
    if mutation == "partial":
        changed = raw[:-1]
    elif mutation == "duplicate":
        changed = raw.replace(b'"ordinal":0', b'"ordinal":0,"ordinal":0', 1)
    else:
        if mutation == "ordinal":
            records[1]["ordinal"] = 500
        elif mutation == "rewind":
            records.pop()
        elif mutation == "replacement":
            records[1]["payload"]["private-change"] = True
        elif mutation == "root":
            records[0]["payload"]["id"] = str(uuid4())
        elif mutation == "version":
            records[0]["payload"]["cli_version"] = "0.166.0"
        elif mutation == "branch":
            records[0]["payload"]["history_base"] = {"parent": "elsewhere"}
        elif mutation == "cwd":
            records[0]["payload"]["cwd"] = "/elsewhere"
        elif mutation == "nested_root":
            records[-1]["type"] = "session_meta"
        changed = pack(records)
    with pytest.raises(HistoryConflict):
        decode(changed, native_id, cwd, cursor)


def test_equal_messages_and_images_roundtrip_without_text_identity(tmp_path):
    image = Image("image/png", "aW1hZ2U=")
    events = (
        event(MessageContent("same\n世界", (image,))),
        event(MessageContent("same\n世界"), index=1),
    )
    native_id = str(uuid4())
    raw, losses = serialize(events, native_id, tmp_path, WHEN)
    result = decode(raw, native_id, tmp_path)
    assert [e.content for e in result.events] == [e.content for e in events]
    assert result.events[0].event_id != result.events[1].event_id
    assert not losses and not result.losses
    assert serialize(events, native_id, tmp_path, WHEN)[0] == raw


@pytest.mark.parametrize("fixture", ["legacy.jsonl", "paginated.jsonl"])
def test_updated_native_release_keeps_codec_and_append_prefix_rules(fixture):
    raw, native_id, cwd = load(fixture)
    before = decode(raw, native_id, cwd)
    records = [json.loads(line) for line in raw.splitlines()]
    records[0]["payload"]["cli_version"] = "future-release"
    changed = pack(records)
    after = decode(changed, native_id, cwd)
    assert after.events == before.events
    assert after.cursor.format_version == before.cursor.format_version
    assert decode(changed, native_id, cwd, after.cursor).events == ()
    with pytest.raises(HistoryConflict):
        decode(changed, native_id, cwd, before.cursor)


def test_completed_tools_and_explicit_losses_roundtrip(tmp_path):
    call = event(
        ToolCallContent("call", "read", {"path": "世界", "nested": [True, None]}),
        EventKind.TOOL_CALL,
        Role.ASSISTANT,
    )
    output = event(ToolResultContent("call", "result"), EventKind.TOOL_RESULT, Role.TOOL, 1)
    events = (call, output)
    native_id = str(uuid4())
    raw, losses = serialize(events, native_id, tmp_path, WHEN)
    assert not losses
    assert [e.content for e in decode(raw, native_id, tmp_path).events] == [
        e.content for e in events
    ]
    transformed = (
        replace(call, role=None, timestamp=None),
        replace(
            output,
            content=replace(
                output.content, images=(Image("image/png", "aW1hZ2U="),), is_error=True
            ),
        ),
    )
    _, losses = serialize(transformed, str(uuid4()), tmp_path, WHEN)
    assert {v.reason: v.count for v in losses} == {
        "codex.added_timestamp": 1,
        "codex.normalized_tool_role": 1,
        "codex.tool_error_flag": 1,
        "codex.tool_result_image": 1,
    }


def test_unfinished_native_tool_holds_cursor_then_publishes_complete_pair(tmp_path):
    native_id = str(uuid4())
    call = event(ToolCallContent("call", "read", {}), EventKind.TOOL_CALL, Role.ASSISTANT)
    output = event(ToolResultContent("call", "done"), EventKind.TOOL_RESULT, Role.TOOL, 1)
    raw, _ = serialize((call, output), native_id, tmp_path, WHEN)
    records = raw.splitlines(keepends=True)
    before = decode(b"".join(records[:-1]), native_id, tmp_path)
    assert before.cursor.record_count == 1 and not before.events
    after = decode(raw, native_id, tmp_path, before.cursor)
    assert [type(e.content) for e in after.events] == [ToolCallContent, ToolResultContent]


@pytest.mark.parametrize("case", ["orphan", "reused", "unfinished"])
def test_invalid_portable_tool_links_are_not_serialized(tmp_path, case):
    call = event(ToolCallContent("call", "read", {}), EventKind.TOOL_CALL, Role.ASSISTANT)
    output = event(ToolResultContent("call", "done"), EventKind.TOOL_RESULT, Role.TOOL, 1)
    events = {"orphan": (output,), "reused": (call, output, call, output), "unfinished": (call,)}[
        case
    ]
    with pytest.raises(HistoryConflict):
        serialize(events, str(uuid4()), tmp_path, WHEN)


def test_private_reasoning_and_unknown_native_content_have_content_free_losses():
    raw, native_id, cwd = load("legacy.jsonl")
    records = [json.loads(line) for line in raw.splitlines()]
    records.extend(
        [
            {
                "timestamp": WHEN,
                "type": "response_item",
                "payload": {"type": "reasoning", "encrypted_content": "SECRET_REASONING"},
            },
            {
                "timestamp": WHEN,
                "type": "future_private_record",
                "payload": {"secret": "SECRET_CONTEXT"},
            },
        ]
    )
    result = decode(pack(records), native_id, cwd)
    assert {v.reason: v.count for v in result.losses} == {
        "codex.private_reasoning": 1,
        "codex.unsupported_record": 1,
    }
    assert "SECRET" not in str(result.events) + str(result.losses)


def test_plain_legacy_compaction_appends_but_replacement_requires_proof():
    raw, native_id, cwd = load("legacy.jsonl")
    cursor = decode(raw, native_id, cwd).cursor
    compacted = {"timestamp": WHEN, "type": "compacted", "payload": {"message": "summary"}}
    appended = decode(raw + pack([compacted]), native_id, cwd, cursor)
    assert [e.content for e in appended.events] == [CompactionContent("summary")]
    compacted["payload"]["replacement_history"] = []
    with pytest.raises(HistoryConflict):
        decode(raw + pack([compacted]), native_id, cwd, cursor)
    del compacted["payload"]["replacement_history"]
    initial = decode(raw + pack([compacted]), native_id, cwd)
    assert initial.events[-1].content == CompactionContent("summary")


@pytest.mark.parametrize(
    "mutation",
    [
        "nonfinite",
        "envelope",
        "relative_cwd",
        "mode",
        "other_thread",
        "missing_ordinal",
        "bad_id",
    ],
)
def test_invalid_native_types_do_not_escape_as_portable_data(mutation):
    raw, native_id, cwd = load("paginated.jsonl")
    records = [json.loads(line) for line in raw.splitlines()]
    if mutation == "nonfinite":
        records[-1]["payload"]["number"] = float("nan")
    elif mutation == "envelope":
        records[-1]["payload"] = []
    elif mutation == "relative_cwd":
        records[0]["payload"]["cwd"] = "relative"
    elif mutation == "mode":
        records[0]["payload"]["history_mode"] = "future"
    elif mutation == "other_thread":
        records[8]["payload"]["thread_id"] = str(uuid4())
    elif mutation == "missing_ordinal":
        del records[1]["ordinal"]
    elif mutation == "bad_id":
        native_id = "not-a-uuid"
    with pytest.raises(HistoryConflict):
        decode(pack(records), native_id, cwd)


def test_paginated_native_blocks_preserve_text_image_text_order_and_identity():
    raw, native_id, cwd = load("paginated.jsonl")
    records = [json.loads(line) for line in raw.splitlines()]
    records[8]["payload"]["item"]["content"] = [
        {"type": "text", "text": "same"},
        {"type": "image", "image_url": "data:image/png;base64,aW1hZ2U="},
        {"type": "text", "text": "same"},
        {"type": "audio", "audio_url": "SECRET_AUDIO"},
    ]
    result = decode(pack(records), native_id, cwd)
    blocks = result.events[:3]
    assert [e.content.text for e in blocks] == ["same", "", "same"]
    assert blocks[1].content.images == (Image("image/png", "aW1hZ2U="),)
    assert [e.provenance.block_index for e in blocks] == [0, 1, 2]
    assert len({e.event_id for e in blocks}) == 3
    assert {v.reason: v.count for v in result.losses} == {"codex.unsupported_message_block": 1}
    assert "SECRET" not in str(result.events) + str(result.losses)


def test_unknown_native_image_is_counted_without_following_urls(tmp_path):
    native_id = str(uuid4())
    raw, _ = serialize((event(MessageContent("text")),), native_id, tmp_path, WHEN)
    records = [json.loads(line) for line in raw.splitlines()]
    records[1]["payload"]["images"] = [
        "https://credentials.example/private",
        "data:image/svg+xml;base64,aW1hZ2U=",
    ]
    result = decode(pack(records), native_id, tmp_path)
    assert result.events[0].content == MessageContent("text")
    assert result.losses[0].reason == "codex.unsupported_image" and result.losses[0].count == 2


def test_invalid_native_image_bytes_fail_with_history_conflict(tmp_path):
    native_id = str(uuid4())
    raw, _ = serialize((event(MessageContent("text")),), native_id, tmp_path, WHEN)
    records = [json.loads(line) for line in raw.splitlines()]
    records[1]["payload"]["images"] = ["data:image/png;base64,not base64"]
    with pytest.raises(HistoryConflict):
        decode(pack(records), native_id, tmp_path)


def test_unknown_tool_shape_omits_both_linked_records_with_counts(tmp_path):
    native_id = str(uuid4())
    call = event(ToolCallContent("call", "read", {}), EventKind.TOOL_CALL, Role.ASSISTANT)
    output = event(ToolResultContent("call", "done"), EventKind.TOOL_RESULT, Role.TOOL, 1)
    raw, _ = serialize((call, output), native_id, tmp_path, WHEN)
    records = [json.loads(line) for line in raw.splitlines()]
    records[1]["payload"]["arguments"] = "arbitrary private shell state"
    result = decode(pack(records), native_id, tmp_path)
    assert not result.events
    assert {v.reason: v.count for v in result.losses} == {
        "codex.unsupported_tool_call": 1,
        "codex.unsupported_tool_result": 1,
    }


def test_empty_compaction_is_explicit_and_does_not_claim_timestamp_write(tmp_path):
    record = event(CompactionContent(""), EventKind.COMPACTION, None, timestamp=None)
    raw, losses = serialize((record,), str(uuid4()), tmp_path, WHEN)
    assert len(raw.splitlines()) == 1
    assert {v.reason: v.count for v in losses} == {"codex.empty_compaction": 1}


def test_compatible_compaction_summary_roundtrips_with_native_shape(tmp_path):
    record = event(CompactionContent("compatible summary"), EventKind.COMPACTION, None)
    native_id = str(uuid4())
    raw, losses = serialize((record,), native_id, tmp_path, WHEN)
    assert not losses
    assert decode(raw, native_id, tmp_path).events[0].content == record.content
    _, transformed = serialize(
        (replace(record, role=Role.ASSISTANT, timestamp=None),), str(uuid4()), tmp_path, WHEN
    )
    assert {v.reason: v.count for v in transformed} == {
        "codex.added_timestamp": 1,
        "codex.normalized_compaction_role": 1,
    }


def test_paginated_compaction_after_cursor_still_requires_native_proof():
    raw, native_id, cwd = load("paginated.jsonl")
    cursor = decode(raw, native_id, cwd).cursor
    compacted = {
        "ordinal": len(raw.splitlines()),
        "timestamp": WHEN,
        "type": "compacted",
        "payload": {"message": "summary"},
    }
    with pytest.raises(HistoryConflict):
        decode(raw + pack([compacted]), native_id, cwd, cursor)


def test_tool_ids_are_scoped_by_source_and_collisions_remain_linked(tmp_path):
    first = event(
        ToolCallContent("shared-id", "read", {"path": "first"}), EventKind.TOOL_CALL, Role.ASSISTANT
    )
    first_result = event(
        ToolResultContent("shared-id", "first result"), EventKind.TOOL_RESULT, Role.TOOL, 1
    )
    second = replace(first, event_id="second", provenance=Provenance("fake", "another-session", 0))
    second_result = replace(
        first_result, event_id="second-result", provenance=Provenance("fake", "another-session", 1)
    )
    native_id = str(uuid4())
    raw, losses = serialize((first, first_result, second, second_result), native_id, tmp_path, WHEN)
    result = decode(raw, native_id, tmp_path)
    first_call, first_output, second_call, second_output = [
        value.content for value in result.events
    ]
    assert first_call.call_id == first_output.call_id == "shared-id"
    assert second_call.call_id == second_output.call_id != first_call.call_id
    assert {value.reason: value.count for value in losses} == {"codex.renamed_tool_identity": 2}
    assert (
        serialize((first, first_result, second, second_result), native_id, tmp_path, WHEN)[0] == raw
    )


@pytest.mark.parametrize("clock", ["yesterday", "2026-01-01T00:00:00", 0, None])
@pytest.mark.parametrize("mode", ["legacy.jsonl", "paginated.jsonl"])
def test_unknown_native_clock_preserves_events_and_does_not_invent_now(clock, mode):
    raw, sid, cwd = load(mode)
    before = decode(raw, sid, cwd)
    records = [json.loads(line) for line in raw.splitlines()]
    for record in records:
        record["timestamp"] = clock
    after = decode(pack(records), sid, cwd)
    assert after.events == tuple(replace(event, timestamp=None) for event in before.events)
    assert not decode(pack(records), sid, cwd, after.cursor).events
