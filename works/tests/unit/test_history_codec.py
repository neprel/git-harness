"""Strict neutral history serialization; no native formats or transcript stores."""

import json
from dataclasses import replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.history import (
    CompactionContent,
    EventKind,
    Image,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
    canonical_event_id,
    decode_event,
    encode_event,
    event_from_record,
    event_record,
)

pytestmark = pytest.mark.unit


def message(text="世界\nidentical text", position=0):
    return PortableEvent(
        "input-id",
        Provenance("fake", "native-A", position),
        EventKind.MESSAGE,
        MessageContent(text),
        Role.USER,
        "2026-11-27T00:00:00Z",
    )


@pytest.mark.parametrize(
    "event",
    [
        message(),
        replace(message(), content=MessageContent("", (Image("image/png", "aW1hZ2U="),))),
        PortableEvent(
            "call",
            Provenance("fake", "native-A", 1),
            EventKind.TOOL_CALL,
            ToolCallContent("tool-1", "read", {"path": "file", "count": 2, "nested": [True, None]}),
            Role.ASSISTANT,
        ),
        PortableEvent(
            "result",
            Provenance("fake", "native-A", 2),
            EventKind.TOOL_RESULT,
            ToolResultContent("tool-1", "result", is_error=True),
            Role.TOOL,
        ),
        PortableEvent(
            "summary",
            Provenance("fake", "native-A", 3),
            EventKind.COMPACTION,
            CompactionContent("compatible summary"),
        ),
    ],
)
def test_codec_roundtrip_is_deterministic_utf8_lf(event):
    encoded = encode_event(event)
    assert encoded.endswith(b"\n") and b"\r\n" not in encoded and encoded.count(b"\n") == 1
    assert decode_event(encoded) == event
    assert encode_event(decode_event(encoded)) == encoded
    assert json.loads(encoded)["version"] == 1
    if "世界" in str(event):
        assert "世界".encode() in encoded and b"\\u4e16" not in encoded


def test_identity_is_source_based_and_repeated_text_is_distinct():
    first, second = message(position=0), message(position=1)
    assert first.content == second.content
    assert canonical_event_id(first.provenance) != canonical_event_id(second.provenance)
    assert canonical_event_id(first.provenance) == canonical_event_id(
        replace(first, content=MessageContent("different")).provenance
    )
    identified = replace(first.provenance, source_id="native-message-id")
    assert canonical_event_id(identified) == canonical_event_id(
        replace(identified, record_index=100)
    )
    assert canonical_event_id(replace(identified, block_index=0)) != canonical_event_id(
        replace(identified, block_index=1)
    )
    assert canonical_event_id(identified) != canonical_event_id(
        replace(identified, session_id="native-B")
    )


@pytest.mark.parametrize(
    "raw",
    [
        b"{}",
        b"{}\r\n",
        b"[]\n",
        b"{}\n\n",
        b'{"version":1,"version":1}\n',
        b'{"content":NaN}\n',
        b"\xff\n",
    ],
)
def test_malformed_jsonl_never_guesses(raw):
    with pytest.raises(GitHarnessError):
        decode_event(raw)


@pytest.mark.parametrize(
    "key,value",
    [
        ("version", 2),
        ("version", True),
        ("event_id", ""),
        ("kind", "thinking"),
        ("role", "system"),
        ("timestamp", "today"),
        ("timestamp", "2026-01-01T00:00:00"),
        ("private", {"secret": "never-store"}),
    ],
)
def test_reject_unsupported_fields_versions_roles_and_timestamps(key, value):
    record = event_record(message())
    record[key] = value
    with pytest.raises(GitHarnessError) as error:
        event_from_record(record)
    assert "never-store" not in str(error.value)


@pytest.mark.parametrize(
    "content",
    [
        {"text": "x", "images": [], "raw_native": {"secret": "not-store"}},
        {"text": 3, "images": []},
        {"text": "x", "images": {}},
        {"text": "\ud800", "images": []},
    ],
)
def test_invalid_content_has_no_raw_or_secret_diagnostics(content):
    record = event_record(message())
    record["content"] = content
    with pytest.raises(GitHarnessError) as error:
        event_from_record(record)
    assert "not-store" not in str(error.value)


@pytest.mark.parametrize(
    "image",
    [
        {"mime_type": "image/svg+xml", "data_base64": "YQ=="},
        {"mime_type": "image/png", "data_base64": "YR=="},
        {"mime_type": "image/png", "data_base64": "YQ==="},
        {"mime_type": "image/png", "data_base64": "YQ==\n"},
    ],
)
def test_image_mime_and_base64_are_validated(image):
    record = event_record(message())
    record["content"]["images"] = [image]
    with pytest.raises(GitHarnessError):
        event_from_record(record)


def test_non_json_tool_arguments_and_wrong_provenance_types_fail():
    event = PortableEvent(
        "call",
        Provenance("fake", "A", 0),
        EventKind.TOOL_CALL,
        ToolCallContent("id", "tool", {"nonfinite": float("inf")}),
        Role.ASSISTANT,
    )
    with pytest.raises(GitHarnessError):
        encode_event(event)
    with pytest.raises(GitHarnessError):
        encode_event(replace(event, content=ToolCallContent("id", "tool", {"tuple": (1, 2)})))
    with pytest.raises(GitHarnessError):
        encode_event(replace(message(), provenance=Provenance("fake", "A", True)))
