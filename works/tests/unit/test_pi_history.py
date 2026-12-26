"""Explicit native leaves, immutable physical prefixes and completed portable Pi trees."""

import copy
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.diagnostics import run_with_diagnostics
from git_harness.harnesses.pi.history import FORMAT, VERSION, decode, serialize
from git_harness.history import EventKind, HistoryConflict, MessageContent, encode_event
from git_harness.session import Target

FIXTURES = Path(__file__).parents[1] / "fixtures/v1"
SID = "11111111-1111-4111-8111-111111111111"
TARGET = "33333333-3333-4333-8333-333333333333"


@pytest.fixture
def records():
    return [json.loads(x) for x in (FIXTURES / "pi-0.80.6.jsonl").read_bytes().splitlines()]


def raw(records):
    return b"".join(json.dumps(x, separators=(",", ":")).encode() + b"\n" for x in records)


def read(records, leaf="00000005", cursor=None):
    return decode(
        raw(records),
        SID,
        Path(records[0]["cwd"]),
        native_version=VERSION,
        leaf_id=leaf,
        cursor=cursor,
    )


def test_native_optional_fields_warn_and_preserve_lineage(records, capsys, tmp_path):
    before = read(records)
    records[0]["futureField"] = "PRIVATE_NATIVE_VALUE"
    for record in records:
        record.pop("timestamp", None)
        if record["type"] != "session":
            record["futureEntryField"] = "PRIVATE_NATIVE_VALUE"
        if "message" in record:
            record["message"].pop("timestamp", None)
            record["message"]["futureField"] = "PRIVATE_NATIVE_VALUE"
            for block in record["message"].get("content", []):
                if isinstance(block, dict) and block.get("type") == "text":
                    block["futureBlockField"] = "PRIVATE_NATIVE_VALUE"
    after = read(records)
    assert [e.content for e in after.events] == [e.content for e in before.events]
    assert all(e.timestamp is None for e in after.events)
    assert read(records, cursor=after.cursor).events == ()
    records[0]["futureField"] = "CHANGED"
    with pytest.raises(HistoryConflict, match="prefix"):
        read(records, cursor=after.cursor)
    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: read(records))
    diagnostic = (target.path.parent / "diagnostics.log").read_text()
    warning = capsys.readouterr()
    assert not warning.out and not warning.err
    assert "Pi read_history" in diagnostic
    assert "futureField" in diagnostic and "timestamp" in diagnostic
    assert "futureEntryField" in diagnostic
    assert "futureBlockField" in diagnostic
    assert "PRIVATE_NATIVE_VALUE" not in diagnostic


def test_missing_native_content_is_a_read_command_error(records):
    del records[1]["message"]["content"]
    with pytest.raises(HistoryConflict):
        read(records)


def test_fixture_preserves_text_images_completed_links_and_source_order(records):
    value = read(records)
    assert [e.kind for e in value.events] == [
        EventKind.MESSAGE,
        EventKind.MESSAGE,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
        EventKind.MESSAGE,
    ]
    assert value.events[2].content.call_id == value.events[3].content.call_id
    assert value.events[0].content.images and value.events[3].content.images
    assert value.cursor.record_count == 6 and value.cursor.branch_head == "00000005"
    assert value.cursor.byte_offset == len(raw(records)) and value.cursor.format_version == FORMAT


def test_roundtrip_fresh_tree_does_not_merge_repeated_text_or_native_identity(records):
    source = read(records)
    projected = serialize(
        source.events, TARGET, Path(records[0]["cwd"]), timestamp="2026-11-28T00:00:00Z"
    )
    result = decode(
        projected.data,
        TARGET,
        Path(records[0]["cwd"]),
        native_version=VERSION,
        leaf_id=projected.leaf_id,
    )
    assert [e.kind for e in result.events] == [e.kind for e in source.events]
    assert result.events[2].content.arguments == source.events[2].content.arguments
    assert result.events[3].content.text == source.events[3].content.text
    assert result.events[3].content.images == source.events[3].content.images
    assert result.events[0].event_id != source.events[0].event_id
    assert sum(x.count for x in projected.losses if x.reason == "pi.renamed_tool_identity") == 2


def test_explicit_live_leaf_can_advance_without_any_file_append(records):
    first = read(records, "00000001")
    assert len(first.events) == 1
    result = read(records, "00000004", first.cursor)
    assert len(result.events) == 4 and result.cursor.byte_offset == first.cursor.byte_offset
    assert (
        result.cursor.prefix_sha256 == first.cursor.prefix_sha256
        and result.cursor.branch_head == "00000004"
    )
    assert not read(records, "00000004", result.cursor).events


def test_reset_leaf_is_explicit_empty_selection_not_file_tail(records):
    result = read(records, None)
    assert not result.events and result.cursor.branch_head is None
    assert len(read(records, "00000005", result.cursor).events) == 5
    with pytest.raises(HistoryConflict, match="branch"):
        read(records, None, read(records).cursor)


def test_inactive_branches_are_not_selected_by_physical_position(records):
    rows = [
        json.loads(x)
        for x in (FIXTURES / "pi-0.80.6-branch-compaction.jsonl").read_bytes().splitlines()
    ]
    result = read(rows, "00000008")
    contents = b"".join(encode_event(e) for e in result.events)
    assert b"SYNTHETIC_INACTIVE_BRANCH" not in contents and b"SYNTHETIC_ACTIVE_BRANCH" in contents
    assert any(e.kind == EventKind.COMPACTION for e in result.events)
    assert any(x.reason == "pi.inactive_branch_entry" and x.count == 1 for x in result.losses)
    with pytest.raises(HistoryConflict, match="branch"):
        read(rows, "00000007", result.cursor)


def test_append_repeated_content_has_new_identity_and_no_repeated_losses(records):
    before = read(records)
    value = copy.deepcopy(records[1])
    value.update(id="00000006", parentId="00000005")
    records.append(value)
    delta = read(records, "00000006", before.cursor)
    assert len(delta.events) == 1 and delta.events[0].content == before.events[0].content
    assert delta.events[0].event_id != before.events[0].event_id
    repeated = read(records, "00000006", delta.cursor)
    assert not repeated.events and not repeated.losses and repeated.cursor == delta.cursor


def test_raw_prefix_edits_including_formatting_conflict(records):
    before = read(records)
    formatted = b"".join(json.dumps(x).encode() + b"\n" for x in records)
    with pytest.raises(HistoryConflict, match="prefix"):
        decode(
            formatted,
            records[0]["id"],
            Path(records[0]["cwd"]),
            native_version=VERSION,
            leaf_id="00000005",
            cursor=before.cursor,
        )
    records[1]["message"]["content"][0]["text"] = "edited"
    with pytest.raises(HistoryConflict, match="prefix"):
        read(records, cursor=before.cursor)


@pytest.mark.parametrize(
    "field,value",
    [
        ("harness", "codex"),
        ("session_id", TARGET),
        ("format_version", "future"),
        ("record_count", True),
        ("record_count", 0),
        ("record_count", 99),
        ("byte_offset", True),
        ("byte_offset", -1),
        ("byte_offset", 1),
        ("prefix_sha256", "0" * 64),
        ("last_record_id", "missing"),
        ("branch_head", "ffffffff"),
        ("branch_head", []),
    ],
)
def test_structurally_tampered_cursor_is_refused(records, field, value):
    cursor = replace(read(records).cursor, **{field: value})
    with pytest.raises(HistoryConflict):
        read(records, cursor=cursor)


def test_cursor_cannot_claim_a_leaf_outside_its_hashed_prefix(records):
    before = read(records)
    row = copy.deepcopy(records[1])
    row.update(id="00000006", parentId="00000005")
    records.append(row)
    with pytest.raises(HistoryConflict):
        read(records, "00000006", replace(before.cursor, branch_head="00000006"))


def test_incomplete_tool_holds_whole_assistant_then_completes(records):
    before = read(records[:3], "00000002")
    assert (
        len(before.events) == 1
        and before.cursor.record_count == 2
        and before.cursor.branch_head == "00000001"
    )
    delta = read(records, cursor=before.cursor)
    assert [e.kind for e in delta.events] == [
        EventKind.MESSAGE,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
        EventKind.MESSAGE,
    ]


def test_already_hashed_pending_branch_does_not_roll_back_raw_cursor(records):
    before = read(records, "00000001")
    pending = read(records, "00000002", before.cursor)
    assert not pending.events and pending.cursor == before.cursor
    complete = read(records, "00000003", pending.cursor)
    assert len(complete.events) == 3 and complete.cursor.byte_offset == before.cursor.byte_offset


def test_unfinished_assistant_and_partial_final_line_are_held(records):
    short = copy.deepcopy(records[:3])
    short[2]["message"]["content"] = [{"type": "text", "text": "pending"}]
    short[2]["message"].pop("stopReason")
    before = read(short, "00000002")
    assert len(before.events) == 1
    short[2]["message"]["stopReason"] = "stop"
    delta = read(short, "00000002", before.cursor)
    assert [e.content.text for e in delta.events] == ["pending"]
    data = raw(records) + b'{"unfinished":'
    result = decode(
        data, records[0]["id"], Path(records[0]["cwd"]), native_version=VERSION, leaf_id="00000005"
    )
    assert result.cursor == read(records).cursor


def test_reasoning_and_signatures_are_omitted_and_repeated_blocks_remain_distinct(records):
    content = records[2]["message"]["content"]
    content.insert(0, {"type": "text", "text": "same", "textSignature": "PRIVATE_SIG"})
    content.insert(
        1, {"type": "thinking", "thinking": "PRIVATE_REASONING", "thinkingSignature": "PRIVATE_SIG"}
    )
    content.insert(2, {"type": "text", "text": "same"})
    result = read(records)
    same = [e for e in result.events if getattr(e.content, "text", None) == "same"]
    assert len(same) == 2 and same[0].event_id != same[1].event_id
    assert b"PRIVATE_" not in b"".join(encode_event(e) for e in result.events)
    counts = {x.reason: x.count for x in result.losses}
    assert counts["pi.private_reasoning"] == 1 and counts["pi.native_block_metadata"] >= 1


@pytest.mark.parametrize(
    "change",
    [
        "version",
        "sid",
        "cwd",
        "parent-session",
        "parent",
        "duplicate",
        "future-entry",
        "message-role",
        "assistant-block",
        "bad-image",
        "bad-reasoning",
        "tool-args",
        "tool-name",
        "result-name",
        "result-error",
        "result-content",
        "orphan-result",
    ],
)
def test_invalid_native_records_fail_closed(records, change):
    leaf = "00000005"
    if change == "version":
        records[0]["version"] = True
    elif change == "sid":
        records[0]["id"] = TARGET
    elif change == "cwd":
        records[0]["cwd"] = "relative"
    elif change == "parent-session":
        records[0]["parentSession"] = "/foreign"
    elif change == "parent":
        records[1]["parentId"] = "ffffffff"
    elif change == "duplicate":
        records[2]["id"] = records[1]["id"]
    elif change == "future-entry":
        records[1]["type"] = "future"
    elif change == "message-role":
        records[1]["message"]["role"] = []
    elif change == "assistant-block":
        records[2]["message"]["content"][0]["type"] = {}
    elif change == "bad-image":
        records[1]["message"]["content"][1]["data"] = "invalid-base64"
    elif change == "bad-reasoning":
        records[2]["message"]["content"].insert(0, {"type": "thinking", "thinking": 4})
    elif change == "tool-args":
        records[2]["message"]["content"][1]["arguments"] = "bad"
    elif change == "tool-name":
        records[2]["message"]["content"][1]["name"] = "\0"
    elif change == "result-name":
        records[3]["message"]["toolName"] = "different"
    elif change == "result-error":
        records[3]["message"]["isError"] = 1
    elif change == "result-content":
        records[3]["message"]["content"] = "not-block-array"
    elif change == "orphan-result":
        records[3]["message"]["toolCallId"] = "unknown"
    with pytest.raises(HistoryConflict):
        read(records, leaf)


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"{}\n",
        b"\xff\n",
        b'{"type":"session","type":"session"}\n',
        b'{"x":NaN}\n',
        b'{"x":1e999}\n',
        b'{"x":"\\ud800"}\n',
    ],
)
def test_strict_json_and_complete_header_required(records, data):
    with pytest.raises(HistoryConflict):
        decode(
            data, records[0]["id"], Path(records[0]["cwd"]), native_version=VERSION, leaf_id=None
        )


@pytest.mark.parametrize("leaf", [None, "00000000", "not-id", [], True])
def test_leaf_is_required_and_unknown_or_malformed_selection_refuses(records, leaf):
    kwargs = {"native_version": VERSION, "leaf_id": leaf}
    if leaf is None:
        kwargs.pop("leaf_id")
    with pytest.raises((TypeError, HistoryConflict)):
        decode(raw(records), records[0]["id"], Path(records[0]["cwd"]), **kwargs)


@pytest.mark.parametrize("release", ["1.6.1", "99.0.0", None])
def test_release_does_not_replace_schema_or_absolute_cwd_checks(records, release):
    assert decode(
        raw(records),
        records[0]["id"],
        Path(records[0]["cwd"]),
        native_version=release,
        leaf_id="00000005",
    ).events
    with pytest.raises(HistoryConflict):
        decode(
            raw(records),
            records[0]["id"],
            Path("relative"),
            native_version=VERSION,
            leaf_id="00000005",
        )


def test_scoped_colliding_tool_ids_and_error_images_roundtrip(records):
    events = read(records).events
    pair = events[2:4]
    copied = tuple(
        replace(
            e,
            event_id=e.event_id + "second",
            provenance=replace(e.provenance, session_id="second-source"),
        )
        for e in pair
    )
    copied = (copied[0], replace(copied[1], content=replace(copied[1].content, is_error=True)))
    projected = serialize((pair[0], copied[0], pair[1], copied[1]), TARGET, Path(records[0]["cwd"]))
    result = decode(
        projected.data,
        TARGET,
        Path(records[0]["cwd"]),
        native_version=VERSION,
        leaf_id=projected.leaf_id,
    )
    assert (
        len(result.events) == 4
        and result.events[2].content.call_id != result.events[3].content.call_id
    )
    assert (
        result.events[3].content.is_error
        and result.events[3].content.images == copied[1].content.images
    )
    assert sum(x.count for x in projected.losses if x.reason == "pi.renamed_tool_identity") == 4


@pytest.mark.parametrize(
    "change",
    [
        "missing-result",
        "duplicate-event",
        "duplicate-call",
        "reversed",
        "bad-header-time",
        "relative-cwd",
    ],
)
def test_projection_preflight_refuses_invalid_input(records, change):
    events = read(records).events
    cwd = Path(records[0]["cwd"])
    kwargs = {}
    if change == "missing-result":
        events = events[:3]
    elif change == "duplicate-event":
        events = (events[0], events[0])
    elif change == "duplicate-call":
        events = (events[2], replace(events[2], event_id="other-id"), events[3])
    elif change == "reversed":
        events = (events[3], events[2])
    elif change == "bad-header-time":
        kwargs["timestamp"] = ""
    elif change == "relative-cwd":
        cwd = Path("relative")
    with pytest.raises(HistoryConflict):
        serialize(events, TARGET, cwd, **kwargs)


def test_projection_repeated_text_is_not_merged_and_precision_loss_is_counted(records):
    source = read(records).events
    one = replace(
        source[0], content=MessageContent("same"), timestamp="2026-01-01T00:00:00.000001Z"
    )
    two = replace(one, event_id="second", provenance=replace(one.provenance, record_index=100))
    projected = serialize([one, two], TARGET, Path(records[0]["cwd"]))
    result = decode(
        projected.data,
        TARGET,
        Path(records[0]["cwd"]),
        native_version=VERSION,
        leaf_id=projected.leaf_id,
    )
    assert [e.content.text for e in result.events] == ["same", "same"]
    assert len({e.event_id for e in result.events}) == 2
    assert (
        sum(x.count for x in projected.losses if x.reason == "pi.timestamp_millisecond_precision")
        == 2
    )


@pytest.mark.parametrize(
    "timestamp",
    [
        "2026-01-01T00:00:00Z",
        "2026-01-01T03:00:00+03:00",
        "2026-01-01T00:00:00.000000Z",
    ],
)
def test_projection_reports_normalized_iso_spelling_without_precision_loss(records, timestamp):
    event = replace(read(records).events[0], timestamp=timestamp)
    projected = serialize([event], TARGET, Path(records[0]["cwd"]))
    result = decode(
        projected.data,
        TARGET,
        Path(records[0]["cwd"]),
        native_version=VERSION,
        leaf_id=projected.leaf_id,
    )
    assert result.events[0].timestamp == "2026-01-01T00:00:00.000Z"
    assert result.events[0].content == event.content
    assert {loss.reason: loss.count for loss in projected.losses}.get(
        "pi.timestamp_format_normalized"
    ) == 1
    assert not any(loss.reason == "pi.timestamp_millisecond_precision" for loss in projected.losses)


def test_actual_pinned_native_print_fixture_and_cold_selected_leaf():
    folder = Path(__file__).parents[1] / "fixtures/pi-0.80.6"
    data = (folder / "actual-print.jsonl").read_bytes()
    rows = [json.loads(x) for x in data.splitlines()]
    manifest = json.loads((folder / "manifest.json").read_bytes())
    result = decode(
        data,
        rows[0]["id"],
        Path("/fixture/work"),
        native_version=VERSION,
        leaf_id=manifest["leaf_id"],
    )
    assert [e.content.text for e in result.events] == [
        "TASK014_FIRST_SYNTHETIC_PROMPT",
        "TASK014_FIXED_REPLY",
    ]
    again = decode(
        data,
        rows[0]["id"],
        Path("/fixture/work"),
        native_version=VERSION,
        leaf_id=manifest["leaf_id"],
        cursor=result.cursor,
    )
    assert not again.events and again.cursor == result.cursor


def test_reused_native_tool_id_in_later_pair_does_not_change_prior_identity(records):
    initial = read(records)
    call = copy.deepcopy(records[2])
    call.update(id="00000006", parentId="00000005")
    result = copy.deepcopy(records[3])
    result.update(id="00000007", parentId="00000006")
    records.extend([call, result])
    all_events = read(records, "00000007").events
    assert all_events[2].content.call_id == initial.events[2].content.call_id
    delta = read(records, "00000007", initial.cursor)
    assert delta.events[1].content.call_id == delta.events[2].content.call_id
    assert delta.events[1].content.call_id != initial.events[2].content.call_id


def test_summary_projection_uses_native_self_boundary_and_preserves_archival_prefix(records):
    rows = [
        json.loads(x)
        for x in (FIXTURES / "pi-0.80.6-branch-compaction.jsonl").read_bytes().splitlines()
    ]
    events = read(rows, "00000008").events
    projected = serialize(events, TARGET, Path(rows[0]["cwd"]))
    native = [json.loads(x) for x in projected.data.splitlines()]
    compaction = next(x for x in native if x["type"] == "compaction")
    assert compaction["firstKeptEntryId"] == compaction["id"] and compaction["tokensBefore"] == 0
    again = decode(
        projected.data,
        TARGET,
        Path(rows[0]["cwd"]),
        native_version=VERSION,
        leaf_id=projected.leaf_id,
    )
    assert [e.kind for e in again.events] == [e.kind for e in events]
    assert [e.content.summary for e in again.events if e.kind == EventKind.COMPACTION] == [
        "SYNTHETIC_COMPACTION"
    ]


@pytest.mark.parametrize("field,value", [("provider", "\ud800"), ("model", ""), ("api", [])])
def test_projection_metadata_must_be_valid_native_text(records, field, value):
    with pytest.raises(HistoryConflict):
        serialize(read(records).events, TARGET, Path(records[0]["cwd"]), **{field: value})


def test_system_role_with_native_images_remains_malformed(records):
    records[1]["message"]["role"] = "system"
    with pytest.raises(HistoryConflict):
        read(records)


@pytest.mark.parametrize(
    "content", ["native instructions", [{"type": "text", "text": "native instructions"}]]
)
def test_system_text_is_not_silently_portable(records, content):
    records[1]["message"].update(role="system", content=content)
    value = read(records)
    assert all(event.provenance.record_index != 1 for event in value.events)
    assert [
        (loss.reason, loss.count)
        for loss in value.losses
        if loss.reason == "pi.native_context_message"
    ] == [("pi.native_context_message", 1)]


@pytest.mark.parametrize(
    "changes",
    [
        {"role": "unknownNativeRole"},
        {"content": [{"type": "image", "data": "not-system-text"}]},
        {"sections": []},
        {"sections": {"tools": 42}},
        {"toolsAdded": {}},
        {"toolsAdded": [{"name": "tool", "description": "description", "parameters": []}]},
        {"toolsRemoved": [{"name": ""}]},
    ],
)
def test_unknown_or_malformed_system_context_refuses(records, changes):
    records[1]["message"].update({"role": "system", **changes})
    with pytest.raises(HistoryConflict):
        read(records)


def test_system_context_loss_keeps_physical_prefix_cursor_and_no_duplicate(records):
    before = read(records)
    context = copy.deepcopy(records[1])
    context.update(id="00000006", parentId="00000005")
    context["message"] = {
        "role": "system",
        "content": "native system instructions",
        "timestamp": 1,
        "sections": {"tools": "native declarations", "removed": None},
        "toolsAdded": [{"name": "test", "description": "fixed", "parameters": {"type": "object"}}],
        "toolsRemoved": [{"name": "previous"}],
    }
    records.append(context)
    delta = read(records, leaf="00000006", cursor=before.cursor)
    assert not delta.events and delta.cursor.record_count == len(records)
    assert any(
        loss.reason == "pi.native_context_message" and loss.count == 1 for loss in delta.losses
    )
    assert not read(records, leaf="00000006", cursor=delta.cursor).events
    records[-1]["message"]["content"] = "changed native instructions"
    with pytest.raises(HistoryConflict, match="prefix changed"):
        read(records, leaf="00000006", cursor=delta.cursor)


@pytest.mark.parametrize("name,expected_count", [("rich", 9), ("summary", 7)])
def test_actual_sdk_cold_leaf_and_cli_resume_keep_prefix_and_incremental_events(
    name, expected_count
):
    folder = Path(__file__).parents[1] / "fixtures/pi-0.80.6"
    manifest = json.loads((folder / "history-manifest.json").read_bytes())
    before_meta = next(x for x in manifest["files"] if x["file"] == name + "-before.jsonl")
    after_meta = next(x for x in manifest["files"] if x["file"] == name + "-after.jsonl")
    initial = decode(
        (folder / before_meta["file"]).read_bytes(),
        before_meta["session_id"],
        Path("/fixture/work"),
        native_version=VERSION,
        leaf_id=before_meta["leaf_id"],
    )
    assert len(initial.events) == expected_count
    delta = decode(
        (folder / after_meta["file"]).read_bytes(),
        after_meta["session_id"],
        Path("/fixture/work"),
        native_version=VERSION,
        leaf_id=after_meta["leaf_id"],
        cursor=initial.cursor,
    )
    assert [e.content.text for e in delta.events] == [
        f"TASK014_CODEC_{name.upper()}_CONTINUATION",
        "TASK014_FIXED_REPLY",
    ]
    assert not decode(
        (folder / after_meta["file"]).read_bytes(),
        after_meta["session_id"],
        Path("/fixture/work"),
        native_version=VERSION,
        leaf_id=after_meta["leaf_id"],
        cursor=delta.cursor,
    ).events


@pytest.mark.parametrize("value", [9007199254740993, -9007199254740993])
def test_tool_integers_that_native_sdk_rounds_are_refused_in_both_directions(records, value):
    args = {"nested": [{"unsafe": value}]}
    events = read(records).events
    changed = tuple(
        replace(e, content=replace(e.content, arguments=args))
        if e.kind == EventKind.TOOL_CALL
        else e
        for e in events
    )
    with pytest.raises(HistoryConflict, match="integer"):
        serialize(changed, TARGET, Path(records[0]["cwd"]))
    records[2]["message"]["content"][1]["arguments"] = args
    with pytest.raises(HistoryConflict, match="integer"):
        read(records)


def test_safe_json_numeric_boundaries_and_boolean_types_roundtrip(records):
    args = {"min": -9007199254740991, "max": 9007199254740991, "values": [True, None, 0.25]}
    events = read(records).events
    changed = tuple(
        replace(e, content=replace(e.content, arguments=args))
        if e.kind == EventKind.TOOL_CALL
        else e
        for e in events
    )
    projected = serialize(changed, TARGET, Path(records[0]["cwd"]))
    result = decode(
        projected.data,
        TARGET,
        Path(records[0]["cwd"]),
        native_version=VERSION,
        leaf_id=projected.leaf_id,
    )
    assert (
        result.events[2].content.arguments == args
        and result.events[2].content.arguments["values"][0] is True
    )


@pytest.mark.parametrize("literal_first", [False, True])
def test_literal_tool_id_cannot_collide_with_generated_scoped_id(records, literal_first):
    call, result = read(records).events[2:4]

    def pair(label, call_id):
        return tuple(
            replace(
                event,
                event_id=event.event_id + "-" + label,
                provenance=replace(event.provenance, session_id=label),
                content=replace(event.content, call_id=call_id),
            )
            for event in (call, result)
        )

    a, b = pair("source-a", "shared"), pair("source-b", "shared")
    key = [a[0].provenance.harness, a[0].provenance.session_id, "shared"]
    generated = (
        "call_gh_"
        + hashlib.sha256(
            json.dumps(key, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()[:48]
    )
    literal = pair("source-c", generated)
    # Also reserve the first fallback name, before or after synthesized pairs.
    fallback_literal = pair("source-d", generated + "_1")
    pairs = (
        (literal, fallback_literal, a, b) if literal_first else (a, b, literal, fallback_literal)
    )
    events = tuple(p[0] for p in pairs) + tuple(p[1] for p in pairs)
    projected = serialize(events, TARGET, Path(records[0]["cwd"]))
    rows = [json.loads(line) for line in projected.data.splitlines()][1:]
    ids = [r["message"]["content"][0]["id"] for r in rows if r["message"]["role"] == "assistant"]
    results = [r["message"]["toolCallId"] for r in rows if r["message"]["role"] == "toolResult"]
    assert len(set(ids)) == 4 and ids == results
    assert generated in ids and generated + "_1" in ids and generated + "_2" in ids
    assert all(len(value) <= 64 for value in ids)
    decoded = decode(
        projected.data,
        TARGET,
        Path(records[0]["cwd"]),
        native_version=VERSION,
        leaf_id=projected.leaf_id,
    )
    assert [e.kind for e in decoded.events] == [e.kind for e in events]
    assert [e.content.arguments for e in decoded.events if e.kind == EventKind.TOOL_CALL] == [
        e.content.arguments for e in events if e.kind == EventKind.TOOL_CALL
    ]
    assert [e.content.text for e in decoded.events if e.kind == EventKind.TOOL_RESULT] == [
        e.content.text for e in events if e.kind == EventKind.TOOL_RESULT
    ]


@pytest.fixture
def empty_error_edit(records):
    rows = copy.deepcopy(records)
    stamp = "2026-12-23T00:00:00Z"
    rows += [
        {
            "type": "message",
            "id": "00000006",
            "parentId": "00000005",
            "timestamp": stamp,
            "message": {
                "role": "assistant",
                "content": [],
                "stopReason": "error",
                "api": "openai-completions",
                "provider": "synthetic",
                "model": "synthetic",
                "timestamp": 1797984000000,
            },
        },
        {
            "type": "context_edit",
            "id": "00000007",
            "parentId": "00000006",
            "timestamp": stamp,
            "targetId": "00000006",
            "replacement": None,
        },
    ]
    return rows


@pytest.mark.parametrize("version", [None, "1.10.0", "1.11.0"])
def test_empty_error_null_edit_keeps_canonical_prefix_and_idempotent_cursor(
    empty_error_edit, version
):
    rows = empty_error_edit
    original = read(rows[:-2])
    result = decode(
        raw(rows), SID, Path(rows[0]["cwd"]), native_version=version, leaf_id="00000007"
    )
    assert result.events == original.events
    assert result.cursor.byte_offset == len(raw(rows)) and result.cursor.record_count == len(rows)
    assert result.cursor.branch_head == result.cursor.last_record_id == "00000007"
    assert any(
        loss.reason == "pi.empty_error_context_edit" and loss.count == 1 for loss in result.losses
    )
    assert raw(rows).startswith(raw(rows[:-2]))
    delta = read(rows, "00000007", cursor=original.cursor)
    assert delta.events == () and delta.cursor == result.cursor
    again = read(rows, "00000007", cursor=result.cursor)
    assert again.events == () and again.losses == () and again.cursor == result.cursor
    changed = copy.deepcopy(rows)
    changed[-1]["timestamp"] = "2026-12-24T00:00:00Z"
    with pytest.raises(HistoryConflict, match="prefix"):
        read(changed, "00000007", cursor=result.cursor)


@pytest.mark.parametrize(
    "change",
    [
        "replacement-missing",
        "replacement-content",
        "replacement-false",
        "target-missing",
        "target-future",
        "target-self",
        "target-invalid",
        "target-nonempty",
        "target-tool",
        "target-user",
        "target-complete",
        "parent-missing",
        "parent-unknown",
        "parent-other-branch",
        "duplicate",
    ],
)
def test_context_edit_refuses_unverified_or_semantic_changes(empty_error_edit, change):
    rows = empty_error_edit
    edit, target = rows[-1], rows[-2]
    if change == "replacement-missing":
        edit.pop("replacement")
    elif change == "replacement-content":
        edit["replacement"] = {"content": "PRIVATE_SYNTHETIC"}
    elif change == "replacement-false":
        edit["replacement"] = False
    elif change == "target-missing":
        edit.pop("targetId")
    elif change == "target-future":
        edit["targetId"] = "00000008"
    elif change == "target-self":
        edit["targetId"] = edit["id"]
    elif change == "target-invalid":
        edit["targetId"] = []
    elif change == "target-nonempty":
        target["message"]["content"] = [{"type": "text", "text": "PRIVATE_SYNTHETIC"}]
    elif change == "target-tool":
        target["message"]["content"] = [
            {"type": "toolCall", "id": "fake", "name": "fake", "arguments": {}}
        ]
    elif change == "target-user":
        target["message"]["role"] = "user"
    elif change == "target-complete":
        target["message"]["stopReason"] = "stop"
    elif change == "parent-missing":
        edit.pop("parentId")
    elif change == "parent-unknown":
        edit["parentId"] = "ffffffff"
    elif change == "parent-other-branch":
        edit["parentId"] = "00000005"
    elif change == "duplicate":
        edit["id"] = target["id"]
    with pytest.raises(HistoryConflict, match="Pi context edit") as error:
        read(rows, edit["id"])
    assert "PRIVATE_SYNTHETIC" not in str(error.value)


@pytest.mark.parametrize("kept", ["00000006", "00000007"])
def test_context_edit_respects_selected_compaction_retention(empty_error_edit, kept):
    rows = empty_error_edit
    rows[-1].update(id="00000008", parentId="00000007")
    rows.insert(
        -1,
        {
            "type": "compaction",
            "id": "00000007",
            "parentId": "00000006",
            "timestamp": "2026-12-23T00:00:00Z",
            "firstKeptEntryId": kept,
            "summary": "Synthetic summary",
            "tokensBefore": 0,
        },
    )
    if kept == "00000007":
        with pytest.raises(HistoryConflict, match="outside selected model context"):
            read(rows, "00000008")
    else:
        original = read(rows[:-1], "00000007")
        result = read(rows, "00000008")
        assert original.events == result.events
        assert read(rows, "00000008", cursor=original.cursor).events == ()


def test_context_edit_never_selects_inactive_physical_tail(empty_error_edit):
    original = read(empty_error_edit[:-2])
    result = read(empty_error_edit)
    assert result.events == original.events
    assert result.cursor.branch_head == "00000005"
    assert result.cursor.last_record_id == "00000007"
    assert not any(loss.reason == "pi.empty_error_context_edit" for loss in result.losses)
    assert any(
        loss.reason == "pi.inactive_branch_entry" and loss.count == 2 for loss in result.losses
    )


def test_unknown_tree_type_has_content_free_named_refusal(empty_error_edit):
    empty_error_edit[-1]["type"] = "PRIVATE_SYNTHETIC_UNKNOWN"
    with pytest.raises(HistoryConflict, match="tree record type is unsupported") as error:
        read(empty_error_edit, "00000007")
    assert "PRIVATE_SYNTHETIC" not in str(error.value)


@pytest.mark.parametrize("clock", ["invalid", "2026-01-01T00:00:00", True, None])
def test_unknown_native_record_and_message_clocks_preserve_selected_events(records, clock):
    before = read(records)
    for record in records:
        record["timestamp"] = clock
        if isinstance(record.get("message"), dict):
            record["message"]["timestamp"] = clock
    after = read(records)
    assert after.events == tuple(replace(event, timestamp=None) for event in before.events)
    assert not read(records, cursor=after.cursor).events


@pytest.mark.parametrize("clock", ["missing", None, "invalid clock"])
def test_context_edit_clock_does_not_replace_target_and_branch_validation(empty_error_edit, clock):
    rows = empty_error_edit
    before = read(rows[:-2])
    if clock == "missing":
        rows[-1].pop("timestamp")
    else:
        rows[-1]["timestamp"] = clock
    result = read(rows, "00000007")
    assert result.events == before.events
    assert result.cursor.branch_head == "00000007"
    assert any(loss.reason == "pi.empty_error_context_edit" for loss in result.losses)
    assert not read(rows, "00000007", cursor=result.cursor).events
