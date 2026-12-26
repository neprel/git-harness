"""Private pinned Pi v3 tree codec; requires an explicit caller-verified leaf.

Adapted from session-migrate formats/pi.py and jsonl.py at
fefb719088dc0157b16f071065daa30434a0b980, copyright (c) 2026 xhluca,
MIT; see THIRD_PARTY_NOTICES.md. Changes: typed portable subset, exact physical
prefix and selected lineage, completed tool pairs, no opaque/runtime context.
A live SessionManager can move its leaf without appending; never infer it here.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ...diagnostics import native_fields, warn_native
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

VERSION = "0.80.6"
FORMAT = "pi-0.80.6-v3-jsonl-tree-v1"
_CONTROLS = frozenset(
    {
        "model_change",
        "thinking_level_change",
        "branch_summary",
        "custom",
        "custom_message",
        "label",
        "session_info",
        "context_edit",
    }
)
_CONTEXT_ROLES = ("bashExecution", "custom", "branchSummary", "compactionSummary", "system")


def session_id(value):
    try:
        if not isinstance(value, str) or str(uuid.UUID(value)) != value:
            raise ValueError
    except (ValueError, AttributeError) as error:
        raise HistoryConflict("Pi native session ID must be a canonical UUID") from error
    return value


def _warn_fields(value, known, optional=(), *, operation="read_history"):
    native_fields("Pi", value, known, optional, operation=operation)


def _entry_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{8}", value):
        raise HistoryConflict("Pi native entry ID is invalid")
    return value


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def _constant(value):
    raise ValueError("nonfinite JSON value")


def _float(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("nonfinite JSON value")
    return result


def _dump(value):
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def _load(raw):
    value = json.loads(
        raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_constant, parse_float=_float
    )
    _dump(value).encode("utf-8")
    return value


def _time(value, *, strict=True):
    if not isinstance(value, str) or "T" not in value:
        if strict:
            raise HistoryConflict("Pi timestamp is invalid")
        return None
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if result.tzinfo is None:
            raise ValueError
        value.encode("utf-8")
        return result
    except (ValueError, UnicodeError) as error:
        if strict:
            raise HistoryConflict("Pi timestamp is invalid") from error
        return None


def _milliseconds(value, *, strict=True):
    if type(value) is not int or value < 0:
        if strict:
            raise HistoryConflict("Pi message timestamp must be a nonnegative integer")
        return None
    try:
        return (
            (datetime(1970, 1, 1, tzinfo=UTC) + timedelta(milliseconds=value))
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        )
    except (ValueError, OSError, OverflowError) as error:
        if strict:
            raise HistoryConflict("Pi message timestamp is outside the supported range") from error
        return None


def _text(value):
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise HistoryConflict("Pi native identifier text is invalid")
    try:
        value.encode("utf-8")
    except UnicodeError as error:
        raise HistoryConflict("Pi native identifier text is invalid") from error
    return value


def _arguments(value):
    # Pi parses JSON with JavaScript numbers. Preserve exact integer values
    # across both runtimes instead of silently rounding portable tool data.
    pending = [value]
    while pending:
        item = pending.pop()
        if type(item) is int and not -(2**53 - 1) <= item <= 2**53 - 1:
            raise HistoryConflict("Pi tool integer exceeds the lossless native JSON range")
        if isinstance(item, dict):
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)


def _system_context(message):
    """Native system instructions/tool declarations are omitted with a loss."""
    content = message.get("content")
    if not isinstance(content, str) and (
        not isinstance(content, list)
        or any(
            not isinstance(block, dict)
            or block.get("type") != "text"
            or not isinstance(block.get("text"), str)
            for block in content
        )
    ):
        raise HistoryConflict("Pi system context content is malformed")
    if "sections" in message and (
        not isinstance(message["sections"], dict)
        or any(
            value is not None and not isinstance(value, str)
            for value in message["sections"].values()
        )
    ):
        raise HistoryConflict("Pi system context sections are malformed")
    for name in ("toolsAdded", "toolsRemoved"):
        if name not in message:
            continue
        tools = message[name]
        if not isinstance(tools, list):
            raise HistoryConflict("Pi system context tools are malformed")
        for tool in tools:
            if not isinstance(tool, dict):
                raise HistoryConflict("Pi system context tools are malformed")
            _text(tool.get("name"))
            if name == "toolsAdded" and (
                not isinstance(tool.get("description"), str)
                or not isinstance(tool.get("parameters"), dict)
            ):
                raise HistoryConflict("Pi system context tool declaration is malformed")


def _content(value, loss):
    if isinstance(value, str):
        return value, ()
    if not isinstance(value, list):
        raise HistoryConflict("Pi message content is malformed")
    texts, images = [], []
    for block in value:
        if not isinstance(block, dict):
            raise HistoryConflict("Pi message block is malformed")
        if block.get("type") == "text" and isinstance(block.get("text"), str):
            _warn_fields(block, {"type", "text", "textSignature"})
            texts.append(block["text"])
            loss("pi.native_block_metadata", len(set(block) - {"type", "text"}))
        elif block.get("type") == "image":
            if not isinstance(block.get("mimeType"), str) or not isinstance(block.get("data"), str):
                raise HistoryConflict("Pi image content is malformed")
            if block["mimeType"] in {"image/png", "image/jpeg", "image/gif", "image/webp"}:
                images.append(Image(block["mimeType"], block["data"]))
                loss("pi.native_block_metadata", len(set(block) - {"type", "mimeType", "data"}))
            else:
                loss("pi.unsupported_image")
        else:
            raise HistoryConflict("Pi message block type is unsupported")
    if len(texts) > 1 or (texts and images):
        loss("pi.flattened_content")
    return "\n".join(texts), tuple(images)


@dataclass(frozen=True)
class Snapshot:
    events: tuple[PortableEvent, ...]
    cursor: NativeCursor
    losses: tuple[LossCounter, ...]


@dataclass(frozen=True)
class Serialized:
    data: bytes
    leaf_id: str
    losses: tuple[LossCounter, ...]


def _context_edit(entry, indexed):
    if "targetId" not in entry or "replacement" not in entry:
        raise HistoryConflict("Pi context edit requires targetId and replacement")
    try:
        target_id = _entry_id(entry["targetId"])
        _time(entry.get("timestamp"), strict=False)
    except HistoryConflict as error:
        raise HistoryConflict("Pi context edit target ID or timestamp is invalid") from error
    if entry["replacement"] is not None:
        raise HistoryConflict("Pi context edit semantic replacement is unsupported")
    target = indexed.get(target_id)
    if target is None:
        raise HistoryConflict("Pi context edit target must be an earlier tree entry")
    message = target.get("message")
    if (
        target["type"] != "message"
        or not isinstance(message, dict)
        or message.get("role") != "assistant"
        or message.get("stopReason") != "error"
        or message.get("content") != []
    ):
        raise HistoryConflict("Pi context edit target must be an empty assistant error")
    parent = entry["parentId"]
    while parent is not None and parent != target_id:
        parent = indexed[parent]["parentId"]
    if parent is None:
        raise HistoryConflict("Pi context edit target is outside its branch")


def _selected_edits(path, indexed):
    edits = [key for key in path if indexed[key]["type"] == "context_edit"]
    if not edits:
        return
    # Native model projection uses the newest compaction's kept suffix. Never
    # treat an edit of a discarded target as a supported selected-context edit.
    compaction = next((key for key in reversed(path) if indexed[key]["type"] == "compaction"), None)
    context = path
    if compaction is not None:
        position = path.index(compaction)
        kept = indexed[compaction].get("firstKeptEntryId")
        if kept not in path[: position + 1]:
            raise HistoryConflict("Pi compaction boundary is malformed")
        context = [compaction, *path[path.index(kept) : position], *path[position + 1 :]]
    for key in edits:
        if key in context and indexed[key]["targetId"] not in context:
            raise HistoryConflict("Pi context edit target is outside selected model context")


def decode(
    raw: bytes,
    native_session_id: str,
    cwd: Path,
    *,
    native_version: str | None,
    leaf_id: str | None,
    cursor: NativeCursor | None = None,
) -> Snapshot:
    """Use a verified live leaf or qualified cold-resume/import leaf, never file tail."""
    session_id(native_session_id)
    if not cwd.is_absolute():
        raise HistoryConflict("Pi native version or launch directory is unsupported")
    if leaf_id is not None:
        _entry_id(leaf_id)
    try:
        if len(raw) > 256 * 1024**2:
            raise ValueError
        lines = raw.splitlines(keepends=True)
        lines = lines if raw.endswith(b"\n") else lines[:-1]
        records = [_load(line) for line in lines]
        header = records[0]
        if isinstance(header, dict):
            for field in ("type", "version", "id", "cwd"):
                if field not in header:
                    raise HistoryConflict(f"Pi read_history requires native field session.{field}")
        if (
            not isinstance(header, dict)
            or header.get("type") != "session"
            or type(header.get("version")) is not int
            or header["version"] != 3
            or header.get("id") != native_session_id
            or not isinstance(header.get("cwd"), str)
            or "\0" in header["cwd"]
            or not Path(header["cwd"]).is_absolute()
            or Path(header["cwd"]).resolve() != cwd.resolve()
        ):
            raise ValueError
        _warn_fields(
            header, {"type", "version", "id", "cwd", "timestamp", "parentSession"}, ("timestamp",)
        )
        if header.get("timestamp") is not None:
            _time(header["timestamp"], strict=False)
        if header.get("parentSession") is not None:
            raise HistoryConflict("Pi cross-session parent history is not verified")
        indexed, positions = {}, {}
        for position, entry in enumerate(records[1:], 1):
            if not isinstance(entry, dict) or entry.get("type") not in _CONTROLS | {
                "message",
                "compaction",
            }:
                raise HistoryConflict("Pi native tree record type is unsupported")
            _warn_fields(
                entry,
                {
                    "type",
                    "id",
                    "parentId",
                    "timestamp",
                    "message",
                    "summary",
                    "tokensBefore",
                    "firstKeptEntryId",
                    "details",
                    "fromExtension",
                    "data",
                    "customType",
                    "display",
                    "provider",
                    "modelId",
                    "thinkingLevel",
                    "label",
                    "name",
                    "text",
                    "info",
                    "targetId",
                    "replacement",
                },
            )
            key = _entry_id(entry.get("id"))
            if key in indexed or "parentId" not in entry:
                if entry["type"] == "context_edit":
                    raise HistoryConflict("Pi context edit has a duplicate ID or missing parent")
                raise ValueError
            parent = entry["parentId"]
            if parent is not None and (not isinstance(parent, str) or parent not in indexed):
                if entry["type"] == "context_edit":
                    raise HistoryConflict("Pi context edit parent is unverified")
                raise ValueError
            if entry["type"] == "context_edit":
                _context_edit(entry, indexed)
            if "timestamp" not in entry:
                warn_native(
                    "Pi",
                    "read_history",
                    "timestamp",
                    "warning: Pi read_history: missing optional native field timestamp",
                )
            elif entry["timestamp"] is not None:
                _time(entry["timestamp"], strict=False)
            indexed[key], positions[key] = entry, position
        if leaf_id is not None and leaf_id not in indexed:
            raise ValueError
    except (
        ValueError,
        TypeError,
        AttributeError,
        KeyError,
        IndexError,
        UnicodeError,
        RecursionError,
        OSError,
        RuntimeError,
    ) as error:
        raise HistoryConflict("Pi v3 header or tree envelope is malformed") from error
    path = []
    current = leaf_id
    while current is not None:
        path.append(current)
        current = indexed[current]["parentId"]
    path.reverse()
    _selected_edits(path, indexed)
    previous_count = 0
    if cursor is not None:
        if (
            cursor.harness != "pi"
            or cursor.session_id != native_session_id
            or cursor.format_version != FORMAT
            or type(cursor.record_count) is not int
            or not 1 <= cursor.record_count <= len(records)
            or type(cursor.byte_offset) is not int
            or cursor.byte_offset < 0
        ):
            raise HistoryConflict("Pi cursor identifies an unsupported physical prefix")
        prefix = b"".join(lines[: cursor.record_count])
        if (
            len(prefix) != cursor.byte_offset
            or hashlib.sha256(prefix).hexdigest() != cursor.prefix_sha256
            or records[cursor.record_count - 1]["id"] != cursor.last_record_id
        ):
            raise HistoryConflict("Pi native physical prefix changed")
        if cursor.branch_head is not None:
            _entry_id(cursor.branch_head)
            if (
                cursor.branch_head not in path
                or positions[cursor.branch_head] >= cursor.record_count
            ):
                raise HistoryConflict("Pi selected branch diverged from the cursor")
        previous_count = cursor.record_count
    # Pair only the selected lineage. An unresolved call holds the whole origin
    # assistant and later tail; it cannot be archived as a completed tool.
    calls, results, qualified, open_calls = {}, {}, {}, {}
    pending = []
    for key in path:
        entry = indexed[key]
        if entry["type"] != "message":
            continue
        message = entry.get("message")
        if not isinstance(message, dict):
            raise HistoryConflict("Pi message is malformed")
        for field in ("role", "content"):
            if field not in message:
                raise HistoryConflict(f"Pi read_history requires native field message.{field}")
        role = message.get("role")
        if "timestamp" in message:
            _milliseconds(message["timestamp"], strict=False)
        if role == "assistant":
            if not isinstance(message.get("content"), list):
                raise HistoryConflict("Pi assistant content is malformed")
            reason = message.get("stopReason")
            if reason is None:
                pending.append(key)
            elif reason not in ("stop", "length", "toolUse", "error", "aborted"):
                raise HistoryConflict("Pi assistant completion is unsupported")
            for block_index, block in enumerate(message["content"]):
                if not isinstance(block, dict):
                    raise HistoryConflict("Pi assistant block is malformed")
                if block.get("type") == "toolCall":
                    identity = _text(block.get("id"))
                    if identity in open_calls or not isinstance(block.get("arguments"), dict):
                        raise HistoryConflict("Pi tool identity or arguments are ambiguous")
                    _text(block.get("name"))
                    _arguments(block["arguments"])
                    location = (key, block_index)
                    calls[location] = block
                    qualified[location] = (
                        "pi_"
                        + hashlib.sha256(
                            _dump([native_session_id, key, block_index, identity]).encode()
                        ).hexdigest()
                    )
                    open_calls[identity] = location
        elif role == "toolResult":
            identity = _text(message.get("toolCallId"))
            if identity not in open_calls:
                raise HistoryConflict("Pi selected tool result has no unmatched call")
            location = open_calls.pop(identity)
            if (
                message.get("toolName") != calls[location]["name"]
                or type(message.get("isError")) is not bool
            ):
                raise HistoryConflict("Pi tool result identity is malformed")
            if not isinstance(message.get("content"), list):
                raise HistoryConflict("Pi tool result content must be a block array")
            results[key] = location
        elif role == "system":
            _system_context(message)
        elif role != "user" and role not in _CONTEXT_ROLES:
            raise HistoryConflict("Pi message role is unsupported")
    pending.extend(location[0] for location in open_calls.values())
    pending_at = min((path.index(key) for key in pending), default=len(path))
    stable_path = path[:pending_at]
    cut = min((positions[key] for key in pending), default=len(records))
    stable_count = max(cut, previous_count)
    previous_head = cursor.branch_head if cursor else None
    if previous_head is not None and previous_head not in stable_path:
        raise HistoryConflict("Pi stable branch no longer contains the cursor")
    delta = stable_path[stable_path.index(previous_head) + 1 :] if previous_head else stable_path
    events, counts = [], Counter()

    def loss(reason, count=1):
        counts[reason] += count

    def emit(key, block_index, kind, content, role, timestamp):
        timestamp = timestamp if _time(timestamp, strict=False) is not None else None
        provenance = Provenance("pi", native_session_id, positions[key], key, block_index)
        event = PortableEvent(
            canonical_event_id(provenance), provenance, kind, content, role, timestamp
        )
        try:
            encode_event(event)
        except GitHarnessError as error:
            raise HistoryConflict("Pi selected portable content is invalid") from error
        events.append(event)

    for entry in records[max(previous_count, 1) : stable_count]:
        if entry["id"] not in path:
            loss("pi.inactive_branch_entry")
    for key in delta:
        entry = indexed[key]
        kind = entry["type"]
        if kind in _CONTROLS:
            loss(
                "pi.empty_error_context_edit"
                if kind == "context_edit"
                else "pi.native_context_entry"
            )
            continue
        if kind == "compaction":
            kept = entry.get("firstKeptEntryId")
            if (
                not isinstance(entry.get("summary"), str)
                or type(entry.get("tokensBefore")) is not int
                or entry["tokensBefore"] < 0
                or kept not in stable_path[: stable_path.index(key) + 1]
            ):
                raise HistoryConflict("Pi compaction boundary is malformed")
            emit(
                key,
                None,
                EventKind.COMPACTION,
                CompactionContent(entry["summary"]),
                None,
                entry.get("timestamp"),
            )
            loss("pi.compaction_boundary_metadata")
            continue
        message = entry["message"]
        role = message["role"]
        if role in _CONTEXT_ROLES:
            loss("pi.native_context_message")
            continue
        _warn_fields(
            message,
            {
                "role",
                "content",
                "timestamp",
                "toolCallId",
                "toolName",
                "isError",
                "stopReason",
                "model",
                "provider",
                "api",
                "usage",
                "errorMessage",
            },
            ("timestamp",),
        )
        stamp = (
            _milliseconds(message["timestamp"], strict=False)
            if "timestamp" in message else None
        )
        loss(
            "pi.native_metadata",
            len(
                set(message) - {"role", "content", "timestamp", "toolCallId", "toolName", "isError"}
            ),
        )
        if role == "user":
            text, images = _content(message.get("content"), loss)
            if text or images:
                emit(key, None, EventKind.MESSAGE, MessageContent(text, images), Role.USER, stamp)
            else:
                loss("pi.empty_message")
        elif role == "assistant":
            for field in ("api", "provider", "model"):
                _text(message.get(field))
            for block_index, block in enumerate(message["content"]):
                if block.get("type") == "thinking":
                    if not isinstance(block.get("thinking"), str):
                        raise HistoryConflict("Pi private reasoning block is malformed")
                    loss("pi.private_reasoning")
                elif block.get("type") == "text" and isinstance(block.get("text"), str):
                    _warn_fields(block, {"type", "text", "textSignature"})
                    loss("pi.native_block_metadata", len(set(block) - {"type", "text"}))
                    if block["text"]:
                        emit(
                            key,
                            block_index,
                            EventKind.MESSAGE,
                            MessageContent(block["text"]),
                            Role.ASSISTANT,
                            stamp,
                        )
                    else:
                        loss("pi.empty_message")
                elif block.get("type") == "toolCall":
                    call = calls[key, block_index]
                    loss(
                        "pi.native_block_metadata",
                        len(set(call) - {"type", "id", "name", "arguments"}),
                    )
                    emit(
                        key,
                        block_index,
                        EventKind.TOOL_CALL,
                        ToolCallContent(
                            qualified[key, block_index], call["name"], call["arguments"]
                        ),
                        Role.ASSISTANT,
                        stamp,
                    )
                    loss("pi.qualified_tool_identity")
                else:
                    raise HistoryConflict("Pi assistant content type is unsupported")
        else:
            location = results[key]
            text, images = _content(message.get("content"), loss)
            emit(
                key,
                None,
                EventKind.TOOL_RESULT,
                ToolResultContent(qualified[location], text, images, message["isError"]),
                Role.TOOL,
                stamp,
            )
            loss("pi.qualified_tool_identity")
    prefix = b"".join(lines[:stable_count])
    return Snapshot(
        tuple(events),
        NativeCursor(
            "pi",
            native_session_id,
            FORMAT,
            stable_count,
            hashlib.sha256(prefix).hexdigest(),
            len(prefix),
            records[stable_count - 1]["id"],
            stable_path[-1] if stable_path else None,
        ),
        tuple(LossCounter(k, v) for k, v in sorted(counts.items()) if v),
    )


def serialize(
    events,
    native_session_id: str,
    cwd: Path,
    *,
    timestamp=None,
    provider="unknown",
    model="unknown",
    api="openai-completions",
) -> Serialized:
    """Fresh linear native v3 projection; does not create/replace any native file."""
    session_id(native_session_id)
    if not cwd.is_absolute():
        raise HistoryConflict("Pi projection launch directory must be absolute")
    for value in (provider, model, api):
        _text(value)
    events = tuple(events)
    try:
        for event in events:
            encode_event(event)
    except GitHarnessError as error:
        raise HistoryConflict("Pi portable projection is invalid") from error
    if len({event.event_id for event in events}) != len(events):
        raise HistoryConflict("Pi projection contains duplicate canonical event IDs")
    counts = Counter()
    fallback = (
        timestamp
        if timestamp is not None
        else datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    )
    _time(fallback)
    stamps = []
    for event in events:
        value = event.timestamp or fallback
        clock = _time(value)
        delta = clock - datetime(1970, 1, 1, tzinfo=UTC)
        milliseconds = delta.days * 86400000 + delta.seconds * 1000 + delta.microseconds // 1000
        _milliseconds(milliseconds)
        counts["pi.added_timestamp"] += event.timestamp is None
        counts["pi.timestamp_millisecond_precision"] += bool(clock.microsecond % 1000)
        if (
            event.timestamp is not None
            and event.kind != EventKind.COMPACTION
            and not clock.microsecond % 1000
            and _milliseconds(milliseconds) != value
        ):
            counts["pi.timestamp_format_normalized"] += 1
        stamps.append((value, milliseconds))
    calls, results = {}, {}

    def scope(event):
        return event.provenance.harness, event.provenance.session_id, event.content.call_id

    for index, event in enumerate(events):
        if event.kind in (EventKind.TOOL_CALL, EventKind.TOOL_RESULT):
            mapping = calls if event.kind == EventKind.TOOL_CALL else results
            key = scope(event)
            if key in mapping:
                raise HistoryConflict("Pi projection tool identity is duplicated")
            mapping[key] = index
    if set(calls) != set(results) or any(results[key] <= calls[key] for key in calls):
        raise HistoryConflict("Pi projection requires ordered completed tool pairs")
    duplicated = Counter(key[2] for key in calls)
    # Reserve preserved native IDs before allocating any synthesized identity.
    # Otherwise a literal source ID can equal another scope's generated hash.
    native_calls = {
        key: key[2]
        for key in calls
        if duplicated[key[2]] == 1 and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key[2])
    }
    allocated = set(native_calls.values())
    for key in calls:
        if key in native_calls:
            continue
        base = "call_gh_" + hashlib.sha256(_dump(key).encode()).hexdigest()[:48]
        candidate = base
        suffix = 0
        while candidate in allocated:
            suffix += 1
            ending = "_" + str(suffix)
            candidate = base[: 64 - len(ending)] + ending
        native_calls[key] = candidate
        allocated.add(candidate)
    records = [
        {
            "type": "session",
            "version": 3,
            "id": native_session_id,
            "timestamp": fallback,
            "cwd": str(cwd.resolve()),
        }
    ]
    used = set()
    head = None

    def append(kind, values, stamp, entry_id=None):
        nonlocal head
        if entry_id is None:
            while (entry_id := uuid.uuid4().hex[:8]) in used:
                pass
        used.add(entry_id)
        records.append(
            {"type": kind, "id": entry_id, "parentId": head, "timestamp": stamp, **values}
        )
        head = entry_id

    def assistant(content, milliseconds, reason):
        counts["pi.added_model_usage_metadata"] += 1
        return {
            "role": "assistant",
            "content": content,
            "api": api,
            "provider": provider,
            "model": model,
            "usage": {
                "input": 0,
                "output": 0,
                "cacheRead": 0,
                "cacheWrite": 0,
                "totalTokens": 0,
                "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "total": 0},
            },
            "stopReason": reason,
            "timestamp": milliseconds,
        }

    def image(value):
        return {"type": "image", "mimeType": value.mime_type, "data": value.data_base64}

    for index, event in enumerate(events):
        content = event.content
        stamp, milliseconds = stamps[index]
        if event.kind == EventKind.MESSAGE:
            if event.role == Role.USER:
                blocks = [{"type": "text", "text": content.text}] + [
                    image(x) for x in content.images
                ]
                append(
                    "message",
                    {
                        "message": {
                            "role": "user",
                            "content": blocks if content.images else content.text,
                            "timestamp": milliseconds,
                        }
                    },
                    stamp,
                )
            elif event.role == Role.ASSISTANT:
                counts["pi.assistant_images"] += len(content.images)
                if content.text:
                    append(
                        "message",
                        {
                            "message": assistant(
                                [{"type": "text", "text": content.text}], milliseconds, "stop"
                            )
                        },
                        stamp,
                    )
                else:
                    counts["pi.empty_message"] += 1
            else:
                counts["pi.unsupported_message_role"] += 1
        elif event.kind == EventKind.TOOL_CALL:
            key = scope(event)
            _arguments(content.arguments)
            counts["pi.renamed_tool_identity"] += native_calls[key] != content.call_id
            counts["pi.normalized_tool_role"] += event.role != Role.ASSISTANT
            append(
                "message",
                {
                    "message": assistant(
                        [
                            {
                                "type": "toolCall",
                                "id": native_calls[key],
                                "name": content.name,
                                "arguments": content.arguments,
                            }
                        ],
                        milliseconds,
                        "toolUse",
                    )
                },
                stamp,
            )
        elif event.kind == EventKind.TOOL_RESULT:
            key = scope(event)
            call = events[calls[key]].content
            counts["pi.renamed_tool_identity"] += native_calls[key] != content.call_id
            counts["pi.normalized_tool_role"] += event.role != Role.TOOL
            blocks = [{"type": "text", "text": content.text}] + [image(x) for x in content.images]
            append(
                "message",
                {
                    "message": {
                        "role": "toolResult",
                        "toolCallId": native_calls[key],
                        "toolName": call.name,
                        "content": blocks,
                        "isError": content.is_error,
                        "timestamp": milliseconds,
                    }
                },
                stamp,
            )
        elif event.kind == EventKind.COMPACTION:
            while (key := uuid.uuid4().hex[:8]) in used:
                pass
            counts["pi.compaction_boundary_normalized"] += 1
            counts["pi.normalized_compaction_role"] += event.role is not None
            append(
                "compaction",
                {"summary": content.summary, "firstKeptEntryId": key, "tokensBefore": 0},
                stamp,
                key,
            )
    if head is None:
        raise HistoryConflict("Pi projection has no supported replay content")
    return Serialized(
        ("\n".join(_dump(record) for record in records) + "\n").encode(),
        head,
        tuple(LossCounter(k, v) for k, v in sorted(counts.items()) if v),
    )
