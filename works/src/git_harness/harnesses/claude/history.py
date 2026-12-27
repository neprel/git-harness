"""Claude UUID-graph reader and verified 2.1.209 interchange writer.

Adapted from session-migrate formats/claude.py at
fefb719088dc0157b16f071065daa30434a0b980, copyright (c) 2026 xhluca,
MIT; see THIRD_PARTY_NOTICES.md. Changes: typed portable subset, exact source
identity, complete tool pairs, strict physical-prefix and active-branch cursors,
and content-free omission accounting. No private reasoning or native config.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from ...diagnostics import native_fields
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

VERSION = "2.1.209"
READ_VERSIONS = frozenset({"2.1.209", "2.1.295", "2.1.358"})
FORMAT = "claude-2.1.209+2.1.295+2.1.358-graph-v4"
_CHANNEL_FORMAT = "claude-2.1.209+2.1.295-graph-v3"
_PREVIOUS_FORMAT = "claude-2.1.209+2.1.295-graph-v2"


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate native field")
        result[key] = value
    return result


def _constant(value):
    raise ValueError("non-finite native number")


def _float(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("non-finite native number")
    return result


def _json(raw):
    return json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant, parse_float=_float)


def _dump(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def release(value):
    return value if isinstance(value, str) and value and "\0" not in value else None


def _warn_fields(value, known, optional=(), *, operation="read_history"):
    native_fields("Claude", value, known, optional, operation=operation)


def _channel_user(record):
    """Observed 2.1.295 channel input, not a general promotion of Native metadata.

    Keep the exact literal envelope as user content. Normal branch, provenance
    and partial-prefix rules still decide whether this record is selected.
    """
    message = record.get("message")
    if (
        record.get("type") != "user"
        or record.get("isMeta") is not True
        or any(
            record.get(flag) is True
            for flag in ("isSidechain", "isCompactSummary", "isVisibleInTranscriptOnly")
        )
        or not isinstance(message, dict)
        or message.get("role") != "user"
        or not isinstance(message.get("content"), str)
    ):
        return False
    text = message["content"]
    prefix, suffix = '<channel source="git-harness">\n', "\n</channel>"
    return (
        text.startswith(prefix)
        and text.endswith(suffix)
        and bool(text[len(prefix) : -len(suffix)].strip())
    )


def _inbox_user(record):
    """Persisted Native peer input, not permission or current-process authority."""
    message, origin = record.get("message"), record.get("origin")
    return (
        record.get("type") == "user"
        and record.get("isMeta") is True
        and not any(
            record.get(flag) is True
            for flag in ("isSidechain", "isCompactSummary", "isVisibleInTranscriptOnly")
        )
        and isinstance(message, dict)
        and message.get("role") == "user"
        and isinstance(message.get("content"), str)
        and bool(message["content"].strip())
        and isinstance(origin, dict)
        and origin.get("kind") == "peer"
        and isinstance(origin.get("from"), str)
        and bool(origin["from"].strip())
        and "\0" not in origin["from"]
        and type(origin.get("verifiedPeerPid")) is int
        and origin["verifiedPeerPid"] > 0
        and isinstance(origin.get("verifiedPeerProcStart"), str)
        and bool(origin["verifiedPeerProcStart"].strip())
        and "\0" not in origin["verifiedPeerProcStart"]
        and record.get("turnOrigin") == "peer"
        and record.get("promptSource") == "system"
    )


def _external_user(record, inbox=True):
    return _channel_user(record) or (inbox and _inbox_user(record))


def _conversation(record, legacy=False, inbox=True):
    return record.get("type") in {"user", "assistant"} and (
        record.get("isMeta") is not True or (not legacy and _external_user(record, inbox))
    )


def cursor_lineage(previous, current):
    """The owning format relation; exact-prefix qualification occurs in decode."""
    return (
        previous.harness == current.harness == "claude"
        and previous.session_id == current.session_id
        and previous.format_version == _CHANNEL_FORMAT
        and current.format_version == FORMAT
        and current.record_count > previous.record_count
        and type(previous.byte_offset) is int
        and type(current.byte_offset) is int
        and current.byte_offset > previous.byte_offset
    )


def session_id(value):
    try:
        if not isinstance(value, str) or str(uuid.UUID(value)) != value:
            raise ValueError
    except (ValueError, AttributeError) as error:
        raise HistoryConflict("Claude history has invalid native identity") from error
    return value


def project_directory_name(cwd: Path):
    if not cwd.is_absolute():
        raise HistoryConflict("Claude launch directory must be absolute")
    return re.sub(r"[^A-Za-z0-9]", "-", str(cwd.resolve())) or "-"


def _same_cwd(value, expected):
    try:
        return (
            isinstance(value, str)
            and "\0" not in value
            and Path(value).is_absolute()
            and Path(value).resolve() == expected.resolve()
        )
    except (OSError, ValueError, RuntimeError):
        return False


def _timestamp(value, *, strict=True):
    if value is None:
        return None
    try:
        if not isinstance(value, str) or "T" not in value:
            raise ValueError
        if datetime.fromisoformat(value.replace("Z", "+00:00")).tzinfo is None:
            raise ValueError
    except ValueError as error:
        if strict:
            raise HistoryConflict("Claude history has invalid timestamp") from error
        return None
    return value


def _image(source, losses, index):
    if (
        not isinstance(source, dict)
        or source.get("type") != "base64"
        or source.get("media_type") not in {"image/png", "image/jpeg", "image/webp", "image/gif"}
        or not isinstance(source.get("data"), str)
    ):
        losses.append((index, "claude.unsupported_image", 1))
        return None
    return Image(source["media_type"], source["data"])


@dataclass(frozen=True)
class Snapshot:
    events: tuple[PortableEvent, ...]
    cursor: NativeCursor
    losses: tuple[LossCounter, ...]


@dataclass(frozen=True)
class _Decoded:
    events: tuple[PortableEvent, ...]
    lines: tuple[bytes, ...]
    graph: tuple[str, ...]
    last_record: str | None
    omissions: tuple[tuple[int, str, int], ...]


def _turn_metadata(record, native_id, cwd):
    return (
        record.get("type") == "system"
        and record.get("subtype") == "turn_duration"
        and record.get("sessionId") == native_id
        and _same_cwd(record.get("cwd"), cwd)
        and not any(
            record.get(flag) is True
            for flag in ("isMeta", "isSidechain", "isCompactSummary", "isVisibleInTranscriptOnly")
        )
    )


def _channel_continuation(records, by_uuid, candidates, anchor, marker, native_id, cwd, inbox):
    """A preceding bookmark does not veto a completed supported external turn."""
    paths = []
    for candidate in candidates:
        path, seen, key = [], set(), candidate
        while key in by_uuid and key not in seen:
            if key == anchor:
                path.reverse()
                if path and all(by_uuid[node] > marker for node in path):
                    paths.append(path)
                break
            seen.add(key)
            record = records[by_uuid[key]]
            if record.get("isSidechain") is True:
                break
            path.append(key)
            key = record.get("parentUuid")
            if key is None and record.get("subtype") == "compact_boundary":
                key = record.get("logicalParentUuid")
    if not any(
        any(_external_user(records[by_uuid[node]], inbox) for node in path) for path in paths
    ):
        return ()
    longest = max(paths, key=len)
    if any(path != longest[: len(path)] for path in paths):
        raise HistoryConflict("Claude Channel continuation has competing branches")
    if any(records[by_uuid[node]].get("subtype") == "compact_boundary" for node in longest):
        raise HistoryConflict("Claude Channel continuation crosses a compaction boundary")
    if not _external_user(records[by_uuid[longest[0]]], inbox):
        return ()
    previous = by_uuid[anchor]
    completed = None
    for position, node in enumerate(longest):
        index = by_uuid[node]
        record = records[index]
        if index <= previous:
            raise HistoryConflict("Claude Channel continuation has reordered parents")
        previous = index
        if (
            record.get("isCompactSummary") is True
            or record.get("isVisibleInTranscriptOnly") is True
            or record.get("type") not in {"user", "assistant", "attachment", "system"}
            or record.get("type") == "system"
            and not _turn_metadata(record, native_id, cwd)
            or record.get("type") == "user"
            and not _conversation(record)
        ):
            raise HistoryConflict("Claude Channel continuation has unsupported ancestry")
        if record.get("type") == "user" and not _external_user(record, inbox):
            blocks = record["message"].get("content")
            if not (
                isinstance(blocks, list)
                and blocks
                and all(
                    isinstance(block, dict) and block.get("type") == "tool_result"
                    for block in blocks
                )
            ):
                break  # Ordinary USER turns still need their existing selection.
        if (
            record.get("type") == "assistant"
            and _conversation(record)
            and record["message"].get("stop_reason") == "end_turn"
            and record["message"].get("model") != "<synthetic>"
        ):
            completed = position
    if completed is None:
        return ()
    path = longest[: completed + 1]
    # Native's turn-duration child is a known terminal metadata node, not a
    # second completion claim. Retaining it avoids reclassifying it on resume.
    terminal = [
        node
        for node, index in by_uuid.items()
        if records[index].get("parentUuid") == path[-1]
        and records[index].get("type") == "system"
        and records[index].get("subtype") == "turn_duration"
        and records[index].get("isSidechain") is not True
    ]
    if len(terminal) > 1:
        raise HistoryConflict("Claude Channel continuation has ambiguous terminal metadata")
    if terminal:
        record = records[by_uuid[terminal[0]]]
        if by_uuid[terminal[0]] <= by_uuid[path[-1]] or not _turn_metadata(record, native_id, cwd):
            raise HistoryConflict("Claude Channel terminal metadata is unverified")
        path.append(terminal[0])
    return tuple(path)


def _all(raw, native_id, cwd, *, legacy=False, inbox=True):
    if not raw:
        return _Decoded((), (), (), None, ())
    if not raw.endswith(b"\n"):
        raise HistoryConflict("Claude history has an incomplete physical record")
    lines = raw.splitlines(keepends=True)
    try:
        records = [_json(line.decode("utf-8")) for line in lines]
    except (ValueError, UnicodeError, RecursionError) as error:
        raise HistoryConflict("Claude history contains malformed JSON") from error
    if any(not isinstance(record, dict) for record in records):
        raise HistoryConflict("Claude history has invalid envelopes")
    by_uuid = {}
    candidates = []
    last_record = None
    for index, record in enumerate(records):
        for field in ("isMeta", "isSidechain", "isCompactSummary", "isVisibleInTranscriptOnly"):
            if field in record and type(record[field]) is not bool:
                raise HistoryConflict("Claude history has malformed conversation flags")
        if "sessionId" in record and record["sessionId"] != native_id:
            raise HistoryConflict("Claude history contains another session")
        conversation = record.get("type") in {"user", "assistant", "attachment"} or (
            record.get("type") == "system" and record.get("subtype") == "compact_boundary"
        )
        if conversation and (
            record.get("sessionId") != native_id or not _same_cwd(record.get("cwd"), cwd)
        ):
            raise HistoryConflict(
                "Claude read_history requires matching native fields sessionId and cwd"
            )
        if "uuid" in record:
            key = session_id(record["uuid"])
            if key in by_uuid:
                raise HistoryConflict("Claude history reuses a record UUID")
            by_uuid[key] = index
            last_record = key
        if _conversation(record, legacy, inbox):
            if record.get("isSidechain") is True:
                continue
            if not isinstance(record.get("message"), dict) or "uuid" not in record:
                raise HistoryConflict("Claude conversation record is malformed")
            candidates.append(record["uuid"])
    if not candidates:
        raise HistoryConflict("Claude history has no supported root conversation")
    marker, leaf = next(
        (
            (index, record.get("leafUuid"))
            for index, record in reversed(list(enumerate(records)))
            if record.get("type") == "last-prompt" and record.get("leafUuid")
        ),
        (None, candidates[-1]),
    )
    path = []
    seen = set()
    key = session_id(leaf)
    while key:
        if key in seen or key not in by_uuid:
            raise HistoryConflict("Claude active graph has a cycle or missing parent")
        seen.add(key)
        record = records[by_uuid[key]]
        if record.get("isSidechain") is True:
            raise HistoryConflict("Claude active graph selects a subagent")
        path.append(key)
        parent = record.get("parentUuid")
        if (
            parent is None
            and record.get("type") == "system"
            and record.get("subtype") == "compact_boundary"
        ):
            parent = record.get("logicalParentUuid")
        key = session_id(parent) if parent is not None else None
    path.reverse()
    if marker is not None and not legacy:
        continuation = _channel_continuation(
            records, by_uuid, candidates, path[-1], marker, native_id, cwd, inbox
        )
        path.extend(continuation)
        seen.update(continuation)
    # Any still-pending descendant remains outside the stable physical prefix.
    # Never account it as lost or choose a branch by deduplicating/comparing text.
    deferred = []
    for candidate in candidates:
        if candidate in seen:
            continue
        ancestor = candidate
        visited = set()
        while ancestor in by_uuid and ancestor not in visited:
            visited.add(ancestor)
            if ancestor == path[-1]:
                deferred.append(by_uuid[candidate])
                break
            node = records[by_uuid[ancestor]]
            ancestor = node.get("parentUuid")
    if deferred:
        boundary = min(deferred)
        if boundary <= max(by_uuid[node] for node in path):
            raise HistoryConflict("Claude pending branch has no stable physical prefix")
        stable = _all(b"".join(lines[:boundary]), native_id, cwd, legacy=legacy, inbox=inbox)
        if stable.graph != tuple(path):
            raise HistoryConflict("Claude branch selection is not durable in the stable prefix")
        return stable
    events = []
    omissions = []
    pending = {}
    calls = set()

    def loss(index, reason, count=1):
        omissions.append((index, reason, count))

    def emit(index, block, kind, content, role=None):
        record = records[index]
        provenance = Provenance("claude", native_id, index, record["uuid"], block)
        event = PortableEvent(
            canonical_event_id(provenance),
            provenance,
            kind,
            content,
            role,
            _timestamp(record.get("timestamp"), strict=False),
        )
        try:
            encode_event(event)
        except GitHarnessError as error:
            raise HistoryConflict("Claude portable content cannot be validated") from error
        events.append(event)

    for key in path:
        index = by_uuid[key]
        record = records[index]
        if record.get("type") == "system" and record.get("subtype") == "compact_boundary":
            metadata = record.get("compactMetadata", {})
            if not isinstance(metadata, dict):
                raise HistoryConflict("Claude compaction metadata is malformed")
            if metadata.get("preservedSegment"):
                raise HistoryConflict("Claude preserved-segment compaction is not supported")
            continue
        if not _conversation(record, legacy, inbox):
            loss(index, "claude.native_metadata")
            continue
        _warn_fields(
            record,
            {
                "type",
                "uuid",
                "parentUuid",
                "sessionId",
                "cwd",
                "timestamp",
                "message",
                "version",
                "isMeta",
                "isSidechain",
                "isCompactSummary",
                "isVisibleInTranscriptOnly",
                "userType",
                "requestId",
                "slug",
                "gitBranch",
                "permissionMode",
                "toolUseResult",
                "sourceToolAssistantUUID",
                "isApiErrorMessage",
                "isSnapshot",
                "agentId",
            },
            ("timestamp",),
        )
        message = record["message"]
        _warn_fields(
            message,
            {"role", "content", "model", "id", "type", "stop_reason", "stop_sequence", "usage"},
        )
        if record.get("type") == "assistant" and message.get("model") == "<synthetic>":
            loss(index, "claude.synthetic_message")
            continue
        if message.get("role") != record["type"]:
            raise HistoryConflict("Claude message role contradicts its envelope")
        role = Role.USER if record["type"] == "user" else Role.ASSISTANT
        content = message.get("content")
        if record.get("isCompactSummary") is True:
            parent = (
                records[by_uuid[record["parentUuid"]]]
                if record.get("parentUuid") in by_uuid
                else {}
            )
            if (
                parent.get("type") != "system"
                or parent.get("subtype") != "compact_boundary"
                or not isinstance(content, str)
            ):
                raise HistoryConflict("Claude compaction summary has no compatible boundary")
            emit(index, None, EventKind.COMPACTION, CompactionContent(content))
            continue
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        if not isinstance(blocks, list):
            raise HistoryConflict("Claude message content is malformed")
        for block_index, block in enumerate(blocks):
            if not isinstance(block, dict):
                raise HistoryConflict("Claude message block is malformed")
            _warn_fields(
                block,
                {
                    "type",
                    "text",
                    "source",
                    "id",
                    "name",
                    "input",
                    "tool_use_id",
                    "content",
                    "is_error",
                    "thinking",
                    "signature",
                    "data",
                },
            )
            kind = block.get("type")
            if kind == "text":
                emit(index, block_index, EventKind.MESSAGE, MessageContent(block.get("text")), role)
            elif kind == "image" and role == Role.USER:
                image = _image(block.get("source"), omissions, index)
                if image is not None:
                    emit(index, block_index, EventKind.MESSAGE, MessageContent("", (image,)), role)
            elif kind == "tool_use" and role == Role.ASSISTANT:
                call = block.get("id")
                if not isinstance(call, str) or not call or call in calls:
                    raise HistoryConflict("Claude tool identity is missing or reused")
                calls.add(call)
                pending[call] = index
                emit(
                    index,
                    block_index,
                    EventKind.TOOL_CALL,
                    ToolCallContent(call, block.get("name"), block.get("input")),
                    role,
                )
            elif kind == "tool_result" and role == Role.USER:
                call = block.get("tool_use_id")
                if not isinstance(call, str) or call not in pending:
                    raise HistoryConflict("Claude tool result has no pending call")
                del pending[call]
                result = block.get("content")
                result = [{"type": "text", "text": result}] if isinstance(result, str) else result
                if not isinstance(result, list):
                    raise HistoryConflict("Claude tool result content is malformed")
                text = []
                images = []
                for item in result:
                    if (
                        isinstance(item, dict)
                        and item.get("type") == "text"
                        and isinstance(item.get("text"), str)
                    ):
                        text.append(item["text"])
                    elif isinstance(item, dict) and item.get("type") == "image":
                        image = _image(item.get("source"), omissions, index)
                        if image is not None:
                            images.append(image)
                    else:
                        loss(index, "claude.unsupported_tool_result_block")
                if len(text) > 1:
                    loss(index, "claude.flattened_tool_result_text")
                if images and any(
                    isinstance(item, dict) and item.get("type") == "text" for item in result[1:]
                ):
                    loss(index, "claude.reordered_tool_result_blocks")
                if "is_error" in block and type(block["is_error"]) is not bool:
                    raise HistoryConflict("Claude tool error flag is malformed")
                emit(
                    index,
                    block_index,
                    EventKind.TOOL_RESULT,
                    ToolResultContent(
                        call, "\n".join(text), tuple(images), block.get("is_error", False)
                    ),
                    Role.TOOL,
                )
            elif kind in {"thinking", "redacted_thinking"}:
                loss(index, "claude.private_reasoning")
            else:
                loss(index, "claude.unsupported_message_block")
    if pending:
        # No call becomes canonical before its matching completed result. A late
        # parent/tool record can change logical ordering, so hold the whole prefix.
        return _all(
            b"".join(lines[: min(pending.values())]), native_id, cwd, legacy=legacy, inbox=inbox
        )
    selected = {by_uuid[key] for key in path}
    for index, record in enumerate(records):
        if index not in selected:
            if record.get("type") in {"user", "assistant"}:
                loss(index, "claude.inactive_or_metadata_record")
            elif record.get("type") not in {
                "last-prompt",
                "queue-operation",
                "custom-title",
                "ai-title",
            }:
                loss(index, "claude.native_metadata")
    return _Decoded(tuple(events), tuple(lines), tuple(path), last_record, tuple(omissions))


def decode(raw: bytes, native_id: str, cwd: Path, cursor: NativeCursor | None = None):
    session_id(native_id)
    if not raw or not cwd.is_absolute():
        raise HistoryConflict("Claude history is empty or launch directory is relative")
    legacy = cursor is not None and cursor.format_version == _PREVIOUS_FORMAT
    current = _all(raw, native_id, cwd, legacy=legacy)
    start = 0
    output_format = FORMAT
    previous = _Decoded((), (), (), None, ())
    if cursor is not None:
        start = cursor.record_count
        if type(start) is not int or not 0 <= start <= len(current.lines):
            raise HistoryConflict("Claude cursor position is invalid")
        prefix = b"".join(current.lines[:start])
        if (
            cursor.harness != "claude"
            or cursor.session_id != native_id
            or cursor.format_version not in {FORMAT, _CHANNEL_FORMAT, _PREVIOUS_FORMAT}
            or type(cursor.byte_offset) is not int
            or cursor.byte_offset != len(prefix)
            or cursor.prefix_sha256 != hashlib.sha256(prefix).hexdigest()
        ):
            raise HistoryConflict("Claude physical history prefix changed")
        selected = set(current.graph)
        if legacy:
            if any(
                _external_user(record) and record.get("uuid") in selected
                for record in (_json(line) for line in current.lines)
            ):
                raise HistoryConflict("Claude graph-v2 cursor cannot adopt channel user history")
            output_format = _PREVIOUS_FORMAT
        previous = _all(
            prefix,
            native_id,
            cwd,
            legacy=legacy,
            inbox=cursor.format_version != _CHANNEL_FORMAT,
        )
        if cursor.format_version == _CHANNEL_FORMAT:
            peer_prefix = _all(prefix, native_id, cwd)
            if peer_prefix != previous:
                raise HistoryConflict("Claude graph-v3 cursor consumed incompatible Inbox history")
            # No format-only writes. The first complete selected unread Inbox
            # suffix is the only reason to move a qualified v3 cursor to v4.
            if not any(
                _inbox_user(record) and record.get("uuid") in selected
                for record in (_json(line) for line in current.lines[start:])
            ):
                output_format = _CHANNEL_FORMAT
        if (
            cursor.branch_head != (previous.graph[-1] if previous.graph else None)
            or cursor.last_record_id != previous.last_record
            or current.graph[: len(previous.graph)] != previous.graph
            or tuple(encode_event(event) for event in current.events[: len(previous.events)])
            != tuple(encode_event(event) for event in previous.events)
        ):
            raise HistoryConflict("Claude active branch changed or rewound")
    prefix = b"".join(current.lines)
    counts = Counter()
    for index, reason, count in current.omissions:
        if index >= start:
            counts[reason] += count
    return Snapshot(
        current.events[len(previous.events) :],
        NativeCursor(
            "claude",
            native_id,
            output_format,
            len(current.lines),
            hashlib.sha256(prefix).hexdigest(),
            len(prefix),
            current.last_record,
            current.graph[-1] if current.graph else None,
        ),
        tuple(LossCounter(reason, count) for reason, count in sorted(counts.items()) if count),
    )


def serialize(
    events, native_id: str, cwd: Path, *, timestamp=None, model="unknown", client_version=None
):
    """Generate a fresh native graph; never mutate a native file or configuration."""
    session_id(native_id)
    if not cwd.is_absolute() or not isinstance(model, str) or not model.strip() or "\0" in model:
        raise HistoryConflict("Claude target launch/model identity is invalid")
    fallback = (
        _timestamp(timestamp)
        if timestamp is not None
        else datetime.now(UTC).isoformat().replace("+00:00", "Z")
    )
    events = tuple(events)
    try:
        for event in events:
            encode_event(event)
    except GitHarnessError as error:
        raise HistoryConflict("Claude portable input cannot be validated") from error
    if len({event.event_id for event in events}) != len(events):
        raise HistoryConflict("Claude projection repeats a canonical event")
    calls = {}
    results = {}
    names = {}
    claimed = set()
    occupied = {event.content.call_id for event in events if event.kind == EventKind.TOOL_CALL}
    losses = Counter()
    for index, event in enumerate(events):
        if event.kind not in {EventKind.TOOL_CALL, EventKind.TOOL_RESULT}:
            continue
        content = event.content
        scope = (event.provenance.harness, event.provenance.session_id, content.call_id)
        if event.kind == EventKind.TOOL_CALL:
            if scope in calls:
                raise HistoryConflict("Claude portable tool identity is reused within its source")
            calls[scope] = index
            identifier = content.call_id
            if identifier in claimed or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", identifier):
                identifier = "toolu_gh_" + hashlib.sha256(_dump(scope).encode()).hexdigest()[:32]
                while identifier in occupied:
                    identifier += "_"
            names[scope] = identifier
            occupied.add(identifier)
            claimed.add(content.call_id)
        elif scope not in calls or scope in results:
            raise HistoryConflict("Claude portable result has no unique prior source call")
        else:
            results[scope] = index
    if calls.keys() != results.keys():
        raise HistoryConflict("Claude projection contains unfinished tool calls")
    emitted = []
    parent = None
    pending_role = None
    pending_blocks = []
    pending_source = None
    pending_timestamp = None

    def envelope(kind, stamp):
        return {
            "parentUuid": parent,
            "isSidechain": False,
            "userType": "external",
            "cwd": str(cwd.resolve()),
            "sessionId": native_id,
            "version": release(client_version),
            "gitBranch": "",
            "uuid": str(uuid.uuid4()),
            "timestamp": stamp,
            "type": kind,
        }

    def flush():
        nonlocal parent, pending_role, pending_blocks
        if not pending_blocks:
            return
        record = envelope(pending_role.value, pending_timestamp)
        if pending_role == Role.USER:
            content = (
                pending_blocks[0]["text"]
                if len(pending_blocks) == 1 and pending_blocks[0]["type"] == "text"
                else pending_blocks
            )
            record["message"] = {"role": "user", "content": content}
        else:
            record["message"] = {
                "id": "msg_git_harness_" + uuid.uuid4().hex,
                "type": "message",
                "role": "assistant",
                "model": model,
                "content": pending_blocks,
                "stop_reason": "tool_use"
                if any(block["type"] == "tool_use" for block in pending_blocks)
                else "end_turn",
                "stop_sequence": None,
                "usage": {
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": 0,
                },
            }
            record["requestId"] = "req_git_harness_" + uuid.uuid4().hex
        emitted.append(record)
        parent = record["uuid"]
        pending_role = None
        pending_blocks = []

    def image(value):
        return {
            "type": "image",
            "source": {"type": "base64", "media_type": value.mime_type, "data": value.data_base64},
        }

    for event in events:
        content = event.content
        stamp = _timestamp(event.timestamp) or fallback
        role = event.role
        blocks = []
        if event.kind == EventKind.COMPACTION:
            flush()
            if not content.summary.strip():
                losses["claude.empty_compaction"] += 1
                continue
            if event.timestamp is None:
                losses["claude.added_timestamp"] += 1
            if role is not None:
                losses["claude.normalized_compaction_role"] += 1
            boundary = envelope("system", stamp)
            boundary.update(
                parentUuid=None,
                logicalParentUuid=parent,
                subtype="compact_boundary",
                content="Conversation compacted",
                isMeta=False,
            )
            emitted.append(boundary)
            parent = boundary["uuid"]
            summary = envelope("user", stamp)
            summary.update(
                isVisibleInTranscriptOnly=True,
                isCompactSummary=True,
                message={"role": "user", "content": content.summary},
            )
            emitted.append(summary)
            parent = summary["uuid"]
            continue
        if event.kind == EventKind.MESSAGE:
            if role not in {Role.USER, Role.ASSISTANT}:
                losses["claude.unsupported_message_role"] += 1
                continue
            if content.text:
                blocks.append({"type": "text", "text": content.text})
            if role == Role.USER:
                blocks.extend(image(value) for value in content.images)
                # Native text/image blocks decode as separate portable events.
                # Account for the boundary change even when every byte survives.
                losses["claude.split_message_blocks"] += max(0, len(blocks) - 1)
            else:
                losses["claude.assistant_images"] += len(content.images)
        elif event.kind == EventKind.TOOL_CALL:
            scope = (event.provenance.harness, event.provenance.session_id, content.call_id)
            losses["claude.renamed_tool_identity"] += names[scope] != content.call_id
            if role != Role.ASSISTANT:
                losses["claude.normalized_tool_role"] += 1
            role = Role.ASSISTANT
            blocks.append(
                {
                    "type": "tool_use",
                    "id": names[scope],
                    "name": content.name,
                    "input": content.arguments,
                }
            )
        elif event.kind == EventKind.TOOL_RESULT:
            scope = (event.provenance.harness, event.provenance.session_id, content.call_id)
            losses["claude.renamed_tool_identity"] += names[scope] != content.call_id
            if role != Role.TOOL:
                losses["claude.normalized_tool_role"] += 1
            role = Role.USER
            result = (
                [
                    {"type": "text", "text": content.text},
                    *[image(value) for value in content.images],
                ]
                if content.images
                else content.text
            )
            blocks.append(
                {
                    "type": "tool_result",
                    "tool_use_id": names[scope],
                    "content": result,
                    "is_error": content.is_error,
                }
            )
        if not blocks:
            losses["claude.empty_message"] += 1
            continue
        if event.timestamp is None:
            losses["claude.added_timestamp"] += 1
        source = (
            event.provenance.harness,
            event.provenance.session_id,
            event.provenance.record_index,
        )
        if pending_role is not None and (
            pending_role != role or pending_source != source or pending_timestamp != stamp
        ):
            flush()
        pending_role, pending_source, pending_timestamp = role, source, stamp
        pending_blocks.extend(blocks)
    flush()
    if not emitted:
        raise HistoryConflict("Claude projection has no supported replay content")
    return b"".join((_dump(record) + "\n").encode("utf-8") for record in emitted), tuple(
        LossCounter(reason, count) for reason, count in sorted(losses.items()) if count
    )
