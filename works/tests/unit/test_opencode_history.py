"""Pinned public export prefixes, private omissions and fresh native projections."""

import copy
import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.diagnostics import run_with_diagnostics
from git_harness.harnesses.opencode.history import FORMAT, VERSION, decode, serialize
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    canonical_event_id,
    encode_event,
)
from git_harness.session import Target

SID = "ses_22222222222242228222222222222222"
TARGET = "ses_33333333333343338333333333333333"
CWD = Path("/fixture/work")
FIXTURE = Path(__file__).parents[1] / "fixtures/v1/opencode-2.0.23.json"


def raw(value):
    return json.dumps(value).encode()


def read(value, cursor=None):
    return decode(raw(value), SID, CWD, native_version=VERSION, cursor=cursor)


def test_native_optional_fields_warn_and_keep_required_messages(capsys, tmp_path):
    value = json.loads(FIXTURE.read_text())
    before = read(value)
    value["futureBundleField"] = "PRIVATE_NATIVE_VALUE"
    value["info"].pop("projectID")
    value["info"]["time"].pop("updated")
    for record in value["messages"]:
        record["futureField"] = "PRIVATE_NATIVE_VALUE"
        record["time"].pop("created", None)
        for block in record.get("content", []):
            if isinstance(block, dict) and block.get("type") == "text":
                block["futureBlockField"] = "PRIVATE_NATIVE_VALUE"
    after = read(value)
    assert [e.content for e in after.events] == [e.content for e in before.events]
    assert read(value, after.cursor).events == ()
    value["messages"][0]["futureField"] = "CHANGED"
    with pytest.raises(HistoryConflict, match="prefix"):
        read(value, after.cursor)
    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: read(value))
    diagnostic = (target.path.parent / "diagnostics.log").read_text()
    warning = capsys.readouterr()
    assert not warning.out and not warning.err
    assert "OpenCode read_history" in diagnostic
    assert "futureField" in diagnostic and "projectID" in diagnostic
    assert "futureBundleField" in diagnostic
    assert "futureBlockField" in diagnostic
    assert "created" in diagnostic and "PRIVATE_NATIVE_VALUE" not in diagnostic


def test_missing_native_location_is_a_read_command_error():
    value = json.loads(FIXTURE.read_text())
    del value["info"]["location"]
    with pytest.raises(HistoryConflict, match="info.id/location.directory"):
        read(value)


@pytest.fixture
def data():
    return json.loads(FIXTURE.read_bytes())


def test_fixture_preserves_order_images_completed_pairs_and_summary(data):
    result = read(data)
    assert [x.kind for x in result.events] == [
        EventKind.MESSAGE,
        EventKind.MESSAGE,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
        EventKind.COMPACTION,
        EventKind.MESSAGE,
        EventKind.MESSAGE,
    ]
    assert len(result.events[0].content.images) == len(result.events[3].content.images) == 1
    assert result.events[2].content.call_id == result.events[3].content.call_id
    assert result.events[2].timestamp != result.events[3].timestamp
    assert result.events[3].content.text == "/work"
    assert result.cursor.record_count == len(data["messages"])
    assert result.cursor.format_version == FORMAT and result.cursor.branch_head is None


def test_projection_roundtrip_has_new_native_ids_and_typed_content(data):
    before = read(data)
    payload, losses = serialize(before.events, TARGET, CWD, timestamp="2026-11-28T00:00:00Z")
    value = json.loads(payload)
    assert value["info"]["id"] == TARGET and len({x["id"] for x in value["messages"]}) == len(
        value["messages"]
    )
    after = decode(payload, TARGET, CWD, native_version=VERSION)
    assert [e.kind for e in after.events] == [e.kind for e in before.events]
    assert [e.content.text for e in after.events if e.kind == EventKind.MESSAGE] == [
        e.content.text for e in before.events if e.kind == EventKind.MESSAGE
    ]
    assert after.events[2].content.arguments == before.events[2].content.arguments
    assert after.events[3].content.images == before.events[3].content.images
    assert after.events[4].content.summary == before.events[4].content.summary
    assert dict((x.reason, x.count) for x in losses)["opencode.renamed_tool_identity"] == 2


def test_repeated_text_is_distinct_and_runtime_reasoning_is_never_exported(data):
    first = data["messages"][1]
    first["content"] = [
        {"type": "text", "text": "same"},
        {
            "type": "reasoning",
            "text": "PRIVATE_REASONING_SENTINEL",
            "state": {"signature": "PRIVATE_SIGNATURE"},
        },
        {"type": "text", "text": "same"},
    ]
    result = read(data)
    text = [e for e in result.events if e.kind == EventKind.MESSAGE and e.content.text == "same"]
    assert len(text) == 2 and text[0].event_id != text[1].event_id
    assert b"PRIVATE_" not in b"".join(encode_event(e) for e in result.events)
    counts = {x.reason: x.count for x in result.losses}
    assert counts["opencode.private_reasoning"] == counts["opencode.private_provider_state"] == 1


def test_cursor_ignores_export_formatting_and_volatile_session_metadata(data):
    before = read(data)
    data["info"]["title"] = "new title"
    data["info"]["time"]["updated"] += 1000
    result = decode(
        json.dumps(data, indent=4).encode(), SID, CWD, native_version=VERSION, cursor=before.cursor
    )
    assert not result.events and not result.losses and result.cursor == before.cursor


def test_cursor_append_preserves_prefix_and_never_deduplicates(data):
    before = read(data)
    message = copy.deepcopy(data["messages"][0])
    message["id"] = "msg_newuser"
    data["messages"].append(message)
    delta = read(data, before.cursor)
    assert len(delta.events) == 1 and delta.events[0].content == before.events[0].content
    assert delta.events[0].event_id != before.events[0].event_id
    assert not read(data, delta.cursor).events
    data["messages"][0]["text"] = "changed"
    with pytest.raises(HistoryConflict, match="prefix"):
        read(data, delta.cursor)


@pytest.mark.parametrize(
    "field,value",
    [
        ("harness", "claude"),
        ("session_id", TARGET),
        ("format_version", "unknown"),
        ("record_count", True),
        ("record_count", -1),
        ("record_count", 999),
        ("byte_offset", -1),
        ("prefix_sha256", "0" * 64),
        ("last_record_id", "msg_wrong"),
        ("branch_head", "msg_branch"),
    ],
)
def test_foreign_tampered_cursors_refuse(data, field, value):
    old = read(data).cursor
    with pytest.raises(HistoryConflict):
        read(data, replace(old, **{field: value}))


def test_pending_tool_holds_the_entire_mutable_message_and_later_records(data):
    data["messages"][2]["content"][0]["state"] = {
        "status": "running",
        "input": {"command": "pwd"},
        "metadata": {},
    }
    before = read(data)
    assert before.cursor.record_count == 2 and len(before.events) == 2
    assert not read(data, before.cursor).events
    data["messages"][2]["content"][0]["state"] = {
        "status": "completed",
        "input": {"command": "pwd"},
        "content": [{"type": "text", "text": "done"}],
    }
    after = read(data, before.cursor)
    assert [e.kind for e in after.events[:2]] == [EventKind.TOOL_CALL, EventKind.TOOL_RESULT]
    assert after.cursor.record_count == 6


def test_unsettled_assistant_does_not_advance_past_future_output(data):
    del data["messages"][1]["time"]["completed"]
    first = read(data)
    assert first.cursor.record_count == 1 and len(first.events) == 1
    data["messages"][1]["time"]["completed"] = data["messages"][1]["time"]["created"]
    assert len(read(data, first.cursor).events) == 6


def test_qualified_tool_ids_stay_stable_when_later_native_id_is_reused(data):
    before = read(data)
    duplicate = copy.deepcopy(data["messages"][2])
    duplicate["id"] = "msg_secondtool"
    data["messages"].append(duplicate)
    after = read(data)
    calls = [e for e in after.events if e.kind == EventKind.TOOL_CALL]
    assert (
        len(calls) == 2
        and calls[0].content.call_id == before.events[2].content.call_id != calls[1].content.call_id
    )
    assert len(read(data, before.cursor).events) == 2


@pytest.mark.parametrize(
    "change",
    [
        "foreign-id",
        "cwd",
        "relative",
        "legacy",
        "fork",
        "revert",
        "parent",
        "duplicate-id",
        "bad-assistant",
        "unknown-type",
    ],
)
def test_invalid_identity_or_envelope_refuses(data, change):
    version = VERSION
    cwd = CWD
    if change == "foreign-id":
        data["info"]["id"] = TARGET
    elif change == "cwd":
        data["info"]["location"]["directory"] = "/foreign"
    elif change == "relative":
        cwd = Path("relative")
    elif change == "legacy":
        data = json.loads((FIXTURE.with_name("opencode-1.17.20.json")).read_bytes())
    elif change == "fork":
        data["info"]["fork"] = {}
    elif change == "revert":
        data["info"]["revert"] = {"messageID": data["messages"][0]["id"]}
    elif change == "parent":
        data["info"]["parentID"] = TARGET
    elif change == "duplicate-id":
        data["messages"][1]["id"] = data["messages"][0]["id"]
    elif change == "bad-assistant":
        data["messages"][1]["content"] = None
    elif change == "unknown-type":
        data["messages"][0]["type"] = "future-message"
    with pytest.raises(HistoryConflict):
        decode(raw(data), SID, cwd, native_version=version)


@pytest.mark.parametrize(
    "payload",
    [
        b"{",
        b"[]",
        b"\xff",
        b'{"info":{},"info":{}}',
        b'{"x":NaN}',
        b'{"x":1e999}',
        b'{"x":"\\ud800"}',
    ],
)
def test_malformed_json_is_a_conflict(payload):
    with pytest.raises(HistoryConflict):
        decode(payload, SID, CWD, native_version=VERSION)


@pytest.mark.parametrize(
    "change", ["bad-image", "bad-text", "bad-tool", "bad-result", "bad-error", "bad-summary"]
)
def test_selected_malformed_content_is_never_silently_skipped(data, change):
    if change == "bad-image":
        data["messages"][0]["files"][0]["data"] = "not base64"
    elif change == "bad-text":
        data["messages"][0]["text"] = 4
    elif change == "bad-tool":
        data["messages"][2]["content"][0]["state"]["input"] = "not object"
    elif change == "bad-result":
        data["messages"][2]["content"][0]["state"]["content"] = []
    elif change == "bad-error":
        data["messages"][2]["content"][0]["state"] = {
            "status": "error",
            "input": {},
            "error": {"type": "ToolError", "message": 4},
        }
    elif change == "bad-summary":
        data["messages"][3]["summary"] = 4
    with pytest.raises(HistoryConflict):
        read(data)


def test_uri_origin_drops_only_metadata_and_external_tool_file_is_not_fetched(data):
    data["messages"][0]["files"][0]["source"] = {
        "type": "uri",
        "uri": "https://must-not-fetch.invalid/image",
    }
    data["messages"][2]["content"][0]["state"]["content"] = [
        {"type": "text", "text": "done"},
        {"type": "file", "uri": "https://must-not-fetch.invalid/tool.png", "mime": "image/png"},
    ]
    result = read(data)
    assert len(result.events[0].content.images) == 1 and not result.events[3].content.images
    assert "must-not-fetch" not in repr(result.events)
    counts = {x.reason: x.count for x in result.losses}
    assert counts["opencode.file_origin"] == counts["opencode.external_or_unsupported_file"] == 1


def test_writer_scopes_colliding_tool_pairs_and_reports_reorder(data):
    before = read(data).events
    pair = before[2:4]
    copied = [
        replace(
            e,
            event_id=e.event_id + "copy",
            provenance=replace(e.provenance, session_id="second-source"),
        )
        for e in pair
    ]
    events = (pair[0], copied[0], pair[1], copied[1])
    body, losses = serialize(events, TARGET, CWD)
    native = json.loads(body)
    tools = [m["content"][0] for m in native["messages"]]
    assert len({t["id"] for t in tools}) == 2
    result = decode(body, TARGET, CWD, native_version=VERSION)
    assert (
        len(result.events) == 4
        and result.events[0].content.call_id == result.events[1].content.call_id
    )
    counts = {x.reason: x.count for x in losses}
    assert (
        counts["opencode.renamed_tool_identity"] == 4
        and counts["opencode.inline_tool_result_reordered"] == 2
    )


@pytest.mark.parametrize(
    "change",
    ["missing-result", "duplicate-call", "result-before-call", "bad-timestamp", "relative-cwd"],
)
def test_writer_preflight_refuses_incomplete_or_invalid_projection(data, change):
    events = read(data).events
    cwd = CWD
    if change == "missing-result":
        events = events[:3]
    elif change == "duplicate-call":
        events = (events[2], replace(events[2], event_id="another-id"), events[3])
    elif change == "result-before-call":
        events = (events[3], events[2])
    elif change == "bad-timestamp":
        events = (replace(events[0], timestamp="not a timestamp"),)
    elif change == "relative-cwd":
        cwd = Path("relative")
    with pytest.raises(HistoryConflict):
        serialize(events, TARGET, cwd)


def test_tool_error_text_and_images_remain_linked(data):
    events = read(data).events
    changed = (events[2], replace(events[3], content=replace(events[3].content, is_error=True)))
    body, _ = serialize(changed, TARGET, CWD)
    readback = decode(body, TARGET, CWD, native_version=VERSION)
    assert readback.events[1].content.is_error and readback.events[1].content.text == "/work"
    assert readback.events[1].content.images == events[3].content.images


def test_logical_export_prefix_differs_from_serialized_file_bytes(tmp_path):
    # A standalone synthesized export with two equal assistant texts and idle.
    provenance = Provenance("fixture", "source", 0)
    event = PortableEvent(
        canonical_event_id(provenance),
        provenance,
        EventKind.MESSAGE,
        MessageContent("same"),
        Role.ASSISTANT,
    )
    second = replace(event, event_id="second", provenance=replace(provenance, record_index=1))
    payload, _ = serialize([event, second], TARGET, tmp_path)
    value = decode(payload, TARGET, tmp_path, native_version=VERSION)
    assert len(value.events) == 2 and value.events[0].event_id != value.events[1].event_id
    assert value.cursor.byte_offset != len(payload)


@pytest.mark.parametrize("name,expected", [("rich", 10), ("summary", 7)])
def test_actual_native_import_resume_exports_preserve_stable_prefix(name, expected):
    directory = Path(__file__).parents[1] / "fixtures/opencode-2.0.23"
    before = json.loads((directory / f"{name}-before.json").read_bytes())
    after = json.loads((directory / f"{name}-after.json").read_bytes())
    sid = before["info"]["id"]
    initial = decode(raw(before), sid, CWD, native_version=VERSION)
    assert len(initial.events) == expected
    delta = decode(raw(after), sid, CWD, native_version=VERSION, cursor=initial.cursor)
    assert [e.content.text for e in delta.events] == [
        f"TASK013_CODEC_{name.upper()}_CONTINUATION",
        "TASK013_FIXED_REPLY",
    ]
    assert not decode(raw(after), sid, CWD, native_version=VERSION, cursor=delta.cursor).events
    if name == "rich":
        repeated = [
            e for e in initial.events if getattr(e.content, "text", "") == "TASK013_REPEATED_TEXT"
        ]
        assert len(repeated) == 2 and repeated[0].event_id != repeated[1].event_id
        calls = [e.content.call_id for e in initial.events if e.kind == EventKind.TOOL_CALL]
        results = [e.content.call_id for e in initial.events if e.kind == EventKind.TOOL_RESULT]
        assert len(set(calls)) == 2 and calls == results
    else:
        assert any(e.kind == EventKind.COMPACTION for e in initial.events)


@pytest.mark.parametrize("value", [[], {}])
@pytest.mark.parametrize("field", ["tool-state", "file-source", "assistant-block"])
def test_nested_invalid_tags_raise_history_conflict(data, field, value):
    if field == "tool-state":
        data["messages"][2]["content"][0]["state"]["status"] = value
    elif field == "file-source":
        data["messages"][0]["files"][0]["source"]["type"] = value
    else:
        data["messages"][1]["content"][0]["type"] = value
    with pytest.raises(HistoryConflict):
        read(data)


@pytest.mark.parametrize(
    "stamp", ["2026-12-01T00:00:00Z", "2026-12-01T00:00:00+00:00", "2026-12-01T00:00:00.000Z"]
)
def test_timestamp_representation_change_is_reported_even_without_precision_loss(stamp):
    from datetime import datetime

    event = PortableEvent(
        "one",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("same 世界"),
        Role.USER,
        stamp,
    )
    body, losses = serialize((event,), TARGET, CWD)
    after = decode(body, TARGET, CWD, native_version=VERSION).events
    assert len(after) == 1 and after[0].content == event.content and after[0].role == event.role
    assert datetime.fromisoformat(after[0].timestamp) == datetime.fromisoformat(stamp)
    assert {loss.reason: loss.count for loss in losses} == (
        {"opencode.timestamp_format_normalized": 1} if stamp != after[0].timestamp else {}
    )


def test_preserved_physical_tool_id_still_reports_native_qualification():
    from git_harness.history import ToolCallContent, ToolResultContent

    events = (
        PortableEvent(
            "call",
            Provenance("fixture", "source", 0),
            EventKind.TOOL_CALL,
            ToolCallContent("physical-id", "inspect", {"path": "世界"}),
            Role.ASSISTANT,
            "2026-12-01T00:00:00.000Z",
        ),
        PortableEvent(
            "result",
            Provenance("fixture", "source", 1),
            EventKind.TOOL_RESULT,
            ToolResultContent("physical-id", "result 世界"),
            Role.TOOL,
            "2026-12-01T00:00:00.000Z",
        ),
    )
    body, losses = serialize(events, TARGET, CWD)
    after = decode(body, TARGET, CWD, native_version=VERSION).events
    assert len(after) == 2 and [event.kind for event in after] == [event.kind for event in events]
    assert after[0].content.arguments == events[0].content.arguments
    assert after[0].content.name == events[0].content.name
    assert after[1].content.text == events[1].content.text
    assert after[0].content.call_id == after[1].content.call_id != "physical-id"
    assert {loss.reason: loss.count for loss in losses} == {"opencode.qualified_tool_identity": 2}


@pytest.mark.parametrize("release", ["2.2.7", "99.0.0", None])
def test_release_observation_does_not_replace_transfer_schema_or_prefix_checks(data, release):
    expected = read(data)
    actual = decode(raw(data), SID, CWD, native_version=release)
    assert actual == expected
    data["messages"][0]["text"] = "changed prefix"
    with pytest.raises(HistoryConflict, match="prefix"):
        decode(raw(data), SID, CWD, native_version=release, cursor=expected.cursor)


@pytest.mark.parametrize("clock", ["invalid clock", True, -1])
def test_invalid_ordering_clocks_keep_completed_content_but_never_invent_timestamps(data, clock):
    before = read(data)
    data["info"]["time"].update(created=1000, updated=0)
    for record in data["messages"]:
        if "time" in record:
            record["time"] = {key: clock for key in record["time"]}
        for block in record.get("content", []):
            if isinstance(block, dict) and "time" in block:
                block["time"] = {key: clock for key in block["time"]}
    after = read(data)
    assert after.events == tuple(replace(event, timestamp=None) for event in before.events)
    assert not read(data, after.cursor).events


@pytest.mark.parametrize("state", ["missing", "null", "running-tool", "malformed-container"])
def test_clock_fallback_keeps_actual_completion_and_tool_boundaries(data, state):
    data["messages"][1]["time"]["completed"] = "invalid clock"
    if state == "missing":
        data["messages"][1]["time"].pop("completed")
    elif state == "null":
        data["messages"][1]["time"]["completed"] = None
    elif state == "running-tool":
        data["messages"][2]["content"][0]["state"]["status"] = "running"
    else:
        data["messages"][1]["time"] = []
    if state == "malformed-container":
        with pytest.raises(HistoryConflict):
            read(data)
    else:
        after = read(data)
        assert after.cursor.record_count == (2 if state == "running-tool" else 1)
        assert not read(data, after.cursor).events
