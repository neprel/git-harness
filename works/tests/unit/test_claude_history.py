import copy
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.diagnostics import run_with_diagnostics
from git_harness.harnesses.claude.history import FORMAT, decode, project_directory_name
from git_harness.history import EventKind, HistoryConflict, Role, encode_event
from git_harness.session import Target

pytestmark = pytest.mark.unit
ROOT = Path(__file__).parents[1] / "fixtures/v1/claude-2.1.209.jsonl"
SID = "10000000-0000-4000-8000-000000000000"
CWD = Path("/work")


def records():
    return [json.loads(line) for line in ROOT.read_text().splitlines()]


def raw(items):
    return b"".join((json.dumps(item, ensure_ascii=False) + "\n").encode() for item in items)


def test_native_optional_fields_warn_and_keep_the_selected_graph(capsys, tmp_path):
    items = records()
    before = decode(raw(items), SID, CWD)
    for item in items:
        item.pop("timestamp", None)
        item["futureField"] = "PRIVATE_NATIVE_VALUE"
        message = item.get("message", {})
        if isinstance(message.get("content"), list):
            for block in message["content"]:
                block["futureBlockField"] = "PRIVATE_NATIVE_VALUE"
    data = raw(items)
    after = decode(data, SID, CWD)
    assert [e.content for e in after.events] == [e.content for e in before.events]
    assert all(e.timestamp is None for e in after.events)
    assert decode(data, SID, CWD, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        decode(ROOT.read_bytes(), SID, CWD, after.cursor)
    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: decode(data, SID, CWD))
    diagnostic = (target.path.parent / "diagnostics.log").read_text()
    warning = capsys.readouterr()
    assert not warning.out and not warning.err
    assert "Claude read_history" in diagnostic
    assert "futureField" in diagnostic and "timestamp" in diagnostic
    assert "futureBlockField" in diagnostic
    assert "PRIVATE_NATIVE_VALUE" not in diagnostic


def test_missing_native_session_is_a_read_command_error():
    items = records()
    del items[0]["sessionId"]
    with pytest.raises(HistoryConflict, match="sessionId and cwd"):
        decode(raw(items), SID, CWD)


def append_turn(items, parent=None):
    user, assistant = copy.deepcopy(items[:2])
    user["uuid"] = "20000000-0000-4000-8000-000000000001"
    user["parentUuid"] = parent or items[-1]["leafUuid"]
    user["message"]["content"] = "Repeated synthetic text"
    assistant["uuid"] = "20000000-0000-4000-8000-000000000002"
    assistant["parentUuid"] = user["uuid"]
    assistant["message"]["content"] = [{"type": "text", "text": "Repeated synthetic text"}]
    return [
        *items,
        user,
        assistant,
        {"type": "last-prompt", "sessionId": SID, "leafUuid": assistant["uuid"]},
    ]


def test_exact_fixture_preserves_graph_tools_images_and_summary():
    snapshot = decode(ROOT.read_bytes(), SID, CWD)
    assert len(snapshot.events) == 9
    assert [event.kind for event in snapshot.events].count(EventKind.MESSAGE) == 6
    call = next(event for event in snapshot.events if event.kind == EventKind.TOOL_CALL)
    result = next(event for event in snapshot.events if event.kind == EventKind.TOOL_RESULT)
    assert call.content.call_id == result.content.call_id == "toolu_fixture_1"
    assert result.role == Role.TOOL and len(result.content.images) == 1
    assert sum(len(getattr(event.content, "images", ())) for event in snapshot.events) == 2
    summary = next(event for event in snapshot.events if event.kind == EventKind.COMPACTION)
    assert "ALPHA-1042" in summary.content.summary
    assert not snapshot.losses
    assert snapshot.cursor.prefix_sha256 == hashlib.sha256(ROOT.read_bytes()).hexdigest()
    assert snapshot.cursor.byte_offset == len(ROOT.read_bytes())
    assert snapshot.cursor.record_count == 9
    assert not decode(ROOT.read_bytes(), SID, CWD, snapshot.cursor).events


def test_incremental_graph_append_preserves_repeated_text_and_identities():
    initial = ROOT.read_bytes()
    cursor = decode(initial, SID, CWD).cursor
    items = append_turn(records())
    addition = raw(items[-3:])
    snapshot = decode(initial + addition, SID, CWD, cursor)
    assert [event.content.text for event in snapshot.events] == ["Repeated synthetic text"] * 2
    assert len({event.event_id for event in snapshot.events}) == 2
    assert snapshot.events[0].provenance.source_id == items[-3]["uuid"]
    assert snapshot.cursor.branch_head == items[-2]["uuid"]
    assert not decode(initial + addition, SID, CWD, snapshot.cursor).events


def test_tool_child_can_precede_parent_physically_but_not_logically():
    items = records()
    root, call, result = items[:3]
    call["message"]["content"] = call["message"]["content"][1:]
    snapshot = decode(
        raw(
            [
                root,
                result,
                call,
                {"type": "last-prompt", "sessionId": SID, "leafUuid": result["uuid"]},
            ]
        ),
        SID,
        CWD,
    )
    assert [event.kind for event in snapshot.events[-2:]] == [
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
    ]
    assert [event.provenance.record_index for event in snapshot.events[-2:]] == [2, 1]


def test_unfinished_tool_holds_cursor_before_call_then_exports_complete_pair():
    items = records()
    first = raw(items[:2])
    snapshot = decode(first, SID, CWD)
    assert snapshot.cursor.record_count == 1
    assert len(snapshot.events) == 2
    resumed = decode(first + raw(items[2:]), SID, CWD, snapshot.cursor)
    assert [event.kind for event in resumed.events].count(EventKind.TOOL_CALL) == 1
    assert [event.kind for event in resumed.events].count(EventKind.TOOL_RESULT) == 1
    assert len(snapshot.events + resumed.events) == 9


@pytest.mark.parametrize(
    "mutation",
    [
        lambda items: items[0].__setitem__("sessionId", "20000000-0000-4000-8000-000000000000"),
        lambda items: items[0].__setitem__("cwd", "/another"),
        lambda items: items[0].__setitem__("cwd", "relative"),
        lambda items: items[0].__setitem__("uuid", "not-a-uuid"),
        lambda items: items[1].__setitem__("uuid", items[0]["uuid"]),
        lambda items: items[0].__setitem__("parentUuid", items[1]["uuid"]),
        lambda items: items[0].__setitem__("parentUuid", "30000000-0000-4000-8000-000000000000"),
        lambda items: items[-1].__setitem__("leafUuid", "30000000-0000-4000-8000-000000000000"),
        lambda items: items[0].__setitem__("isSidechain", "false"),
        lambda items: items[0].__setitem__("isMeta", 1),
        lambda items: items[0]["message"].__setitem__("role", "system"),
        lambda items: items[4].__setitem__("compactMetadata", None),
        lambda items: items[4].__setitem__(
            "compactMetadata", {"preservedSegment": {"headUuid": "unsupported"}}
        ),
        lambda items: items[5].__setitem__("parentUuid", items[0]["uuid"]),
    ],
)
def test_invalid_identity_graph_or_privileged_semantics_refuse(mutation):
    items = records()
    mutation(items)
    with pytest.raises(HistoryConflict):
        decode(raw(items), SID, CWD)


@pytest.mark.parametrize(
    "invalid",
    [
        b"",
        b"{}",
        b"[]\n",
        b"{bad}\n",
        b'{"x":1,"x":2}\n',
        b'{"x":NaN}\n',
        b'{"x":1e9999}\n',
        b"\xff\n",
        "{}\n".encode("utf-16"),
    ],
)
def test_malformed_physical_stream_refuses(invalid):
    with pytest.raises(HistoryConflict):
        decode(invalid, SID, CWD)


def test_changed_prefix_and_selected_branch_refuse():
    initial = ROOT.read_bytes()
    cursor = decode(initial, SID, CWD).cursor
    with pytest.raises(HistoryConflict):
        decode(initial.replace(b"ALPHA-1042", b"ALPHA-9999"), SID, CWD, cursor)
    with pytest.raises(HistoryConflict):
        decode(raw(records()[:3]), SID, CWD, cursor)
    branched = append_turn(records(), parent=records()[0]["uuid"])
    with pytest.raises(HistoryConflict):
        decode(initial + raw(branched[-3:]), SID, CWD, cursor)


@pytest.mark.parametrize(
    "field,value",
    [
        ("harness", "codex"),
        ("session_id", "other"),
        ("format_version", "unknown"),
        ("record_count", True),
        ("record_count", 100),
        ("record_count", -1),
        ("byte_offset", 0),
        ("byte_offset", False),
        ("prefix_sha256", "0" * 64),
        ("branch_head", None),
        ("last_record_id", None),
    ],
)
def test_forged_cursor_fields_refuse(field, value):
    initial = ROOT.read_bytes()
    cursor = decode(initial, SID, CWD).cursor
    with pytest.raises(HistoryConflict):
        decode(initial, SID, CWD, replace(cursor, **{field: value}))


def test_private_and_unsupported_blocks_count_without_copying_content():
    items = records()
    items[1]["message"]["content"].extend(
        [
            {"type": "thinking", "thinking": "PRIVATE-REASONING", "signature": "SECRET"},
            {"type": "document", "source": {"url": "https://private.invalid/NEVER-FETCH"}},
        ]
    )
    items[0]["message"]["content"].append(
        {"type": "image", "source": {"type": "url", "url": "https://private.invalid/NEVER-FETCH"}}
    )
    snapshot = decode(raw(items), SID, CWD)
    encoded = b"".join(encode_event(event) for event in snapshot.events)
    assert b"PRIVATE-REASONING" not in encoded and b"SECRET" not in encoded
    assert b"NEVER-FETCH" not in encoded
    assert {loss.reason: loss.count for loss in snapshot.losses} == {
        "claude.private_reasoning": 1,
        "claude.unsupported_image": 1,
        "claude.unsupported_message_block": 1,
    }
    assert not decode(raw(items), SID, CWD, snapshot.cursor).losses


@pytest.mark.parametrize(
    "change",
    [
        lambda items: items[1]["message"]["content"].pop(),
        lambda items: items[1]["message"]["content"][1].__setitem__("input", []),
        lambda items: items[2]["message"]["content"][0].__setitem__("is_error", "false"),
        lambda items: items[2]["message"]["content"][0].__setitem__("tool_use_id", "missing"),
        lambda items: items[0]["message"]["content"][1]["source"].__setitem__("data", "not-base64"),
    ],
)
def test_tool_and_image_integrity_refuse(change):
    items = records()
    change(items)
    with pytest.raises(HistoryConflict):
        decode(raw(items), SID, CWD)


def test_subagent_transcript_and_relative_launch_refuse():
    items = records()
    for item in items:
        if item.get("type") in {"user", "assistant"}:
            item["isSidechain"] = True
    with pytest.raises(HistoryConflict):
        decode(raw(items), SID, CWD)
    with pytest.raises(HistoryConflict):
        decode(ROOT.read_bytes(), SID, Path("relative"))
    assert project_directory_name(Path("/repo/a_b/project.name")) == "-repo-a-b-project-name"
    with pytest.raises(HistoryConflict):
        project_directory_name(Path("relative"))


def test_writer_preserves_portable_semantics_and_source_graph_without_raw_context():
    from git_harness.harnesses.claude.history import serialize
    from git_harness.history import event_record

    source = decode(ROOT.read_bytes(), SID, CWD).events
    destination = "40000000-0000-4000-8000-000000000000"
    encoded, losses = serialize(source, destination, Path("/new-work"))
    replay = decode(encoded, destination, Path("/new-work")).events
    assert len(replay) == len(source)
    assert [(event.kind, event.role, event.content) for event in replay] == [
        (event.kind, event.role, event.content) for event in source
    ]
    assert not losses
    assert all(event.provenance.session_id == destination for event in replay)
    assert all(event_record(event) for event in replay)
    lines = [json.loads(line) for line in encoded.splitlines()]
    assert all(record["cwd"] == "/new-work" and record["version"] is None for record in lines)
    assert all("permissionMode" not in record and "promptSource" not in record for record in lines)
    assert b"Synthetic compaction boundary." not in encoded


def test_writer_renames_colliding_ids_by_source_and_preserves_linked_results():
    from git_harness.harnesses.claude.history import serialize

    source = decode(ROOT.read_bytes(), SID, CWD).events
    pair = tuple(
        event for event in source if event.kind in {EventKind.TOOL_CALL, EventKind.TOOL_RESULT}
    )
    other = tuple(
        replace(
            event,
            event_id="other-" + event.event_id,
            provenance=replace(event.provenance, harness="codex", session_id="other-source"),
        )
        for event in pair
    )
    encoded, losses = serialize((*pair, *other), SID, CWD)
    replay = decode(encoded, SID, CWD).events
    calls = [event.content.call_id for event in replay if event.kind == EventKind.TOOL_CALL]
    results = [event.content.call_id for event in replay if event.kind == EventKind.TOOL_RESULT]
    assert calls == results and len(set(calls)) == 2
    assert calls[0] == "toolu_fixture_1" and calls[1].startswith("toolu_gh_")
    assert {loss.reason: loss.count for loss in losses} == {"claude.renamed_tool_identity": 2}
    assert serialize((*pair, *other), SID, CWD)[1] == losses


def test_writer_normalizes_nonportable_target_tool_id_without_breaking_linkage():
    from git_harness.harnesses.claude.history import serialize

    pair = tuple(
        event
        for event in decode(ROOT.read_bytes(), SID, CWD).events
        if event.kind in {EventKind.TOOL_CALL, EventKind.TOOL_RESULT}
    )
    changed = tuple(
        replace(event, content=replace(event.content, call_id="source/tool:id")) for event in pair
    )
    encoded, losses = serialize(changed, SID, CWD)
    replay = decode(encoded, SID, CWD).events
    assert replay[0].content.call_id == replay[1].content.call_id
    assert replay[0].content.call_id.startswith("toolu_gh_")
    assert next(loss.count for loss in losses if loss.reason == "claude.renamed_tool_identity") == 2


@pytest.mark.parametrize(
    "choice", ["unfinished", "orphan", "duplicate_call", "duplicate_result", "duplicate_event"]
)
def test_writer_refuses_ambiguous_portable_tools_before_publication(choice):
    from git_harness.harnesses.claude.history import serialize

    pair = tuple(
        event
        for event in decode(ROOT.read_bytes(), SID, CWD).events
        if event.kind in {EventKind.TOOL_CALL, EventKind.TOOL_RESULT}
    )
    call, result = pair
    cases = {
        "unfinished": [call],
        "orphan": [result],
        "duplicate_call": [call, replace(call, event_id="duplicate-call"), result],
        "duplicate_result": [call, result, replace(result, event_id="duplicate-result")],
        "duplicate_event": [call, call, result],
    }
    with pytest.raises(HistoryConflict):
        serialize(cases[choice], SID, CWD)


def test_writer_counts_unsupported_assistant_images_and_added_timestamp():
    from git_harness.harnesses.claude.history import serialize
    from git_harness.history import MessageContent

    source = decode(ROOT.read_bytes(), SID, CWD).events
    user_image = next(
        event for event in source if event.kind == EventKind.MESSAGE and event.content.images
    )
    event = replace(
        user_image,
        role=Role.ASSISTANT,
        content=MessageContent("Retained text", user_image.content.images),
        timestamp=None,
    )
    encoded, losses = serialize([event], SID, CWD, timestamp="2026-11-28T00:00:00Z")
    replay = decode(encoded, SID, CWD).events
    assert replay[0].content.text == "Retained text" and not replay[0].content.images
    assert replay[0].timestamp == "2026-11-28T00:00:00Z"
    assert {loss.reason: loss.count for loss in losses} == {
        "claude.added_timestamp": 1,
        "claude.assistant_images": 1,
    }
    with pytest.raises(HistoryConflict):
        serialize([replace(event, content=replace(event.content, text=""))], SID, CWD)


def test_writer_normalizes_tool_roles_and_preserves_error_flag():
    from git_harness.harnesses.claude.history import serialize

    pair = tuple(
        event
        for event in decode(ROOT.read_bytes(), SID, CWD).events
        if event.kind in {EventKind.TOOL_CALL, EventKind.TOOL_RESULT}
    )
    call = replace(pair[0], role=None)
    result = replace(pair[1], role=None, content=replace(pair[1].content, is_error=True))
    encoded, losses = serialize([call, result], SID, CWD)
    replay = decode(encoded, SID, CWD).events
    assert replay[0].role == Role.ASSISTANT and replay[1].role == Role.TOOL
    assert replay[1].content.is_error is True
    assert {loss.reason: loss.count for loss in losses} == {"claude.normalized_tool_role": 2}


def test_inactive_branch_is_excluded_and_existing_selected_branch_is_authoritative():
    items = records()
    alternate = copy.deepcopy(items[0])
    alternate["uuid"] = "50000000-0000-4000-8000-000000000000"
    alternate["message"]["content"] = "INACTIVE-DO-NOT-COPY"
    snapshot = decode(raw([*items, alternate]), SID, CWD)
    assert b"INACTIVE-DO-NOT-COPY" not in b"".join(encode_event(event) for event in snapshot.events)
    assert {loss.reason: loss.count for loss in snapshot.losses} == {
        "claude.inactive_or_metadata_record": 1
    }


def test_saved_leaf_lag_holds_descendant_until_native_selection_is_durable():
    initial = ROOT.read_bytes()
    old = decode(initial, SID, CWD)
    addition = append_turn(records())[-3:]
    busy = initial + raw(addition[:2])
    held = decode(busy, SID, CWD, old.cursor)
    assert not held.events and not held.losses
    assert held.cursor == old.cursor
    completed = decode(busy + raw(addition[2:]), SID, CWD, held.cursor)
    assert len(completed.events) == 2
    assert not completed.losses


def test_native_synthetic_assistant_is_metadata_but_same_real_reply_text_is_kept():
    items = records()
    items[7]["message"]["model"] = "<synthetic>"
    items[7]["message"]["content"] = [{"type": "text", "text": "RUNTIME-CONTEXT-DO-NOT-COPY"}]
    snapshot = decode(raw(items), SID, CWD)
    assert b"RUNTIME-CONTEXT" not in b"".join(encode_event(event) for event in snapshot.events)
    assert {loss.reason: loss.count for loss in snapshot.losses} == {"claude.synthetic_message": 1}
    items[7]["message"]["model"] = "fixture-model"
    items[7]["message"]["content"] = [{"type": "text", "text": "No response requested."}]
    actual = decode(raw(items), SID, CWD)
    assert actual.events[-1].content.text == "No response requested."
    assert not actual.losses


def test_invalid_native_path_text_fails_as_history_conflict():
    items = records()
    items[0]["cwd"] = "/work\0invalid"
    with pytest.raises(HistoryConflict):
        decode(raw(items), SID, CWD)


def test_observed_295_graph_accepts_legacy_prefix_and_fresh_mixed_version_append():
    initial = ROOT.read_bytes()
    old = decode(initial, SID, CWD)
    addition = append_turn(records())[-3:]
    for item in addition:
        if "version" in item:
            item["version"] = "2.1.295"
    current = decode(initial + raw(addition), SID, CWD, old.cursor)
    assert len(current.events) == 2 and not current.losses
    assert current.cursor.format_version == FORMAT
    all_current = records()
    for item in all_current:
        if "version" in item:
            item["version"] = "2.1.295"
    assert len(decode(raw(all_current), SID, CWD).events) == 9


def test_unverified_intermediate_version_and_old_codec_cursor_refuse():
    items = records()
    items[0]["version"] = "2.1.294"
    assert decode(raw(items), SID, CWD).events
    initial = ROOT.read_bytes()
    cursor = replace(decode(initial, SID, CWD).cursor, format_version="claude-2.1.209-graph-v1")
    with pytest.raises(HistoryConflict):
        decode(initial, SID, CWD, cursor)


def test_actual_295_fixture_preserves_only_two_messages_across_metadata_ancestry():
    fixture = ROOT.parents[1] / "claude-2.1.295/print.jsonl"
    manifest = json.loads(fixture.with_name("manifest.json").read_text())
    assert hashlib.sha256(fixture.read_bytes()).hexdigest() == manifest["fixture_sha256"]
    snapshot = decode(fixture.read_bytes(), "60000000-0000-4000-8000-000000000000", CWD)
    assert [event.content.text for event in snapshot.events] == [
        "TASK012_FIRST_SYNTHETIC_PROMPT",
        "TASK012_FIXED_REPLY",
    ]
    assert all(event.kind == EventKind.MESSAGE for event in snapshot.events)
    assert b"PRIVATE-RUNTIME-CONTEXT" not in b"".join(
        encode_event(event) for event in snapshot.events
    )
    assert snapshot.cursor.last_record_id != snapshot.cursor.branch_head
    assert not decode(
        fixture.read_bytes(), "60000000-0000-4000-8000-000000000000", CWD, snapshot.cursor
    ).events


@pytest.mark.parametrize("release", ["2.1.210", "99.0.0", None])
def test_changed_release_keeps_graph_schema_and_sealed_prefix(release):
    from git_harness.harnesses.claude.history import serialize

    items = records()
    for item in items:
        if "version" in item:
            item["version"] = release
    result = decode(raw(items), SID, CWD)
    assert result.events
    encoded, _ = serialize(result.events, SID, CWD, client_version=release)
    assert all(row["version"] == release for row in map(json.loads, encoded.splitlines()))
    items[0]["message"]["content"] = "changed prefix"
    with pytest.raises(HistoryConflict, match="prefix"):
        decode(raw(items), SID, CWD, result.cursor)


@pytest.mark.parametrize("clock", ["not-time", "2026-01-01T00:00:00", 0, None])
def test_unknown_native_clock_keeps_exact_content_identity_and_order(clock):
    items = records()
    before = decode(raw(items), SID, CWD)
    for item in items:
        item["timestamp"] = clock
    after = decode(raw(items), SID, CWD)
    assert after.events == tuple(replace(event, timestamp=None) for event in before.events)
    assert not decode(raw(items), SID, CWD, after.cursor).events
