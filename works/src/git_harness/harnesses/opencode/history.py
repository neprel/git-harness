"""Pinned 2.0.23 public transfer codec; never reads or writes the native database.

Adapted from session-migrate formats/opencode.py and opencode_v2.py at
fefb719088dc0157b16f071065daa30434a0b980, copyright (c) 2026 xhluca,
MIT; see THIRD_PARTY_NOTICES.md. Changes: typed portable subset, exact identity,
qualified inline tool identities, settled-prefix cursor, no private reasoning.
The cursor hashes canonical JSON message records, not bytes of an export file.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from ...errors import GitHarnessError
from ...history import (
    CompactionContent,
    EventKind,
    HistoryConflict,
    Image,
    LossCounter,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
    canonical_event_id,
    encode_event,
)

VERSION = "2.0.23"
FORMAT = "opencode-2.0.23-transfer-messages-v1"
_CONTROL = frozenset(
    {
        "idle",
        "agent-switched",
        "model-switched",
        "location-switched",
        "shell",
        "system",
        "synthetic",
        "skill",
    }
)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


def _constant(value):
    raise ValueError("non-finite number")


def _float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("non-finite number")
    return number


def _dump(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    )


def _load(raw):
    value = json.loads(
        raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_constant, parse_float=_float
    )
    _dump(value).encode("utf-8")
    return value


def native_id(value, prefix="ses"):
    if not isinstance(value, str) or not re.fullmatch(prefix + r"_[A-Za-z0-9]+", value):
        raise HistoryConflict("OpenCode native identity is invalid")
    return value


def _warn_fields(value, known, optional=(), *, operation="read_history"):
    for field in sorted(set(value) - set(known)):
        print(
            f"warning: OpenCode {operation}: additional native field {field!a:.80}", file=sys.stderr
        )
    for field in optional:
        if field not in value:
            print(
                f"warning: OpenCode {operation}: missing optional native field {field}",
                file=sys.stderr,
            )


def _clock(value):
    if type(value) is not int or value < 0:
        raise HistoryConflict("OpenCode time must be a nonnegative integer")
    try:
        return (
            datetime.fromtimestamp(value / 1000, UTC)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        )
    except (ValueError, OSError, OverflowError) as error:
        raise HistoryConflict("OpenCode timestamp is outside the supported range") from error


def _times(record):
    value = record.get("time")
    if value is None and "time" not in record:
        print("warning: OpenCode read_history: missing optional native field time", file=sys.stderr)
        return {}
    if not isinstance(value, dict):
        raise HistoryConflict("OpenCode record has invalid time")
    _warn_fields(
        value,
        {"created", "completed", "streamed", "ran", "updated", "idle", "viewed", "archived"},
        ("created",),
    )
    for key, item in value.items():
        if key in {
            "created",
            "completed",
            "streamed",
            "ran",
            "updated",
            "idle",
            "viewed",
            "archived",
        }:
            _clock(item)
    return value


def _same_cwd(value, cwd):
    return (
        isinstance(value, str)
        and "\0" not in value
        and Path(value).is_absolute()
        and Path(value).resolve() == cwd.resolve()
    )


def _ref(value):
    if not isinstance(value, dict) or not all(
        isinstance(value.get(k), str) and value[k] for k in ["id", "providerID"]
    ):
        raise HistoryConflict("OpenCode model reference is invalid")


def _image(mime, data, loss):
    if not isinstance(mime, str) or not isinstance(data, str):
        raise HistoryConflict("OpenCode file content is malformed")
    if mime not in {"image/png", "image/jpeg", "image/webp", "image/gif"}:
        loss("opencode.unsupported_file")
        return None
    return Image(mime, data)


def _file(block, loss):
    if not isinstance(block, dict):
        raise HistoryConflict("OpenCode tool file is malformed")
    uri, mime = block.get("uri"), block.get("mime")
    if not isinstance(uri, str) or not isinstance(mime, str):
        raise HistoryConflict("OpenCode tool file is malformed")
    prefix = "data:" + mime + ";base64,"
    if not uri.startswith(prefix):
        loss("opencode.external_or_unsupported_file")
        return None
    return _image(mime, uri[len(prefix) :], loss)


def _content(blocks, loss):
    if not isinstance(blocks, list) or not blocks:
        raise HistoryConflict("OpenCode completed tool has no result content")
    texts, images = [], []
    for block in blocks:
        if not isinstance(block, dict):
            raise HistoryConflict("OpenCode tool result block is malformed")
        if block.get("type") == "text" and isinstance(block.get("text"), str):
            texts.append(block["text"])
        elif block.get("type") == "file":
            image = _file(block, loss)
            if image is not None:
                images.append(image)
        else:
            raise HistoryConflict("OpenCode tool result block is unsupported")
    if len(texts) > 1 or (texts and images):
        loss("opencode.flattened_tool_content")
    return "\n".join(texts), tuple(images)


def _pending(record):
    kind = record["type"]
    if kind == "assistant":
        if "completed" not in _times(record):
            return True
        return any(
            isinstance(b, dict)
            and b.get("type") == "tool"
            and isinstance(b.get("state"), dict)
            and b["state"].get("status") in ("streaming", "running")
            for b in record.get("content", [])
        )
    return kind in {"compaction", "shell"} and record.get("status") == "running"


@dataclass(frozen=True)
class Snapshot:
    events: tuple[PortableEvent, ...]
    cursor: NativeCursor
    losses: tuple[LossCounter, ...]


def decode(
    raw: bytes,
    session_id: str,
    cwd: Path,
    *,
    native_version: str | None,
    cursor: NativeCursor | None = None,
) -> Snapshot:
    """Decode the required public transfer schema; release metadata is observational."""
    native_id(session_id)
    if not cwd.is_absolute():
        raise HistoryConflict("OpenCode launch directory is unsupported")
    try:
        bundle = _load(raw)
        if isinstance(bundle, dict):
            _warn_fields(bundle, {"info", "messages"})
        info, records = bundle["info"], bundle["messages"]
        if not isinstance(info, dict) or not isinstance(records, list):
            raise ValueError
        if (
            info.get("id") != session_id
            or not isinstance(info.get("location"), dict)
            or not _same_cwd(info["location"].get("directory"), cwd)
        ):
            raise ValueError
        _warn_fields(
            info,
            {
                "id",
                "projectID",
                "location",
                "time",
                "parentID",
                "fork",
                "revert",
                "title",
                "version",
                "slug",
            },
            ("projectID",),
        )
        if "projectID" in info and (
            not isinstance(info["projectID"], str) or not info["projectID"]
        ):
            raise ValueError
        times = _times(info)
        if "updated" not in times:
            print(
                "warning: OpenCode read_history: missing optional native field time.updated",
                file=sys.stderr,
            )
        if "updated" in times and "created" in times and times["updated"] < times["created"]:
            raise ValueError
        if any(info.get(k) is not None for k in ("parentID", "fork", "revert")):
            raise HistoryConflict("OpenCode branch or subagent history is not verified")
        seen = set()
        for record in records:
            if not isinstance(record, dict) or record.get("type") not in _CONTROL | {
                "user",
                "assistant",
                "compaction",
            }:
                raise ValueError
            key = native_id(record.get("id"), "msg")
            if key in seen:
                raise ValueError
            seen.add(key)
            _times(record)
            if record["type"] == "assistant" and not isinstance(record.get("content"), list):
                raise ValueError
            if record["type"] in {"system", "synthetic", "skill"} and not isinstance(
                record.get("text"), str
            ):
                raise ValueError
            if record["type"] == "idle" and record.get("outcome") not in {
                "succeeded",
                "failed",
                "interrupted",
            }:
                raise ValueError
    except (
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        UnicodeError,
        RecursionError,
        OSError,
        RuntimeError,
    ) as error:
        raise HistoryConflict(
            "OpenCode read_history requires valid native info.id/location.directory "
            "and messages envelopes"
        ) from error
    stable = next((i for i, record in enumerate(records) if _pending(record)), len(records))
    records = records[:stable]
    lines = tuple((_dump(record) + "\n").encode() for record in records)
    start = 0
    if cursor is not None:
        if (
            cursor.harness != "opencode"
            or cursor.session_id != session_id
            or cursor.format_version != FORMAT
            or type(cursor.record_count) is not int
            or cursor.record_count < 0
            or cursor.record_count > len(records)
            or type(cursor.byte_offset) is not int
            or cursor.byte_offset < 0
            or cursor.branch_head is not None
        ):
            raise HistoryConflict("OpenCode cursor identifies an unsupported prefix")
        prefix = b"".join(lines[: cursor.record_count])
        last = records[cursor.record_count - 1]["id"] if cursor.record_count else None
        if (
            len(prefix) != cursor.byte_offset
            or hashlib.sha256(prefix).hexdigest() != cursor.prefix_sha256
            or last != cursor.last_record_id
        ):
            raise HistoryConflict("OpenCode export prefix changed")
        start = cursor.record_count
    events, counts = [], Counter()

    record_clock = object()

    def emit(index, block, marker, kind, content, role, milliseconds=record_clock):
        record = records[index]
        provenance = Provenance("opencode", session_id, index, record["id"] + marker, block)
        event = PortableEvent(
            canonical_event_id(provenance),
            provenance,
            kind,
            content,
            role,
            _clock(value)
            if (
                value := (
                    record.get("time", {}).get("created")
                    if milliseconds is record_clock
                    else milliseconds
                )
            )
            is not None
            else None,
        )
        try:
            encode_event(event)
        except GitHarnessError as error:
            raise HistoryConflict("OpenCode selected portable content is invalid") from error
        events.append(event)

    for index in range(start, len(records)):
        record = records[index]
        _warn_fields(
            record,
            {
                "id",
                "type",
                "time",
                "text",
                "files",
                "content",
                "summary",
                "recent",
                "status",
                "outcome",
            },
        )

        def loss(reason, count=1):
            counts[reason] += count

        loss(
            "opencode.native_metadata",
            len(
                set(record)
                - {"id", "type", "time", "text", "files", "content", "summary", "recent", "status"}
            ),
        )
        kind = record["type"]
        if kind in _CONTROL:
            loss("opencode.native_context_record")
            continue
        if kind == "user":
            if not isinstance(record.get("text"), str) or not isinstance(
                record.get("files", []), list
            ):
                raise HistoryConflict("OpenCode read_history requires valid native user.text/files")
            images = []
            for attachment in record.get("files", []):
                if (
                    not isinstance(attachment, dict)
                    or not isinstance(attachment.get("source"), dict)
                    or attachment["source"].get("type") not in ("inline", "uri")
                ):
                    raise HistoryConflict("OpenCode user file source is invalid")
                if attachment["source"]["type"] == "uri" and not isinstance(
                    attachment["source"].get("uri"), str
                ):
                    raise HistoryConflict("OpenCode user file URI origin is malformed")
                image = _image(attachment.get("mime"), attachment.get("data"), loss)
                if image is not None:
                    images.append(image)
                if attachment["source"]["type"] == "uri":
                    loss("opencode.file_origin")
            if record["text"] or images:
                emit(
                    index,
                    0,
                    "",
                    EventKind.MESSAGE,
                    MessageContent(record["text"], tuple(images)),
                    Role.USER,
                )
            else:
                loss("opencode.empty_message")
        elif kind == "compaction":
            if record.get("status") == "failed":
                loss("opencode.failed_compaction")
                continue
            if (
                record.get("status") != "completed"
                or not isinstance(record.get("summary"), str)
                or not isinstance(record.get("recent"), str)
            ):
                raise HistoryConflict("OpenCode compaction summary is malformed")
            if record["recent"]:
                loss("opencode.unportable_compaction_recent")
            emit(index, 0, "", EventKind.COMPACTION, CompactionContent(record["summary"]), None)
        elif kind == "assistant":
            _ref(record.get("model"))
            if not isinstance(record.get("agent"), str) or not isinstance(
                record.get("content"), list
            ):
                raise HistoryConflict("OpenCode assistant message is malformed")
            for block_index, block in enumerate(record["content"]):
                if not isinstance(block, dict):
                    raise HistoryConflict("OpenCode assistant content is malformed")
                if block.get("type") in ("text", "reasoning"):
                    _warn_fields(block, {"type", "text", "state"})
                    if not isinstance(block.get("text"), str):
                        raise HistoryConflict("OpenCode assistant text is malformed")
                    if block["type"] == "reasoning":
                        loss("opencode.private_reasoning")
                    elif block["text"]:
                        emit(
                            index,
                            block_index,
                            "",
                            EventKind.MESSAGE,
                            MessageContent(block["text"]),
                            Role.ASSISTANT,
                        )
                    else:
                        loss("opencode.empty_message")
                    if "state" in block:
                        loss("opencode.private_provider_state")
                elif block.get("type") == "tool":
                    if not all(
                        isinstance(block.get(k), str) and block[k] for k in ("id", "name")
                    ) or not isinstance(block.get("state"), dict):
                        raise HistoryConflict("OpenCode tool identity or state is malformed")
                    state = block["state"]
                    if state.get("status") not in ("completed", "error") or not isinstance(
                        state.get("input"), dict
                    ):
                        raise HistoryConflict("OpenCode tool is not a completed pair")
                    _times(block)
                    identity = _dump([session_id, record["id"], block_index, block["id"]])
                    call_id = "opencode_" + hashlib.sha256(identity.encode()).hexdigest()
                    loss("opencode.qualified_tool_identity", 2)
                    if state["status"] == "error":
                        error = state.get("error")
                        if (
                            not isinstance(error, dict)
                            or not isinstance(error.get("message"), str)
                            or not isinstance(error.get("type"), str)
                        ):
                            raise HistoryConflict("OpenCode tool error is malformed")
                        text, images = (
                            _content(state["content"], loss)
                            if "content" in state
                            else (error["message"], ())
                        )
                    else:
                        text, images = _content(state.get("content"), loss)
                    emit(
                        index,
                        block_index,
                        "#call",
                        EventKind.TOOL_CALL,
                        ToolCallContent(call_id, block["name"], state["input"]),
                        Role.ASSISTANT,
                        block.get("time", {}).get("created"),
                    )
                    emit(
                        index,
                        block_index,
                        "#result",
                        EventKind.TOOL_RESULT,
                        ToolResultContent(call_id, text, images, state["status"] == "error"),
                        Role.TOOL,
                        block.get("time", {}).get("completed"),
                    )
                    loss(
                        "opencode.private_provider_state",
                        sum(k in block for k in ("providerState", "providerResultState")),
                    )
                else:
                    raise HistoryConflict("OpenCode assistant content type is unsupported")
    prefix = b"".join(lines)
    return Snapshot(
        tuple(events),
        NativeCursor(
            "opencode",
            session_id,
            FORMAT,
            len(lines),
            hashlib.sha256(prefix).hexdigest(),
            len(prefix),
            records[-1]["id"] if records else None,
        ),
        tuple(LossCounter(k, v) for k, v in sorted(counts.items()) if v),
    )


def serialize(
    events, session_id: str, cwd: Path, *, timestamp=None, provider_id="unknown", model_id="unknown"
):
    """Produce a fresh official import request body, never access native storage."""
    native_id(session_id)
    if not cwd.is_absolute() or not all(
        isinstance(value, str) and value.strip() and "\0" not in value
        for value in (provider_id, model_id)
    ):
        raise HistoryConflict("OpenCode launch/model identity is invalid")
    events = tuple(events)
    try:
        for event in events:
            encode_event(event)
    except GitHarnessError as error:
        raise HistoryConflict("OpenCode portable input cannot be validated") from error
    counts = Counter()
    fallback = timestamp or datetime.now(UTC).isoformat(timespec="milliseconds")

    def stamp(value):
        try:
            if not isinstance(value, str) or "T" not in value:
                raise ValueError
            clock = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if clock.tzinfo is None:
                raise ValueError
            result = int(clock.timestamp() * 1000)
            _clock(result)
            if clock.microsecond % 1000:
                counts["opencode.timestamp_millisecond_precision"] += 1
            return result
        except (ValueError, OverflowError) as error:
            raise HistoryConflict("OpenCode portable timestamp is invalid") from error

    fallback_ms = stamp(fallback)
    stamps = []
    for event in events:
        counts["opencode.added_timestamp"] += event.timestamp is None
        stamps.append(stamp(event.timestamp) if event.timestamp is not None else fallback_ms)
        if event.timestamp is not None and _clock(stamps[-1]) != event.timestamp:
            counts["opencode.timestamp_format_normalized"] += 1
    calls, results = {}, {}

    def scope(event):
        return event.provenance.harness, event.provenance.session_id, event.content.call_id

    for index, event in enumerate(events):
        if event.kind in {EventKind.TOOL_CALL, EventKind.TOOL_RESULT}:
            values = calls if event.kind == EventKind.TOOL_CALL else results
            key = scope(event)
            if key in values:
                raise HistoryConflict("OpenCode projection has duplicate tool identities")
            values[key] = index
    if set(calls) != set(results) or any(results[key] <= calls[key] for key in calls):
        raise HistoryConflict("OpenCode projection requires completed ordered tool pairs")
    duplicates = Counter(key[2] for key in calls)
    names = {
        key: key[2]
        if duplicates[key[2]] == 1 and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key[2])
        else "call_gh_" + hashlib.sha256(_dump(key).encode()).hexdigest()[:48]
        for key in calls
    }
    model = {"id": model_id, "providerID": provider_id}
    zeros = {"input": 0, "output": 0, "reasoning": 0, "cache": {"read": 0, "write": 0}}
    records = []
    # Upstream's monotone native ID timestamp field with fresh suffixes.
    last_encoded = -1

    def message(kind, milliseconds):
        nonlocal last_encoded
        encoded = max((milliseconds * 0x1000 + 1) & ((1 << 48) - 1), last_encoded + 1)
        if encoded >= 1 << 48:
            raise HistoryConflict("OpenCode native ID range is exhausted")
        last_encoded = encoded
        key = "msg_" + encoded.to_bytes(6, "big").hex() + uuid.uuid4().hex[:14]
        return {"id": key, "type": kind, "time": {"created": milliseconds}}

    def assistant(milliseconds, content, finish="stop"):
        result = message("assistant", milliseconds)
        result.update(
            agent="build", model=model, content=content, finish=finish, cost=0, tokens=zeros
        )
        result["time"]["completed"] = milliseconds
        return result

    def image(value):
        return {"data": value.data_base64, "mime": value.mime_type, "source": {"type": "inline"}}

    for index, event in enumerate(events):
        content = event.content
        milliseconds = stamps[index]
        if event.kind == EventKind.MESSAGE:
            if event.role == Role.USER:
                result = message("user", milliseconds)
                result["text"] = content.text
                if content.images:
                    result["files"] = [image(x) for x in content.images]
                records.append(result)
            elif event.role == Role.ASSISTANT:
                counts["opencode.assistant_images"] += len(content.images)
                if content.text:
                    records.append(
                        assistant(milliseconds, [{"type": "text", "text": content.text}])
                    )
                else:
                    counts["opencode.empty_message"] += 1
            else:
                counts["opencode.unsupported_message_role"] += 1
        elif event.kind == EventKind.TOOL_CALL:
            key = scope(event)
            result_event = events[results[key]]
            counts["opencode.normalized_tool_role"] += event.role != Role.ASSISTANT
            counts["opencode.normalized_tool_role"] += result_event.role != Role.TOOL
            output = result_event.content
            counts["opencode.renamed_tool_identity"] += 2 * (names[key] != content.call_id)
            # Export qualifies native tool IDs by the new session/message/block.
            # This also transforms IDs when the physical tool ID was preserved.
            counts["opencode.qualified_tool_identity"] += 2
            counts["opencode.inline_tool_result_reordered"] += results[key] != index + 1
            blocks = [{"type": "text", "text": output.text}] + [
                {
                    "type": "file",
                    "mime": x.mime_type,
                    "uri": "data:" + x.mime_type + ";base64," + x.data_base64,
                }
                for x in output.images
            ]
            state = {
                "status": "error" if output.is_error else "completed",
                "input": content.arguments,
                "content": blocks,
            }
            if output.is_error:
                state["error"] = {"type": "ToolError", "message": output.text}
            end = max(milliseconds, stamps[results[key]])
            counts["opencode.tool_time_adjusted"] += end != stamps[results[key]]
            block = {
                "type": "tool",
                "id": names[key],
                "name": content.name,
                "state": state,
                "time": {"created": milliseconds, "completed": end},
            }
            record = assistant(milliseconds, [block], "tool-calls")
            record["time"]["completed"] = end
            records.append(record)
        elif event.kind == EventKind.COMPACTION:
            counts["opencode.normalized_compaction_role"] += event.role is not None
            record = message("compaction", milliseconds)
            record.update(
                status="completed", reason="manual", model=model, summary=content.summary, recent=""
            )
            records.append(record)
    if not records:
        raise HistoryConflict("OpenCode projection has no supported replay content")
    clocks = [value for record in records for value in record["time"].values()]
    bundle = {
        "info": {
            "id": session_id,
            "projectID": "global",
            "title": "Imported session",
            "agent": "build",
            "location": {"directory": str(cwd.resolve())},
            "cost": 0,
            "tokens": zeros,
            "time": {"created": min(clocks), "updated": max(clocks)},
        },
        "messages": records,
    }
    return (_dump(bundle) + "\n").encode(), tuple(
        LossCounter(k, v) for k, v in sorted(counts.items()) if v
    )
