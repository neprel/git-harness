"""Pinned inline-media fields, independent Native wires and complete image checkpoints."""

import base64
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.antigravity import history, wire
from git_harness.history import (
    EventKind,
    HistoryConflict,
    Image,
    MessageContent,
    Role,
    ToolCallContent,
    ToolResultContent,
)
from tests.unit.test_antigravity_tools import SID, TIME, TRAJECTORY, call, event, fixture, planner


def media(data=b"image bytes", mime="image/png"):
    return wire.text_field(1, mime) + wire.bytes_field(2, data)


def legacy(data="eA==", mime="image/png"):
    return wire.text_field(1, data) + wire.text_field(2, mime)


def image(data=b"image bytes", mime="image/png"):
    return Image(mime, base64.b64encode(data).decode())


@pytest.mark.parametrize("legacy_format", [False, True])
def test_existing_image_structural_metadata_warns_without_value_output(legacy_format, capsys):
    payload = legacy() if legacy_format else media()
    field = 5 if legacy_format else 9
    source = fixture([(14, 3, wire.bytes_field(field, payload), None)])
    before = history.decode(source, SID)
    capsys.readouterr()
    changed = fixture(
        [
            (
                14,
                3,
                wire.bytes_field(field, payload + wire.text_field(255, "PRIVATE_NATIVE_VALUE")),
                None,
            )
        ]
    )
    after = history.decode(changed, SID)
    assert after.events == before.events and history.decode(changed, SID, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(changed, SID, before.cursor)
    captured = capsys.readouterr()
    assert not captured.out and "255" in captured.err and "Antigravity read_history" in captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


def test_user_and_assistant_image_only_rows_preserve_bytes_mime_order_and_prefix():
    first = (
        14,
        3,
        wire.bytes_field(9, media()) + wire.bytes_field(9, media(b"gif", "image/gif")),
        None,
    )
    second = (15, 3, wire.bytes_field(20, media(b"jpeg", "image/jpeg")), None)
    prefix = history.decode(fixture([first]), SID)
    assert prefix.events[-1].content == MessageContent("", (image(), image(b"gif", "image/gif")))
    full = fixture([first, second])
    result = history.decode(full, SID, prefix.cursor)
    assert len(result.events) == 1 and result.events[0].role is Role.ASSISTANT
    assert result.events[0].content == MessageContent("", (image(b"jpeg", "image/jpeg"),))
    assert result.cursor.record_count == 3
    assert history.decode(full, SID, result.cursor).events == ()
    assert not any(x.reason == "antigravity.missing_message_text" for x in result.losses)
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(
            full,
            SID,
            replace(prefix.cursor, format_version="antigravity-1.5.20-sqlite-step-prefix-v4"),
        )


def test_legacy_user_image_normalizes_base64_and_counts_caption_and_uri_without_flattening():
    payload = legacy("\reA==\n") + wire.text_field(3, "PRIVATE CAPTION")
    payload += wire.text_field(4, "https://must-not-fetch.invalid/image")
    snapshot = history.decode(fixture([(14, 3, wire.bytes_field(5, payload), None)]), SID)
    assert snapshot.events[-1].content == MessageContent("", (image(b"x"),))
    counts = {v.reason: v.count for v in snapshot.losses}
    assert counts["antigravity.normalized_image_base64"] == 1
    assert counts["antigravity.omitted_image_fields"] == 2
    assert "PRIVATE CAPTION" not in repr(snapshot)
    assert "must-not-fetch" not in repr(snapshot)


def test_linked_generic_error_and_mcp_results_preserve_supported_media():
    a, b = call("A"), call("B")
    generic = wire.text_field(1, "failed") + wire.bytes_field(4, media())
    mcp = (
        wire.bytes_field(2, b)
        + wire.text_field(3, "mcp result")
        + wire.bytes_field(5, legacy())
        + wire.bytes_field(6, media(b"webp", "image/webp"))
    )
    snapshot = history.decode(
        fixture(
            [
                planner(a, b),
                (132, 7, wire.bytes_field(2, generic), a),
                (38, 3, mcp, b),
            ]
        ),
        SID,
    )
    assert snapshot.events[-2].content == ToolResultContent("A", "failed", (image(),), True)
    assert snapshot.events[-1].content == ToolResultContent(
        "B", "mcp result", (image(b"x"), image(b"webp", "image/webp"))
    )
    assert not any(
        x.reason in ("antigravity.omitted_tool_fields", "antigravity.omitted_images")
        for x in snapshot.losses
    )


def test_planner_image_and_pending_call_wait_for_the_same_complete_pair_prefix():
    linked = call("A")
    planned = (15, 3, wire.bytes_field(20, media()) + wire.bytes_field(7, linked), None)
    pending = history.decode(fixture([planned]), SID)
    assert pending.cursor.record_count == 1 and len(pending.events) == 1
    result = wire.bytes_field(2, wire.text_field(1, "result") + wire.bytes_field(4, media()))
    full = history.decode(fixture([planned, (132, 3, result, linked)]), SID, pending.cursor)
    assert [x.kind for x in full.events] == [
        EventKind.MESSAGE,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
    ]
    assert full.events[0].content.images == full.events[-1].content.images == (image(),)


def test_writer_roundtrip_preserves_message_and_error_result_images_without_mutating_source():
    pictures = (image(), image(b"jpeg", "image/jpeg"))
    source = (
        event(EventKind.MESSAGE, MessageContent("user", pictures), Role.USER),
        event(EventKind.MESSAGE, MessageContent("", pictures[::-1]), Role.ASSISTANT, 1),
        event(EventKind.TOOL_CALL, ToolCallContent("A", "read", {}), Role.ASSISTANT, 2),
        event(
            EventKind.TOOL_RESULT, ToolResultContent("A", "failed", pictures, True), Role.TOOL, 3
        ),
    )
    raw, losses = history.serialize_candidate(source, SID, TRAJECTORY, Path("/generated"), TIME)
    read = history.decode(raw, SID)
    assert {v.reason: v.count for v in losses} == {
        "antigravity.default_assistant_image_context_omitted": 2
    }
    assert [e.content for e in read.events] == [e.content for e in source]
    assert read.events[2].content.call_id == read.events[3].content.call_id == "A"
    assert source[0].content.images is pictures and source[-1].content.is_error


@pytest.mark.parametrize(
    "payload",
    [
        wire.bytes_field(
            9, wire.text_field(1, "image/png") + wire.text_field(5, "https://no-fetch.invalid")
        ),
        wire.bytes_field(
            9, wire.text_field(1, "image/png") + wire.bytes_field(3, b"opaque blobref")
        ),
    ],
)
def test_references_are_explicit_omissions_not_inline_image_content(payload):
    snapshot = history.decode(fixture([(14, 3, payload, None)]), SID)
    assert len(snapshot.events) == 1
    assert any(
        x.reason == "antigravity.image_without_inline_data" and x.count == 1
        for x in snapshot.losses
    )
    assert not any(x.reason == "antigravity.missing_message_text" for x in snapshot.losses)


def test_unsupported_mime_and_media_metadata_are_counted_without_private_content():
    payload = media(b"PRIVATE PDF CONTENT", "application/pdf") + wire.text_field(
        4, "PRIVATE DESCRIPTION"
    )
    snapshot = history.decode(fixture([(14, 3, wire.bytes_field(9, payload), None)]), SID)
    assert len(snapshot.events) == 1 and "PRIVATE" not in repr(snapshot)
    counts = {x.reason: x.count for x in snapshot.losses}
    assert counts["antigravity.unsupported_image_mime"] == 1
    assert counts["antigravity.omitted_image_fields"] == 1


@pytest.mark.parametrize(
    "payload",
    [
        wire.integer_field(9, 1),
        wire.bytes_field(9, media() + wire.bytes_field(3, b"conflicting blobref")),
        wire.bytes_field(9, media() + wire.bytes_field(2, b"duplicate")),
        wire.bytes_field(9, media() + wire.text_field(1, "image/png")),
        wire.bytes_field(9, wire.bytes_field(1, b"\xff") + wire.bytes_field(2, b"data")),
        wire.bytes_field(9, media(b"")),
        wire.bytes_field(5, legacy("not valid base64")),
        wire.bytes_field(5, legacy("")),
    ],
)
def test_malformed_inline_images_and_data_oneof_conflicts_refuse_checkpoint(payload):
    with pytest.raises(HistoryConflict):
        history.decode(fixture([(14, 3, payload, None)]), SID)


def test_inline_data_and_independent_uri_metadata_are_not_a_data_oneof_conflict():
    payload = media() + wire.text_field(5, "https://metadata-only.invalid/image")
    snapshot = history.decode(fixture([(14, 3, wire.bytes_field(9, payload), None)]), SID)
    assert snapshot.events[-1].content == MessageContent("", (image(),))
    assert any(
        x.reason == "antigravity.omitted_image_fields" and x.count == 1 for x in snapshot.losses
    )
    assert "metadata-only.invalid" not in repr(snapshot)
