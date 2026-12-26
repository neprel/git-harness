"""Portable history contracts; native formats belong only in harness packages.

Event/provenance and neutral I/O patterns adapted from xhluca/session-migrate
model.py, jsonl.py and neutral validation in formats/common.py at
fefb719088dc0157b16f071065daa30434a0b980, copyright (c) 2026 xhluca, MIT.
See THIRD_PARTY_NOTICES.md. Changes: canonical/source identities, typed allowed
content, cursor/projection contracts; no raw reasoning/context/opaque payloads.
Version-1 serialization/storage/transactions follow FEATURE-005 and the mapping
in probes/TASK-008/serialization-v1.md. Native parsing stays in harness packages.
"""

from __future__ import annotations

import base64
import binascii
import copy
import hashlib
import json
import math
import os
import re
import stat
import tempfile
import uuid
from collections.abc import Callable, Mapping
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime
from enum import StrEnum
from heapq import heappop, heappush
from pathlib import Path
from typing import TYPE_CHECKING, TypeAlias

from .defaults import Environment
from .errors import ExitCode, GitHarnessError

if TYPE_CHECKING:
    from .harnesses.base import Harness
    from .session import NativeSession, RuntimeOwner, Target

JSONValue: TypeAlias = str | int | float | bool | None | list["JSONValue"] | dict[str, "JSONValue"]
SCHEMA_VERSION = 1


class Role(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class EventKind(StrEnum):
    MESSAGE = "message"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    COMPACTION = "compaction"


@dataclass(frozen=True)
class Provenance:
    harness: str
    session_id: str
    record_index: int
    source_id: str | None = None
    block_index: int | None = None


@dataclass(frozen=True)
class Image:
    mime_type: str
    data_base64: str


@dataclass(frozen=True)
class MessageContent:
    text: str
    images: tuple[Image, ...] = ()


@dataclass(frozen=True)
class ToolCallContent:
    call_id: str
    name: str
    arguments: dict[str, JSONValue]


@dataclass(frozen=True)
class ToolResultContent:
    call_id: str
    text: str
    images: tuple[Image, ...] = ()
    is_error: bool = False


@dataclass(frozen=True)
class CompactionContent:
    summary: str


@dataclass(frozen=True)
class PortableEvent:
    event_id: str
    provenance: Provenance
    kind: EventKind
    content: MessageContent | ToolCallContent | ToolResultContent | CompactionContent
    role: Role | None = None
    timestamp: str | None = None
    version: int = SCHEMA_VERSION


@dataclass(frozen=True)
class NativeCursor:
    harness: str
    session_id: str
    format_version: str
    record_count: int
    prefix_sha256: str
    byte_offset: int | None = None
    last_record_id: str | None = None
    branch_head: str | None = None


@dataclass(frozen=True)
class LossCounter:
    reason: str
    count: int


@dataclass(frozen=True)
class ProjectionBoundary:
    canonical_revision: int
    event_count: int
    # Includes omitted records, so a readback cannot duplicate imported content.
    last_event_id: str | None


class HistoryConflict(GitHarnessError):
    def __init__(self, message: str, *, user_message: str | None = None):
        super().__init__("history_conflict", message, ExitCode.CONFLICT, user_message=user_message)


def _invalid(message: str) -> GitHarnessError:
    return GitHarnessError("invalid_history", message, ExitCode.INVALID)


def _text(value, *, empty: bool = False) -> str:
    if not isinstance(value, str) or (not empty and (not value.strip() or "\0" in value)):
        raise _invalid("history field must contain valid text")
    try:
        value.encode("utf-8")
    except UnicodeError as exc:
        raise _invalid("history contains invalid Unicode") from exc
    return value


def _number(value, *, minimum=0) -> int:
    if type(value) is not int or value < minimum:
        raise _invalid("history count or position is invalid")
    return value


def _shape(value, required: set[str], optional: set[str] | None = None) -> dict:
    if (
        not isinstance(value, dict)
        or not required <= value.keys()
        or value.keys() - required - (optional or set())
    ):
        raise _invalid("history object has missing or unsupported fields")
    return value


def _json_value(value) -> None:
    if value is None or type(value) in {bool, int}:
        return
    if type(value) is float and math.isfinite(value):
        return
    if isinstance(value, str):
        _text(value, empty=True)
        return
    if isinstance(value, list):
        for item in value:
            _json_value(item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _text(key, empty=True)
            _json_value(item)
        return
    raise _invalid("history contains an unsupported JSON value")


def _encode(value: dict | list) -> bytes:
    try:
        _json_value(value)
        return json.dumps(
            value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf-8")
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise _invalid("history cannot be serialized deterministically") from exc


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate history key")
        result[key] = value
    return result


def _constant(value):
    raise ValueError("non-finite history number")


def _decode(raw: bytes) -> dict:
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_constant)
        if not isinstance(value, dict):
            raise ValueError("expected history object")
        _json_value(value)
        return value
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise _invalid("history contains malformed JSON") from exc


def _image(value: dict) -> Image:
    _shape(value, {"mime_type", "data_base64"})
    mime, data = _text(value["mime_type"]), _text(value["data_base64"])
    if mime not in {"image/gif", "image/jpeg", "image/png", "image/webp"}:
        raise _invalid("history image media type is unsupported")
    try:
        decoded = base64.b64decode(data, validate=True)
        if not decoded or base64.b64encode(decoded).decode("ascii") != data:
            raise ValueError
    except (ValueError, UnicodeError, binascii.Error) as exc:
        raise _invalid("history image is not valid canonical base64") from exc
    return Image(mime, data)


def _images(values) -> tuple[Image, ...]:
    if not isinstance(values, list):
        raise _invalid("history images must be an array")
    return tuple(_image(value) for value in values)


def _event_from_record(record: dict) -> PortableEvent:
    _shape(record, {"version", "event_id", "provenance", "kind", "content"}, {"role", "timestamp"})
    if type(record["version"]) is not int or record["version"] != SCHEMA_VERSION:
        raise _invalid("unsupported history schema version")
    provenance = record["provenance"]
    _shape(provenance, {"harness", "session_id", "record_index"}, {"source_id", "block_index"})
    source = Provenance(
        _text(provenance["harness"]),
        _text(provenance["session_id"]),
        _number(provenance["record_index"]),
        _text(provenance["source_id"]) if "source_id" in provenance else None,
        _number(provenance["block_index"]) if "block_index" in provenance else None,
    )
    try:
        kind = EventKind(record["kind"])
        role = Role(record["role"]) if "role" in record else None
    except (ValueError, TypeError) as exc:
        raise _invalid("unsupported history kind or role") from exc
    timestamp = record.get("timestamp")
    if timestamp is not None:
        _text(timestamp)
        try:
            if (
                "T" not in timestamp
                or datetime.fromisoformat(timestamp.replace("Z", "+00:00")).tzinfo is None
            ):
                raise ValueError
        except ValueError as exc:
            raise _invalid("history timestamp must include a timezone") from exc
    content = record["content"]
    if kind == EventKind.MESSAGE:
        _shape(content, {"text", "images"})
        if role not in {Role.USER, Role.ASSISTANT}:
            raise _invalid("history messages require a user or assistant role")
        result = MessageContent(_text(content["text"], empty=True), _images(content["images"]))
    elif kind == EventKind.TOOL_CALL:
        _shape(content, {"call_id", "name", "arguments"})
        if role not in {None, Role.ASSISTANT} or not isinstance(content["arguments"], dict):
            raise _invalid("invalid portable tool call")
        _json_value(content["arguments"])
        result = ToolCallContent(
            _text(content["call_id"]), _text(content["name"]), copy.deepcopy(content["arguments"])
        )
    elif kind == EventKind.TOOL_RESULT:
        _shape(content, {"call_id", "text", "images", "is_error"})
        if role not in {None, Role.TOOL} or type(content["is_error"]) is not bool:
            raise _invalid("invalid portable tool result")
        result = ToolResultContent(
            _text(content["call_id"]),
            _text(content["text"], empty=True),
            _images(content["images"]),
            content["is_error"],
        )
    else:
        _shape(content, {"summary"})
        if role not in {None, Role.ASSISTANT}:
            raise _invalid("invalid portable compaction role")
        result = CompactionContent(_text(content["summary"], empty=True))
    return PortableEvent(_text(record["event_id"]), source, kind, result, role, timestamp)


def event_from_record(record: dict) -> PortableEvent:
    try:
        return _event_from_record(record)
    except RecursionError as exc:
        raise _invalid("history JSON structure is recursively invalid") from exc


def event_record(event: PortableEvent) -> dict:
    try:
        value = asdict(event)
        value["kind"] = str(event.kind)
        if event.role is None:
            del value["role"]
        else:
            value["role"] = str(event.role)
        if event.timestamp is None:
            del value["timestamp"]
        value["provenance"] = {k: v for k, v in value["provenance"].items() if v is not None}
        if "images" in value["content"]:
            value["content"]["images"] = list(value["content"]["images"])
        event_from_record(value)
        return value
    except (TypeError, AttributeError, KeyError, RecursionError) as exc:
        raise _invalid("invalid portable event value") from exc


def encode_event(event: PortableEvent) -> bytes:
    return _encode(event_record(event)) + b"\n"


def decode_event(line: bytes) -> PortableEvent:
    if not line.endswith(b"\n") or line.endswith(b"\r\n"):
        raise _invalid("history record must end with LF")
    return event_from_record(_decode(line[:-1]))


def canonical_event_id(provenance: Provenance) -> str:
    _text(provenance.harness)
    _text(provenance.session_id)
    _number(provenance.record_index)
    if provenance.source_id is not None:
        _text(provenance.source_id)
    if provenance.block_index is not None:
        _number(provenance.block_index)
    locator = (
        ["id", provenance.source_id]
        if provenance.source_id is not None
        else ["position", provenance.record_index]
    )
    values = [
        "git-harness-history-event",
        SCHEMA_VERSION,
        provenance.harness,
        provenance.session_id,
        locator,
        provenance.block_index,
    ]
    return "evt-" + hashlib.sha256(_encode(values)).hexdigest()


def chronological_union(
    *sources: tuple[PortableEvent, ...], _complete: bool = True
) -> tuple[PortableEvent, ...]:
    """Merge identities, preserving Native ties, missing-time order and tool links.

    Missing/invalid clocks have no invented timestamp. Their immediate Native
    neighbors constrain order; otherwise known clocks precede unknown clocks.
    Tool dependencies take precedence over clock order. No source cursor or
    previous common tail participates in admission.
    """
    events, clocks, groups = {}, {}, {}
    for source in sources:
        for event in source:
            stamp = None
            if isinstance(event.timestamp, str):
                try:
                    parsed = datetime.fromisoformat(event.timestamp.replace("Z", "+00:00"))
                    if "T" in event.timestamp and parsed.tzinfo is not None:
                        stamp = parsed.astimezone(UTC)
                except (ValueError, OverflowError):
                    pass
            if event.timestamp is not None and stamp is None:
                event = replace(event, timestamp=None)
            # Reuse the public record validator; conversation content is unchanged.
            event_record(event)
            previous = events.get(event.event_id)
            if previous is not None:
                if previous != event:
                    raise HistoryConflict("event identity has conflicting content or provenance")
                continue
            events[event.event_id], clocks[event.event_id] = event, stamp
            key = (event.provenance.harness, event.provenance.session_id)
            groups.setdefault(key, []).append(event)

    def native_key(event):
        origin = event.provenance
        return (
            origin.harness,
            origin.session_id,
            origin.record_index,
            -1 if origin.block_index is None else origin.block_index,
            event.event_id,
        )

    edges = {identity: set() for identity in events}
    counts = dict.fromkeys(events, 0)

    def before(left, right):
        if right.event_id not in edges[left.event_id]:
            edges[left.event_id].add(right.event_id)
            counts[right.event_id] += 1

    calls = {}
    for event in events.values():
        if isinstance(event.content, ToolCallContent):
            key = (event.provenance.harness, event.provenance.session_id, event.content.call_id)
            if key in calls:
                raise HistoryConflict("native tool identity is reused")
            calls[key] = event
    for group in groups.values():
        ordered = sorted(group, key=native_key)
        for left, right in zip(ordered, ordered[1:], strict=False):
            if clocks[left.event_id] is None or clocks[right.event_id] is None:
                before(left, right)
        for event in ordered:
            if isinstance(event.content, ToolResultContent):
                call = calls.get(
                    (event.provenance.harness, event.provenance.session_id, event.content.call_id)
                )
                if call is None:
                    if _complete:
                        raise HistoryConflict("portable tool result has no preceding call")
                else:
                    before(call, event)

    ready = []

    def enqueue(identity):
        stamp = clocks[identity]
        heappush(
            ready,
            (
                stamp is None,
                stamp or datetime.max.replace(tzinfo=UTC),
                native_key(events[identity]),
                identity,
            ),
        )

    for identity, count in counts.items():
        if count == 0:
            enqueue(identity)
    merged = []
    while ready:
        *_, identity = heappop(ready)
        merged.append(events[identity])
        for successor in edges[identity]:
            counts[successor] -= 1
            if counts[successor] == 0:
                enqueue(successor)
    if len(merged) != len(events):
        raise HistoryConflict("native event ordering dependencies are cyclic")
    result = tuple(merged)
    if _complete:
        _links(result)
    return result


def _payload_digest(event: PortableEvent) -> str:
    record = event_record(event)
    del record["event_id"], record["provenance"]
    return hashlib.sha256(_encode(record)).hexdigest()


@dataclass(frozen=True)
class SourceIdentity:
    harness: str
    session_id: str

    @property
    def key(self) -> str:
        return hashlib.sha256(_encode([_text(self.harness), _text(self.session_id)])).hexdigest()


@dataclass(frozen=True)
class Segment:
    name: str
    size: int
    sha256: str
    events: int
    closed: bool


@dataclass(frozen=True)
class SessionCheckpoint:
    source: SourceIdentity
    cursor: NativeCursor
    boundary: ProjectionBoundary
    imported_cursor: NativeCursor | None = None
    projection: ProjectionBoundary | None = None
    source_losses: tuple[LossCounter, ...] = ()
    projection_losses: tuple[LossCounter, ...] = ()
    import_id: str | None = None
    generation: int = 0
    history_context: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class PortableCheckpoint:
    source: SourceIdentity
    boundary: ProjectionBoundary
    projection: ProjectionBoundary | None
    source_losses: tuple[LossCounter, ...]
    projection_losses: tuple[LossCounter, ...]
    generation: int


@dataclass(frozen=True)
class HistorySnapshot:
    revision: int
    generation: int
    events: tuple[PortableEvent, ...]
    segments: tuple[Segment, ...]
    source: SourceIdentity | None
    sessions: Mapping[str, SessionCheckpoint]
    losses: tuple[LossCounter, ...]
    pending_import: bool = False
    portable_sessions: Mapping[str, PortableCheckpoint] = field(default_factory=dict)
    version: int = 1

    @property
    def boundary(self) -> ProjectionBoundary:
        return ProjectionBoundary(
            self.revision, len(self.events), self.events[-1].event_id if self.events else None
        )


@dataclass(frozen=True)
class HistoryPin:
    """Content-free physical index/import identity, including disabled state."""

    index_sha256: str | None
    import_sha256: str | None
    local_sha256: str | None = None


def _hash(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _digest(value) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise _invalid("invalid history digest")
    return value


def _cursor_record(cursor: NativeCursor) -> dict:
    value = {k: v for k, v in asdict(cursor).items() if v is not None}
    _cursor(value)
    return value


def _cursor(value: dict) -> NativeCursor:
    _shape(
        value,
        {"harness", "session_id", "format_version", "record_count", "prefix_sha256"},
        {"byte_offset", "last_record_id", "branch_head"},
    )
    for key in ("harness", "session_id", "format_version"):
        _text(value[key])
    _number(value["record_count"])
    _digest(value["prefix_sha256"])
    if "byte_offset" in value:
        _number(value["byte_offset"])
    for key in ("last_record_id", "branch_head"):
        if key in value:
            _text(value[key])
    return NativeCursor(**value)


def _boundary(value: dict) -> ProjectionBoundary:
    _shape(value, {"canonical_revision", "event_count", "last_event_id"})
    _number(value["canonical_revision"])
    count = _number(value["event_count"])
    if count:
        _text(value["last_event_id"])
    elif value["last_event_id"] is not None:
        raise _invalid("empty history boundary cannot name an event")
    return ProjectionBoundary(**value)


def _losses(value) -> tuple[LossCounter, ...]:
    if not isinstance(value, list):
        raise _invalid("history loss counters must be an array")
    seen = set()
    result = []
    for record in value:
        _shape(record, {"reason", "count"})
        reason = _text(record["reason"])
        if re.fullmatch(r"[a-z][a-z0-9_.:-]{0,127}", reason) is None or reason in seen:
            raise _invalid("history loss reasons must be unique content-free codes")
        seen.add(reason)
        result.append(LossCounter(reason, _number(record["count"])))
    return tuple(result)


def _merge_losses(previous: tuple[LossCounter, ...], extra: tuple[LossCounter, ...]) -> list[dict]:
    _losses([asdict(item) for item in extra])
    totals = {item.reason: item.count for item in previous}
    for item in extra:
        totals[item.reason] = totals.get(item.reason, 0) + item.count
    return [{"reason": reason, "count": count} for reason, count in sorted(totals.items()) if count]


def _source(value: dict) -> SourceIdentity:
    _shape(value, {"harness", "session_id"})
    return SourceIdentity(_text(value["harness"]), _text(value["session_id"]))


def _links(events: tuple[PortableEvent, ...]) -> None:
    pending = set()
    completed = set()
    for event in events:
        content = event.content
        if isinstance(content, (ToolCallContent, ToolResultContent)):
            key = (event.provenance.harness, event.provenance.session_id, content.call_id)
            if isinstance(content, ToolCallContent):
                if key in pending or key in completed:
                    raise HistoryConflict("native tool identity is reused")
                pending.add(key)
            else:
                if key not in pending:
                    raise HistoryConflict("portable tool result has no preceding call")
                pending.remove(key)
                completed.add(key)
    if pending:
        raise HistoryConflict("portable checkpoint contains incomplete tool calls")


def _fsync_directory(path: Path) -> None:
    # Adapted from reviewed session-migrate jsonl.py; Windows directory durability
    # depends on its filesystem/ACL behavior and is not an integration claim.
    if os.name == "nt":
        return
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _read_regular(path: Path) -> bytes:
    """One stable regular-file observation, without blocking on replaced FIFOs."""
    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise HistoryConflict("history storage entry is not a regular file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    if any(
        getattr(before, name) != getattr(after, name)
        or getattr(after, name) != getattr(current, name)
        for name in fields
    ):
        raise HistoryConflict("history changed during its file read")
    return raw


def _private_write(path: Path, raw: bytes, *, exclusive=False) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if exclusive:
            os.link(temporary, path)
        else:
            os.replace(temporary, path)
        _fsync_directory(path.parent)
    finally:
        Path(temporary).unlink(missing_ok=True)


def _segment_name(name: str) -> tuple[str, int]:
    match = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\.(\d{3,})\.jsonl", _text(name))
    if not match:
        raise _invalid("invalid history segment name")
    try:
        datetime.strptime(match[1], "%Y-%m-%d")
    except ValueError as exc:
        raise _invalid("invalid history publication date") from exc
    number = int(match[2])
    if number < 1 or f"{match[1]}.{number:03d}.jsonl" != name:
        raise _invalid("noncanonical history segment sequence")
    return match[1], number


def _uuid(value) -> str:
    try:
        if (
            not isinstance(value, str)
            or uuid.UUID(hex=value).hex != value
            or uuid.UUID(hex=value).version != 4
        ):
            raise ValueError
        return value
    except (ValueError, AttributeError) as exc:
        raise _invalid("invalid history transaction identity") from exc


def _empty_index() -> dict:
    return {
        "version": 1,
        "generation": 1,
        "revision": 0,
        "event_count": 0,
        "segments": [],
        "source": None,
        "sessions": {},
        "losses": [],
        "identities": {},
        "last_date": None,
    }


def _same_cursor_lineage(previous: NativeCursor, current: NativeCursor) -> bool:
    if previous.format_version == current.format_version:
        return True
    # Only owning adapters define their version relation. Prefix qualification
    # remains part of read_history; storage never interprets native records.
    from .harnesses import HARNESSES

    relation = getattr(HARNESSES.get(current.harness), "cursor_lineage", None)
    return relation is not None and relation(previous, current) is True


def _checkpoint(value: dict) -> SessionCheckpoint:
    _shape(
        value,
        {
            "source",
            "cursor",
            "boundary",
            "imported_cursor",
            "projection",
            "source_losses",
            "projection_losses",
            "import_id",
            "generation",
        },
        {"history_context"},
    )
    source = _source(value["source"])
    cursor = _cursor(value["cursor"])
    if (cursor.harness, cursor.session_id) != (source.harness, source.session_id):
        raise _invalid("history checkpoint cursor belongs to another source")
    imported = _cursor(value["imported_cursor"]) if value["imported_cursor"] is not None else None
    projection = _boundary(value["projection"]) if value["projection"] is not None else None
    if imported is not None:
        if (
            (imported.harness, imported.session_id) != (source.harness, source.session_id)
            or not _same_cursor_lineage(imported, cursor)
            or imported.record_count > cursor.record_count
            or projection is None
        ):
            raise _invalid("invalid imported native boundary")
        _uuid(value["import_id"])
    elif projection is not None or value["import_id"] is not None:
        raise _invalid("projection has no exact native imported boundary")
    boundary = _boundary(value["boundary"])
    if projection is not None and (
        projection.event_count > boundary.event_count
        or projection.canonical_revision > boundary.canonical_revision
    ):
        raise _invalid("imported projection exceeds its native checkpoint")
    if imported is None and value["projection_losses"]:
        raise _invalid("projection losses have no verified materialization")
    return SessionCheckpoint(
        source,
        cursor,
        boundary,
        imported,
        projection,
        _losses(value["source_losses"]),
        _losses(value["projection_losses"]),
        value["import_id"],
        _number(value["generation"], minimum=1),
        _text(value["history_context"]) if "history_context" in value else None,
    )


_PORTABLE_FIELDS = {
    "source",
    "boundary",
    "projection",
    "source_losses",
    "projection_losses",
    "generation",
}
_UNSET = object()


def _portable_record(value: dict) -> dict:
    return {key: copy.deepcopy(value[key]) for key in _PORTABLE_FIELDS}


def _portable_checkpoint(value: dict) -> PortableCheckpoint:
    _shape(value, _PORTABLE_FIELDS)
    source = _source(value["source"])
    boundary = _boundary(value["boundary"])
    projection = _boundary(value["projection"]) if value["projection"] is not None else None
    if projection is not None and (
        projection.event_count > boundary.event_count
        or projection.canonical_revision > boundary.canonical_revision
    ):
        raise _invalid("portable projection exceeds its checkpoint")
    if projection is None and value["projection_losses"]:
        raise _invalid("projection losses have no materialization")
    return PortableCheckpoint(
        source,
        boundary,
        projection,
        _losses(value["source_losses"]),
        _losses(value["projection_losses"]),
        _number(value["generation"], minimum=1),
    )


def _checkpoint_record(entry: SessionCheckpoint) -> dict:
    result = asdict(entry)
    result["cursor"] = _cursor_record(entry.cursor)
    result["imported_cursor"] = (
        _cursor_record(entry.imported_cursor) if entry.imported_cursor is not None else None
    )
    result["source_losses"] = [asdict(loss) for loss in entry.source_losses]
    result["projection_losses"] = [asdict(loss) for loss in entry.projection_losses]
    if result["history_context"] is None:
        result.pop("history_context")
    return result


def _index_header(value: dict) -> None:
    _shape(
        value,
        {
            "version",
            "generation",
            "revision",
            "event_count",
            "segments",
            "source",
            "sessions",
            "losses",
            "identities",
            "last_date",
        },
    )
    if type(value["version"]) is not int or value["version"] not in (1, 2):
        raise _invalid("unsupported history index version")
    _number(value["generation"], minimum=1)
    _number(value["revision"])
    _number(value["event_count"])
    if (
        not isinstance(value["segments"], list)
        or not isinstance(value["sessions"], dict)
        or not isinstance(value["identities"], dict)
    ):
        raise _invalid("invalid history index collection")
    for segment in value["segments"]:
        _shape(segment, {"name", "size", "sha256", "events", "closed"})
        _segment_name(segment["name"])
        _number(segment["size"], minimum=1)
        _number(segment["events"], minimum=1)
        _digest(segment["sha256"])
        if type(segment["closed"]) is not bool:
            raise _invalid("invalid history segment closure")
    for key, entry in value["sessions"].items():
        _digest(key)
        checkpoint = (_checkpoint if value["version"] == 1 else _portable_checkpoint)(entry)
        if checkpoint.generation > value["generation"]:
            raise _invalid("shared checkpoint generation exceeds its publication")
    for key, digest in value["identities"].items():
        _text(key)
        _digest(digest)
    if value["source"] is not None:
        _source(value["source"])
    if value["last_date"] is not None:
        _text(value["last_date"])
    _losses(value["losses"])


def _validate_publication(
    old: HistorySnapshot | None, future: HistorySnapshot | None, files: Mapping[str, bytes]
) -> dict[str, Segment]:
    if future is None or future.generation != (old.generation + 1 if old else 1):
        raise HistoryConflict("history publication generation is invalid")
    previous_events = old.events if old else ()
    if len(future.events) < len(previous_events) or any(
        encode_event(left) != encode_event(right)
        for left, right in zip(previous_events, future.events, strict=False)
    ):
        raise HistoryConflict("history publication would replace canonical content")
    added = len(future.events) - len(previous_events)
    if future.revision != ((old.revision if old else 0) + bool(added)):
        raise HistoryConflict("history revision does not match its extension")
    previous_segments = {item.name: item for item in old.segments} if old else {}
    for name, previous in previous_segments.items():
        current = next((item for item in future.segments if item.name == name), None)
        if current is None:
            raise HistoryConflict("history publication would remove a segment")
        if previous.closed and current != previous:
            raise HistoryConflict("closed history segments are immutable")
        if name in files and _hash(files[name][: previous.size]) != previous.sha256:
            raise HistoryConflict("history append does not preserve its original prefix")
    return previous_segments


class _LegacyRecovery:
    """Validate/finish old pending saves only; never create progress or transactions."""

    def __init__(
        self,
        target: Target,
        environment: Environment | None = None,
        *,
        clock: Callable[[], datetime] | None = None,
    ):
        from .session import Target

        self.target = target
        self.root = target.path.parent / "history"
        self.environment = environment or Environment.from_environ(os.environ)
        self.clock = clock or (lambda: datetime.now(UTC))
        # The lock follows the logical history path, including different descriptor
        # filenames in one auxiliary directory, rather than a native harness ID.
        self.lock_target = Target(self.root / "index.json", target.launch_directory)
        self.runtime = self.lock_target.runtime_directory
        self.journal = self.runtime / "transaction.json"
        self.import_path = self.runtime / "import.json"
        self.local_path = self.runtime / "checkpoints.json"
        self.index_path = self.root / "index.json"

    def _layout(self) -> None:
        if (
            self.root.is_symlink()
            or self.index_path.is_symlink()
            or self.runtime.is_symlink()
            or self.journal.is_symlink()
            or self.import_path.is_symlink()
            or self.local_path.is_symlink()
        ):
            raise HistoryConflict("ambiguous history storage layout")

    def _pending(self) -> dict | None:
        if self.import_path.is_symlink():
            raise HistoryConflict("native import intent is an unsafe alias")
        if not self.import_path.exists():
            return None
        value = _decode(self.import_path.read_bytes())
        _shape(value, {"version", "id", "harness", "boundary"}, {"candidate"})
        if value["version"] != 1 or type(value["version"]) is not int:
            raise _invalid("unsupported history import intent")
        _uuid(value["id"])
        _text(value["harness"])
        _boundary(value["boundary"])
        if "candidate" in value:
            candidate = value["candidate"]
            _shape(candidate, {"source", "losses", "verified"}, {"history_context"})
            if "history_context" in candidate:
                _text(candidate["history_context"])
            source = _source(candidate["source"])
            _losses(candidate["losses"])
            if source.harness != value["harness"] or candidate["verified"] is not True:
                raise _invalid("native import candidate is not a verified exact destination")
        return value

    def _read(
        self,
        index: dict | None = None,
        files: Mapping[str, bytes] | None = None,
        *,
        operational=False,
        local=_UNSET,
    ) -> HistorySnapshot | None:
        self._layout()
        if index is None:
            if not self.index_path.exists():
                if self.root.exists() and any(p.suffix == ".jsonl" for p in self.root.iterdir()):
                    raise HistoryConflict("unindexed history data requires recovery")
                return None
            index = _decode(self.index_path.read_bytes())
        _shape(
            index,
            {
                "version",
                "generation",
                "revision",
                "event_count",
                "segments",
                "source",
                "sessions",
                "losses",
                "identities",
                "last_date",
            },
        )
        if type(index["version"]) is not int or index["version"] not in (1, 2):
            raise _invalid("unsupported history index version")
        if not operational:
            _index_header(index)
        generation = _number(index["generation"], minimum=1)
        revision = _number(index["revision"])
        total = _number(index["event_count"])
        if revision > total or bool(revision) != bool(total):
            raise _invalid("invalid canonical history revision")
        if not isinstance(index["segments"], list) or not isinstance(index["sessions"], dict):
            raise _invalid("invalid history publication metadata")
        events, segments, identities = [], [], {}
        last_order = None
        for position, metadata in enumerate(index["segments"]):
            _shape(metadata, {"name", "size", "sha256", "events", "closed"})
            segment = Segment(**metadata)
            order = _segment_name(segment.name)
            if last_order is not None and order <= last_order:
                raise _invalid("history segment publication order is inconsistent")
            last_order = order
            _number(segment.size, minimum=1)
            _number(segment.events, minimum=1)
            _digest(segment.sha256)
            if type(segment.closed) is not bool or (
                position < len(index["segments"]) - 1 and not segment.closed
            ):
                raise _invalid("closed history segments cannot be reopened")
            path = self.root / segment.name
            if path.is_symlink():
                raise HistoryConflict("history segment aliases are not writable storage")
            raw = files[segment.name] if files and segment.name in files else path.read_bytes()
            if len(raw) != segment.size or _hash(raw) != segment.sha256:
                raise HistoryConflict("history data has an uncommitted or changed boundary")
            lines = raw.splitlines(keepends=True)
            if len(lines) != segment.events:
                raise HistoryConflict("history segment record count is inconsistent")
            for line in lines:
                event = decode_event(line)
                if encode_event(event) != line or event.event_id != canonical_event_id(
                    event.provenance
                ):
                    raise HistoryConflict("history record is not canonical")
                if event.event_id in identities:
                    raise HistoryConflict("history identity is duplicated")
                identities[event.event_id] = _payload_digest(event)
                events.append(event)
            segments.append(segment)
        if len(events) != total or index["identities"] != identities:
            raise HistoryConflict("history index does not match canonical data")
        known = {segment.name for segment in segments}
        if self.root.exists() and any(
            p.suffix == ".jsonl" and p.name not in known for p in self.root.iterdir()
        ):
            raise HistoryConflict("uncommitted history segment is not indexed")
        if index["last_date"] != (last_order[0] if last_order else None):
            raise _invalid("history publication date is inconsistent")
        _links(tuple(events))
        if index["version"] == 2 and not operational:
            if any(
                SourceIdentity(event.provenance.harness, event.provenance.session_id).key
                not in index["sessions"]
                for event in events
            ):
                raise HistoryConflict("portable provenance has no shared checkpoint")
            if (
                index["source"] is not None
                and _source(index["source"]).key not in index["sessions"]
            ):
                raise HistoryConflict("portable source has no shared checkpoint")
            if local is _UNSET:
                local = _decode(self.local_path.read_bytes()) if self.local_path.exists() else None
            if local is not None:
                index = self._join_local(index, tuple(events), local)
        source = _source(index["source"]) if index["source"] is not None else None
        sessions, portable = {}, {}
        for key, value in index["sessions"].items():
            entry = _checkpoint(value) if "cursor" in value else _portable_checkpoint(value)
            if key != entry.source.key or (
                entry.generation > generation
                and (index["version"] == 1 or not isinstance(entry, SessionCheckpoint))
            ):
                raise _invalid("history checkpoint key or generation is inconsistent")
            for boundary in (entry.boundary, entry.projection):
                if boundary is None:
                    continue
                if (
                    boundary.canonical_revision > revision
                    or boundary.event_count > total
                    or bool(boundary.canonical_revision) != bool(boundary.event_count)
                    or boundary.last_event_id
                    != (events[boundary.event_count - 1].event_id if boundary.event_count else None)
                ):
                    raise _invalid("history projection does not match a canonical prefix")
            projection = _portable_record(value)
            projection["generation"] = min(projection["generation"], generation)
            portable[key] = _portable_checkpoint(projection)
            if isinstance(entry, SessionCheckpoint):
                sessions[key] = entry
        for event in events:
            provenance = event.provenance
            key = SourceIdentity(provenance.harness, provenance.session_id).key
            checkpoint = sessions.get(key)
            if key not in portable or (
                checkpoint is not None and provenance.record_index >= checkpoint.cursor.record_count
            ):
                raise _invalid("canonical provenance exceeds its saved native checkpoint")
        tip = ProjectionBoundary(revision, total, events[-1].event_id if events else None)
        if source is not None and (
            source.key not in portable or portable[source.key].boundary != tip
        ):
            raise _invalid("authoritative source is not at the canonical tip")
        if total and source is None:
            raise _invalid("canonical history has no authoritative source")
        return HistorySnapshot(
            revision,
            generation,
            tuple(events),
            tuple(segments),
            source,
            sessions,
            _losses(index["losses"]),
            self._pending() is not None,
            portable,
            index["version"],
        )

    def _join_local(self, index, events, local):
        _shape(local, {"version", "shared_sha256", "boundary", "canonical_sha256", "sessions"})
        if type(local["version"]) is not int or local["version"] != 1:
            raise _invalid("unsupported local history checkpoint version")
        _digest(local["shared_sha256"])
        _digest(local["canonical_sha256"])
        boundary = _boundary(local["boundary"])
        count = boundary.event_count
        if (
            count > len(events)
            or boundary.canonical_revision > index["revision"]
            or boundary.last_event_id != (events[count - 1].event_id if count else None)
            or _hash(b"".join(encode_event(event) for event in events[:count]))
            != local["canonical_sha256"]
        ):
            raise HistoryConflict("local history checkpoint has a different canonical prefix")
        if not isinstance(local["sessions"], dict):
            raise _invalid("invalid local history checkpoint map")
        result = copy.deepcopy(index)
        for key, value in local["sessions"].items():
            _digest(key)
            entry = _checkpoint(value)
            if key != entry.source.key or entry.boundary.event_count > count:
                raise HistoryConflict("local native checkpoint exceeds its saved canonical prefix")
            if key in index["sessions"] and any(
                value[field] != index["sessions"][key][field]
                for field in _PORTABLE_FIELDS - {"generation"}
            ):
                raise HistoryConflict("shared history changed a known local projection")
            result["sessions"][key] = copy.deepcopy(value)
        return result

    def _journal(self) -> dict:
        value = _decode(self.journal.read_bytes())
        _shape(
            value,
            {"version", "id", "base_sha256", "index", "files"},
            {"base_local_sha256", "local"},
        )
        if type(value["version"]) is not int or value["version"] not in (1, 2):
            raise _invalid("unsupported history journal")
        if value["version"] == 2:
            if not {"base_local_sha256", "local"} <= value.keys():
                raise _invalid("history journal has no paired local checkpoint")
            if value["base_local_sha256"] is not None:
                _digest(value["base_local_sha256"])
            if not isinstance(value["index"], dict) or value["index"].get("version") != 2:
                raise _invalid("paired history journal has an incompatible index")
        elif "local" in value or "base_local_sha256" in value:
            raise _invalid("legacy history journal has unexpected local state")
        _uuid(value["id"])
        if value["base_sha256"] is not None:
            _digest(value["base_sha256"])
        if not isinstance(value["files"], list):
            raise _invalid("invalid history publication list")
        _index_header(value["index"])
        names, stages = set(), set()
        for item in value["files"]:
            _shape(item, {"name", "stage", "old_size", "old_sha256", "new_size", "new_sha256"})
            _segment_name(item["name"])
            if (
                not isinstance(item["stage"], str)
                or re.fullmatch(r"\d{6}\.data", item["stage"]) is None
            ):
                raise _invalid("unsafe history staging filename")
            if item["name"] in names or item["stage"] in stages:
                raise _invalid("duplicate history publication target")
            names.add(item["name"])
            stages.add(item["stage"])
            _number(item["old_size"])
            _number(item["new_size"], minimum=1)
            _digest(item["new_sha256"])
            if item["old_sha256"] is not None:
                _digest(item["old_sha256"])
                if item["new_size"] <= item["old_size"]:
                    raise _invalid("history transaction is not an append")
            elif item["old_size"]:
                raise _invalid("new history file has an old boundary")
        return value

    def _publication_bytes(self, directory: Path, item: dict) -> bytes:
        target = self.root / item["name"]
        staged = directory / item["stage"]
        if target.is_symlink() or staged.is_symlink():
            raise HistoryConflict("history publication aliases are unsafe")
        if target.exists():
            raw = target.read_bytes()
            if len(raw) == item["new_size"] and _hash(raw) == item["new_sha256"]:
                if (
                    item["old_sha256"] is not None
                    and _hash(raw[: item["old_size"]]) != item["old_sha256"]
                ):
                    raise HistoryConflict("published history append lost its original prefix")
                return raw
            if (
                item["old_sha256"] is None
                or len(raw) != item["old_size"]
                or _hash(raw) != item["old_sha256"]
            ):
                raise HistoryConflict("history data changed outside its transaction")
        elif item["old_sha256"] is not None:
            raise HistoryConflict("original history append target is missing")
        raw = staged.read_bytes()
        if len(raw) != item["new_size"] or _hash(raw) != item["new_sha256"]:
            raise HistoryConflict("staged history data is incomplete")
        if item["old_sha256"] is not None and _hash(raw[: item["old_size"]]) != item["old_sha256"]:
            raise HistoryConflict("staged history does not preserve its source")
        return raw

    def _publish(self, directory: Path, item: dict) -> None:
        raw = self._publication_bytes(directory, item)
        target = self.root / item["name"]
        staged = directory / item["stage"]
        if target.exists() and target.read_bytes() == raw:
            return
        if item["old_sha256"] is not None:
            os.replace(staged, target)
        else:
            os.link(staged, target)
        _fsync_directory(self.root)

    def _finish(self, journal: dict) -> None:
        _index_header(journal["index"])
        directory = self.runtime / f"stage-{journal['id']}"
        expected = {item["stage"] for item in journal["files"]}
        if directory.is_symlink() or (
            directory.exists() and any(p.name not in expected for p in directory.iterdir())
        ):
            raise HistoryConflict("history staging contains unknown data")
        new_bytes = _encode(journal["index"]) + b"\n"
        paired = journal["version"] == 2
        local = journal["local"] if paired else None
        if paired:
            if not isinstance(local, dict) or local.get("shared_sha256") != _hash(new_bytes):
                raise HistoryConflict("history transaction local/shared binding is invalid")
            actual_local = self.local_path.read_bytes() if self.local_path.exists() else None
            new_local = _encode(local) + b"\n"
            if actual_local != new_local and (
                (_hash(actual_local) if actual_local is not None else None)
                != journal["base_local_sha256"]
            ):
                raise HistoryConflict("history recovery found an unrelated local checkpoint")
        current = self.index_path.read_bytes() if self.index_path.exists() else None
        prospective = {
            item["name"]: self._publication_bytes(directory, item) for item in journal["files"]
        }
        self._read(journal["index"], prospective, local=local)
        if current == new_bytes:
            self._read(journal["index"], local=local)
        elif (current is None and journal["base_sha256"] is None) or (
            current is not None and _hash(current) == journal["base_sha256"]
        ):
            if current is not None:
                old_index = _decode(current)
                _index_header(old_index)
                new_index = journal["index"]
                old_segments = old_index["segments"]
                new_segments = new_index["segments"]
                if (
                    [item["name"] for item in new_segments[: len(old_segments)]]
                    != [item["name"] for item in old_segments]
                    or new_index["generation"] != old_index["generation"] + 1
                    or new_index["event_count"] < old_index["event_count"]
                ):
                    raise HistoryConflict("recovery would reorder or remove canonical history")
                published = {item["name"]: item for item in journal["files"]}
                for previous, following in zip(old_segments, new_segments, strict=False):
                    if previous["closed"] and previous != following:
                        raise HistoryConflict("recovery cannot modify a closed segment")
                    if previous["name"] in published:
                        item = published[previous["name"]]
                        if (
                            item["old_size"] != previous["size"]
                            or item["old_sha256"] != previous["sha256"]
                        ):
                            raise HistoryConflict("recovery append boundary is unrelated")
            for item in journal["files"]:
                self._publish(directory, item)
            self._read(journal["index"], local=local)
            if paired:
                _private_write(self.local_path, new_local, exclusive=actual_local is None)
            _private_write(self.index_path, new_bytes, exclusive=current is None)
        else:
            raise HistoryConflict("history recovery found an unrelated index")
        # An index rename may have succeeded just before a prior fsync failure.
        # Make that directory entry durable before discarding recovery evidence.
        _fsync_directory(self.root)
        if paired:
            if self.local_path.read_bytes() != new_local:
                _private_write(self.local_path, new_local, exclusive=actual_local is None)
            _fsync_directory(self.runtime)
        if directory.exists():
            for path in directory.iterdir():
                if path.is_symlink() or not path.is_file():
                    raise HistoryConflict("history staging cleanup is ambiguous")
                path.unlink()
            directory.rmdir()
        self.journal.unlink()
        _fsync_directory(self.runtime)

    def _recover(self) -> None:
        try:
            if self.journal.exists():
                self._finish(self._journal())
            elif self.runtime.exists() and any(
                p.name.startswith("stage-") for p in self.runtime.iterdir()
            ):
                raise HistoryConflict("unresolved history staging requires inspection")
            pending = self._pending()
            if pending and self.index_path.exists():
                snapshot = self._read()
                matches = (
                    [
                        entry
                        for entry in snapshot.sessions.values()
                        if entry.import_id == pending["id"]
                    ]
                    if snapshot
                    else []
                )
                if matches:
                    candidate = pending.get("candidate")
                    entry = matches[0]
                    if (
                        len(matches) != 1
                        or entry.source.harness != pending["harness"]
                        or asdict(entry.projection) != pending["boundary"]
                        or (
                            candidate is not None
                            and (
                                candidate["source"] != asdict(entry.source)
                                or candidate["losses"] != _merge_losses((), entry.projection_losses)
                                or candidate.get("history_context") != entry.history_context
                            )
                        )
                    ):
                        raise HistoryConflict(
                            "pending native result disagrees with its committed mapping"
                        )
                    self.import_path.unlink()
                    _fsync_directory(self.runtime)
        except (OSError, GitHarnessError) as exc:
            if isinstance(exc, HistoryConflict):
                raise
            raise HistoryConflict("history transaction cannot be recovered safely") from exc


class HistoryStore:
    """Existing event files are authoritative; the index summarizes and retains losses."""

    def __init__(self, target, environment=None, *, clock=None):
        from .session import Target

        self.target = target
        self.root = target.path.parent / "history"
        self.index_path = self.root / "index.json"
        self.lock_target = Target(self.index_path, target.launch_directory)
        self.environment = environment or Environment.from_environ(os.environ)
        self.clock = clock or (lambda: datetime.now(UTC))
        self.read_cache = {}
        self._collection_cache = None
        self._scan_cache = None
        # These locations are read only for recovery of older installed versions.
        self.runtime = self.lock_target.runtime_directory
        self.journal = self.runtime / "transaction.json"
        self.import_path = self.runtime / "import.json"
        self.local_path = self.runtime / "checkpoints.json"

    def _legacy(self):
        return _LegacyRecovery(self.target, self.environment, clock=self.clock)

    def _layout(self):
        if self.root.is_symlink() or self.index_path.is_symlink() or self.runtime.is_symlink():
            raise HistoryConflict("ambiguous history storage layout")

    def _pending(self):
        return self._legacy()._pending()

    def _index(self):
        if not self.index_path.exists():
            return None
        value = _decode(self.index_path.read_bytes())
        if type(value.get("version")) is not int or value["version"] not in (1, 2):
            raise _invalid("unsupported history index version")
        if not isinstance(value.get("sessions"), dict):
            raise _invalid("invalid history loss identities")
        _losses(value.get("losses"))
        # Old progress fields are not admission requirements. Retain only the
        # non-derivable loss identity/counts from either index representation.
        for key, entry in value["sessions"].items():
            if not isinstance(entry, dict):
                raise _invalid("invalid history loss identity record")
            source = _source(entry.get("source"))
            if source.key != key:
                raise _invalid("history loss identity is inconsistent")
            _losses(entry.get("source_losses"))
            _losses(entry.get("projection_losses"))
        return value

    def _scan(self, files=None, index=None, *, complete=True, physical=False):
        self._layout()
        cacheable = files is None and index is None and not physical
        before = self._observation() if cacheable else None
        if cacheable and self._scan_cache is not None and self._scan_cache[0] == before:
            return self._scan_cache[1]
        files = files or {}
        index = self._index() if index is None else index
        names = {p.name for p in self.root.glob("*.jsonl")} | set(files)
        if index is None and not names:
            return None
        events, segments = [], []
        ordered = sorted(names, key=_segment_name)
        for position, name in enumerate(ordered):
            path = self.root / name
            if path.is_symlink():
                raise HistoryConflict("history segment aliases are unsafe")
            raw = files[name] if name in files else _read_regular(path)
            lines = raw.splitlines(keepends=True)
            if not lines:
                raise HistoryConflict("empty history segment is not a published record")
            for line in lines:
                event = decode_event(line)
                if encode_event(event) != line or event.event_id != canonical_event_id(
                    event.provenance
                ):
                    raise HistoryConflict("history record is not canonical")
                events.append(event)
            segments.append(
                Segment(
                    name,
                    len(raw),
                    _hash(raw),
                    len(lines),
                    position < len(ordered) - 1 or len(raw) >= self.environment.history_max_size,
                )
            )
        merged = (
            tuple(events) if physical else chronological_union(tuple(events), _complete=complete)
        )
        losses = _losses(index["losses"]) if index else ()
        source = (
            SourceIdentity(merged[-1].provenance.harness, merged[-1].provenance.session_id)
            if merged
            else None
        )
        result = HistorySnapshot(
            len(merged),
            len(merged),
            merged,
            tuple(segments),
            source,
            {},
            losses,
            self._pending() is not None,
            version=2,
        )
        if cacheable and complete:
            if before != self._observation():
                raise HistoryConflict("history changed while reading saved events")
            self._scan_cache = before, result
        return result

    def _observation(self):
        self._layout()
        paths = [self.index_path, self.import_path, self.local_path, self.journal]
        paths.extend(sorted(self.root.glob("*.jsonl")))
        result = []
        for path in paths:
            try:
                stat = path.lstat()
            except FileNotFoundError:
                continue
            if path.is_symlink() or not path.is_file():
                raise HistoryConflict("history storage entry is not a regular file")
            result.append(
                (
                    path.name,
                    stat.st_dev,
                    stat.st_ino,
                    stat.st_size,
                    stat.st_mtime_ns,
                    stat.st_ctime_ns,
                )
            )
        return tuple(result)

    def snapshot(self):
        before = self._observation()
        if self.journal.exists() or (
            self.runtime.exists()
            and any(p.name.startswith("stage-") for p in self.runtime.iterdir())
        ):
            raise HistoryConflict("history transaction needs recovery")
        result = self._scan()
        if before != self._observation():
            raise HistoryConflict("history changed during read-only inspection")
        return result

    def pin(self):
        before = self._observation()
        self.snapshot()
        if before != self._observation():
            raise HistoryConflict("history changed while binding launch state")
        return HistoryPin(
            _hash(_encode([list(value) for value in before])) if before else None,
            _hash(self.import_path.read_bytes()) if self.import_path.exists() else None,
        )

    def check_pin(self, expected):
        if not isinstance(expected, HistoryPin) or self.pin() != expected:
            raise HistoryConflict("prepared history changed; run synchronization again")

    @contextmanager
    def unchanged(self, expected, timeout=15):
        from .session import mutation_lock

        with mutation_lock(self.lock_target, timeout):
            self.check_pin(expected)
            if expected.import_sha256 is not None:
                raise HistoryConflict("unresolved native import cannot authorize launch")
            yield

    def status(self):
        try:
            snapshot = self.snapshot()
            if snapshot is None:
                return {"status": "disabled"}
            return {
                "status": "import_pending" if snapshot.pending_import else "enabled",
                "revision": snapshot.revision,
                "events": len(snapshot.events),
                "segments": len(snapshot.segments),
            }
        except (GitHarnessError, OSError):
            return {"status": "recovery_required" if self.journal.exists() else "conflict"}

    @contextmanager
    def writer(self, *, create=False, timeout=15, guard=None):
        # Native IO belongs outside this short publication context.
        from .session import mutation_lock

        self._layout()
        self._observation()  # Refuse nonregular old metadata before recovery opens it.
        if (
            not create
            and not self.index_path.exists()
            and not self.journal.exists()
            and not any(self.root.glob("*.jsonl"))
        ):
            raise HistoryConflict("history is not enabled")
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not self.index_path.exists():
            # A prior interrupted mkdir may have left any ancestor visible but
            # not durable. Flush bottom-up before the first opt-in publication.
            for directory in (self.root, *self.root.parents):
                _fsync_directory(directory)
        with mutation_lock(self.lock_target, timeout):
            if guard:
                guard()
            self._legacy()._recover()
            writer = HistoryWriter(self)
            try:
                yield writer
            finally:
                writer.closed = True

    def retire_legacy(self):
        if not self.runtime.exists():
            return
        self._layout()
        known = {"checkpoints.json", "mutation.lock", ".gitignore"}
        paths = tuple(self.runtime.iterdir())
        if any(path.name not in known or path.is_symlink() or not path.is_file() for path in paths):
            raise HistoryConflict("legacy history storage still contains unresolved data")
        for path in paths:
            if path.name == "mutation.lock":
                adjacent = self.index_path.with_name("." + self.index_path.name + ".lock")
                old, current = path.stat(), adjacent.stat()
                if (old.st_dev, old.st_ino) != (current.st_dev, current.st_ino) or old.st_size != 0:
                    raise HistoryConflict("legacy history lock has another kernel identity")
            if path.name == ".gitignore" and path.read_bytes() != b"*\n":
                raise HistoryConflict("legacy history directory contains an unknown ignore file")
        for path in paths:
            path.unlink()
        self.runtime.rmdir()
        _fsync_directory(self.root)

    @contextmanager
    def preview(self):
        writer = HistoryWriter(self, preview=True)
        try:
            yield writer
        finally:
            writer.closed = True

    def enable(self, timeout=15):
        with self.writer(create=True, timeout=timeout) as writer:
            return writer.collect(None, ())


class HistoryWriter:
    """Short lock-scoped event union and adjacent atomic publication; no Native IO."""

    def __init__(self, store, *, preview=False, recovered_pending=False):
        if recovered_pending and not preview:
            raise HistoryConflict("only read-only planning may simulate recovered pending data")
        self.store, self.preview, self.closed = store, preview, False
        self._recovered_pending = recovered_pending
        self._observation = store._observation()
        # A failed multi-file publication may leave a complete call in one
        # segment before its result's segment was replaced. Keep those raw IDs
        # for repair by the next full Native read; never expose an incomplete
        # conversation as a successful snapshot.
        if store.journal.exists():
            raise HistoryConflict("history transaction needs recovery")
        self._snapshot = store._scan(complete=False)
        self._index = store._index()
        self._open()
        self._files = {}

    def _open(self):
        if self.closed or self._observation != self.store._observation():
            raise HistoryConflict("history changed outside its publication lock")

    @property
    def snapshot(self):
        self._open()
        if self._snapshot is not None:
            _links(self._snapshot.events)
        return self._snapshot

    @property
    def pending_import(self):
        self._open()
        return None if self._recovered_pending else self.store._pending()

    def collect(self, source, events, *, losses=(), projection_losses=None):
        self._open()
        if not self.preview and self._index and self._index.get("version") == 1:
            # Version 1 could keep the only local source/import coordinates in
            # the index itself. Never discard them as though they were merely
            # derived summaries; orchestration must recover them first.
            from .history_origins import import_metadata
            from .session import read_registration

            data = read_registration(self.store.target) if self.store.target.path.exists() else {}
            for entry in self._index["sessions"].values():
                old_source = _source(entry["source"])
                record = data.get(old_source.harness, {})
                imports = import_metadata(record)["imports"]
                if (
                    entry.get("imported_cursor") is not None
                    and old_source.session_id not in imports
                ):
                    raise HistoryConflict(
                        "legacy import identities need recovery before conversion"
                    )
                if (
                    entry.get("history_context") is not None
                    and old_source.session_id not in imports
                    and not (
                        record.get("session_id") == old_source.session_id
                        and record.get("history_cwd")
                        and record.get("history_context")
                    )
                ):
                    raise HistoryConflict("legacy source location needs recovery before conversion")
        if self.pending_import is not None:
            raise HistoryConflict("native import needs verified recovery before another mutation")
        if source is not None:
            _source(asdict(source))
            if any(
                (e.provenance.harness, e.provenance.session_id)
                != (source.harness, source.session_id)
                for e in events
            ):
                raise HistoryConflict("portable provenance differs from its Native source")
        elif events or losses:
            raise HistoryConflict("collected events require an exact source")
        if any(event.event_id != canonical_event_id(event.provenance) for event in events):
            raise HistoryConflict("collected events have invalid portable identity")
        old = self._snapshot
        existing = old.events if old else ()
        merged = chronological_union(existing, events)
        identities = {event.event_id for event in existing}
        additions = tuple(event for event in merged if event.event_id not in identities)
        index = (
            copy.deepcopy(self._index)
            if self._index
            else {"version": 2, "sessions": {}, "losses": []}
        )
        # Keep loss identities; discard all obsolete progress and derived fields.
        records = {
            key: {
                field: copy.deepcopy(entry[field])
                for field in ("source", "source_losses", "projection_losses")
            }
            for key, entry in index["sessions"].items()
        }
        if source is not None:
            current = {item.reason: item.count for item in _losses([asdict(v) for v in losses])}
            previous = records.get(
                source.key, {"source": asdict(source), "source_losses": [], "projection_losses": []}
            )
            recorded = {item.reason: item.count for item in _losses(previous["source_losses"])}
            extra = tuple(
                LossCounter(reason, count - recorded.get(reason, 0))
                for reason, count in current.items()
                if count > recorded.get(reason, 0)
            )
            previous["source_losses"] = _merge_losses(_losses(previous["source_losses"]), extra)
            if projection_losses is not None:
                previous["projection_losses"] = _merge_losses((), tuple(projection_losses))
            # Zero counters need no source entry; this map retains loss identity,
            # not a registry of every conversation ever observed.
            if previous["source_losses"] or previous["projection_losses"]:
                records[source.key] = previous
            else:
                records.pop(source.key, None)
            index["losses"] = _merge_losses(_losses(index["losses"]), extra)
        files = dict(self._files)
        segments = [asdict(segment) for segment in old.segments] if old else []
        if additions:
            now = self.store.clock()
            if not isinstance(now, datetime) or now.tzinfo is None:
                raise _invalid("history publication clock must be timezone aware")
            day = now.astimezone(UTC).date().isoformat()
            if segments and day < max(_segment_name(item["name"])[0] for item in segments):
                raise HistoryConflict("history publication date moved backwards")
            for event in additions:
                line = encode_event(event)
                active = segments[-1] if segments else None
                if active and (
                    active["closed"]
                    or _segment_name(active["name"])[0] != day
                    or active["size"] + len(line) > self.store.environment.history_max_size
                ):
                    active["closed"] = True
                    active = None
                if active is None:
                    number = (
                        max(
                            (
                                _segment_name(v["name"])[1]
                                for v in segments
                                if _segment_name(v["name"])[0] == day
                            ),
                            default=0,
                        )
                        + 1
                    )
                    name = f"{day}.{number:03d}.jsonl"
                    active = {
                        "name": name,
                        "size": 0,
                        "sha256": _hash(b""),
                        "events": 0,
                        "closed": False,
                    }
                    segments.append(active)
                    files[name] = b""
                name = active["name"]
                if name not in files:
                    files[name] = (self.store.root / name).read_bytes()
                files[name] += line
                active.update(
                    size=len(files[name]),
                    sha256=_hash(files[name]),
                    events=active["events"] + 1,
                    closed=len(files[name]) >= self.store.environment.history_max_size,
                )
        index = {
            "version": 2,
            "event_count": len(merged),
            "segments": segments,
            "sessions": records,
            "losses": index["losses"],
        }
        if self.preview:
            self._files = files
            self._index = index
            self._snapshot = self.store._scan(files, index)
            return self._snapshot
        for name, raw in files.items():
            path = self.store.root / name
            if not path.exists() or path.read_bytes() != raw:
                _private_write(path, raw, exclusive=not path.exists())
        raw = _encode(index) + b"\n"
        if not self.store.index_path.exists() or self.store.index_path.read_bytes() != raw:
            _private_write(self.store.index_path, raw, exclusive=not self.store.index_path.exists())
        self._observation = self.store._observation()
        self._snapshot, self._index = self.store.snapshot(), index
        return self._snapshot


@dataclass(frozen=True)
class SyncRequest:
    timeout: float
    harness: str | None = None
    session_id: str | None = None
    dry_run: bool = False
    enable: bool = True
    expected_owner: RuntimeOwner | None = None
    expected_source: SourceIdentity | None = None
    require_owner: bool = False
    allow_empty: bool = False


@dataclass(frozen=True)
class SyncResult:
    direction: str
    source: SourceIdentity | None
    target_harness: str
    target_session_id: str | None
    revision: int
    added_count: int
    source_losses: tuple[LossCounter, ...]
    projection_losses: tuple[LossCounter, ...] | None
    warnings: tuple[str, ...]
    dry_run: bool
    changed: bool
    history_status: str
    would_materialize: bool = False
    native_missing: bool = False
    source_missing: bool = False
    history_pin: HistoryPin | None = None
    registration: dict | None = field(default=None, repr=False)

    def public(self) -> dict:
        """Only identities/counts/warnings, never portable contents or environment."""
        return {
            "direction": self.direction,
            "source_harness": self.source.harness if self.source else None,
            "source_session_id": self.source.session_id if self.source else None,
            "target_harness": self.target_harness,
            "target_session_id": self.target_session_id,
            "revision": self.revision,
            "added_count": self.added_count,
            "source_omissions": [asdict(value) for value in self.source_losses],
            "projection_omissions": (
                [asdict(value) for value in self.projection_losses]
                if self.projection_losses is not None
                else None
            ),
            "warnings": list(self.warnings),
            "dry_run": self.dry_run,
            "changed": self.changed,
            "history_status": self.history_status,
            "would_materialize": self.would_materialize,
            "native_missing": self.native_missing,
            "source_missing": self.source_missing,
        }


def _sync_guard(
    store: HistoryStore,
    data: dict | None,
    request: SyncRequest,
    adapters=None,
    captured_read_source: NativeSession | None = None,
) -> None:
    from .session import NativeSession, read_registration, same_registration

    actual = read_registration(store.target) if store.target.path.exists() else None
    if not same_registration(actual, data):
        raise HistoryConflict("registration changed during synchronization")
    expected = request.expected_owner
    if request.require_owner and expected is None:
        raise GitHarnessError(
            "uncertain_owner", "synchronization hook owner is unverified", ExitCode.UNCERTAIN
        )
    if expected is not None:
        if actual is None or actual["agent_id"] != expected.agent_id:
            raise HistoryConflict("synchronization belongs to another logical agent")
        sid = actual[actual["harness"]].get("session_id")
        current = SourceIdentity(actual["harness"], sid) if sid is not None else None
        original = (
            isinstance(captured_read_source, NativeSession)
            and captured_read_source.owner == expected
            and SourceIdentity(captured_read_source.harness, captured_read_source.session_id)
            == request.expected_source
            and captured_read_source.harness == actual["harness"]
        )
        if (request.expected_source != current and not original) or not expected.agent_id:
            raise HistoryConflict("synchronization hook has no exact current owner")


class _Synchronization:
    """Read Native data without locks, then merge under short selection serialization."""

    def __init__(
        self,
        store,
        adapters,
        environment,
        request,
        data,
        warning,
        before_materialize,
        read_dry_run,
        checkpoint_guard,
        captured_read_source,
        before_saved_context,
        poll=False,
    ):
        from .harnesses.base import clean_environment
        from .runtime import Budget

        self.store, self.adapters, self.request, self.data = store, adapters, request, data
        self.environment = clean_environment(adapters, environment)
        self.warning, self.before_materialize = warning, before_materialize
        self.before_saved_context = before_saved_context
        self.read_dry_run = request.dry_run if read_dry_run is None else read_dry_run
        self.checkpoint_guard, self.captured_read_source = checkpoint_guard, captured_read_source
        self.budget = Budget(request.timeout)
        self.poll = poll
        self.warnings, self.reads, self.missing = [], {}, set()
        self.raw_reads = {}
        self.origins = {}
        self.resolved_imports = set()
        self.recovered_imports = {}
        self.legacy_recovered = False
        self.recovered_legacy_pending = False
        self.agent_legacy_origins = ()
        self.was_enabled = store.index_path.exists()
        self.initial = store._scan(complete=False) or HistorySnapshot(0, 0, (), (), None, {}, ())
        self.saved = self.initial
        self.virtual = None
        self.current = None
        if data is not None:
            sid = data[data["harness"]].get("session_id")
            if sid is not None:
                self.current = SourceIdentity(data["harness"], sid)
        self.target_harness = request.harness or (data["harness"] if data else None)
        if self.target_harness is None:
            raise _invalid("a synchronization target harness is required")
        self.guard()

    def selection_guard(self):
        _sync_guard(self.store, self.data, self.request, self.adapters, self.captured_read_source)

    def guard(self):
        self.selection_guard()
        if self.checkpoint_guard is not None:
            self.checkpoint_guard()

    def warn(self, message):
        if message not in self.warnings:
            self.warnings.append(message)
            if self.warning is not None:
                self.warning(message)

    def adapter(self, harness):
        adapter = self.adapters.get(harness)
        if adapter is None or adapter.name != harness:
            raise GitHarnessError(
                "unsupported", "history harness is unsupported", ExitCode.UNSUPPORTED
            )
        return adapter

    def native(self, source):
        from .session import (
            NativeSession,
            current_session,
            native_session,
            retained_native_sessions,
        )

        original = self.captured_read_source
        if original is not None and source == SourceIdentity(original.harness, original.session_id):
            return original
        if source == self.current:
            if self.request.expected_owner is None:
                try:
                    return current_session(
                        self.store.target,
                        self.adapters,
                        self.budget.remaining(),
                        data=self.data,
                        environment=self.environment,
                    )
                except (OSError, ValueError, GitHarnessError):
                    pass  # A persisted read needs no live recipient or previous process.
            return native_session(self.store.target, self.data, self.request.expected_owner)
        from .history_origins import distinct

        known = distinct(
            self.data_origin(previous)
            for previous in retained_native_sessions(
                self.store.target, source.harness, source.session_id
            )
        )
        if len(known) > 1:
            raise HistoryConflict("saved Native source has ambiguous read locations")
        return (
            known[0]
            if known
            else NativeSession(
                source.harness, source.session_id, self.store.target.launch_directory
            )
        )

    def read(self, source, *, native=None):
        import subprocess

        from .harnesses.base import (
            MissingHistory,
            ReadHistoryRequest,
            ReadHistoryResult,
            Unsupported,
        )
        from .session import NativeSession

        if source.key in self.reads:
            return self.reads[source.key]
        self.guard()
        expected = native or self.native(source)
        try:
            result = self.adapter(source.harness).read_history(
                ReadHistoryRequest(
                    expected,
                    self.budget.remaining(),
                    None,
                    self.read_dry_run,
                    allow_empty=bool(
                        self.request.allow_empty
                        and self.request.expected_owner
                        and self.request.expected_source == source
                    ),
                    poll=self.poll,
                    cache=self.store.read_cache if self.poll else None,
                )
            )
        except (OSError, subprocess.SubprocessError) as error:
            raise GitHarnessError(
                "native_history_unavailable", "native history could not be read", ExitCode.UNCERTAIN
            ) from error
        except (ValueError, TypeError) as error:
            raise HistoryConflict("native history could not be validated") from error
        self.guard()
        self.raw_reads[source.key] = result
        previous = self.store._collection_cache
        imported = self.data.get(source.harness, {}).get("history_import") if self.data else None
        if (
            self.poll
            and previous is not None
            and previous[0] == source
            and previous[1] is result
            and previous[2] == imported
            and previous[3] == self.store._observation()
        ):
            self.reads[source.key] = previous[4]
            return previous[4]  # Identical immutable input and saved union already validated.
        if isinstance(result, Unsupported):
            raise GitHarnessError(
                "unsupported", "native history reading is unsupported", ExitCode.UNSUPPORTED
            )
        if not isinstance(result, (ReadHistoryResult, MissingHistory)):
            raise HistoryConflict("native history adapter returned an invalid result")
        actual = result.session
        if (
            not isinstance(actual, NativeSession)
            or (actual.harness, actual.session_id) != (source.harness, source.session_id)
            or not isinstance(actual.launch_directory, Path)
            or not actual.launch_directory.is_absolute()
            or actual.launch_directory.resolve() != actual.launch_directory
            or (
                (
                    expected.owner is not None
                    or expected.history_context is not None
                    or expected.history_path is not None
                )
                and actual.launch_directory != expected.launch_directory
            )
        ):
            raise HistoryConflict("native history result has another source or launch target")
        if expected.history_context is not None or expected.history_path is not None:
            normalized = self.data_origin(expected)
            observed = self.data_origin(actual)
            if (
                expected.history_context is not None
                and (
                    normalized.history_context is None
                    or normalized.history_context != observed.history_context
                )
            ) or (
                expected.history_path is not None
                and normalized.history_path != observed.history_path
            ):
                raise HistoryConflict("native history result changed its captured read location")
        if isinstance(result, MissingHistory):
            self.missing.add(source.key)
        else:
            if not isinstance(result.events, tuple) or not isinstance(result.cursor, NativeCursor):
                raise HistoryConflict("native history has invalid portable records")
            _cursor_record(result.cursor)  # Adapter-local RAM position, never saved.
            if (result.cursor.harness, result.cursor.session_id) != (
                source.harness,
                source.session_id,
            ):
                raise HistoryConflict("native history iterator identifies another source")
            events = chronological_union(result.events)
            for event in events:
                if (
                    (event.provenance.harness, event.provenance.session_id)
                    != (source.harness, source.session_id)
                    or event.event_id != canonical_event_id(event.provenance)
                    or event.provenance.record_index >= result.cursor.record_count
                ):
                    raise HistoryConflict("native history has invalid portable provenance")
            _losses([asdict(value) for value in result.losses])
            result = replace(result, events=events)
        self.reads[source.key] = result
        return result

    def unavailable(self, source):
        if self.before_saved_context is not None and self.initial.events:
            _links(self.initial.events)
            self.before_saved_context(source)  # Caller prompts only after this operation exits.
        self.missing.add(source.key)
        self.warn("Latest Native data is unavailable; saved history is not current context.")

    def publish(self, source, result, *, projection_losses=None):
        from .session import mutation_lock

        self.guard()
        self.origins[source.key] = result.session
        previous = self.store._collection_cache
        imported = self.data.get(source.harness, {}).get("history_import") if self.data else None
        events = self.exported(source, result)
        if self.request.dry_run:
            if self.virtual is None:
                self.virtual = HistoryWriter(
                    self.store, preview=True, recovered_pending=self.recovered_legacy_pending
                )
            self.saved = self.virtual.collect(
                source, events, losses=result.losses, projection_losses=projection_losses
            )
            return
        with (
            self.store.writer(
                create=self.request.enable,
                timeout=self.budget.remaining(),
                guard=self.selection_guard,
            ) as writer,
            mutation_lock(self.store.target, self.budget.remaining()),
        ):
            self.selection_guard()
            if (
                self.poll
                and previous is not None
                and previous[0] == source
                and previous[4] is result
                and previous[2] == imported
                and previous[3] == self.store._observation()
            ):
                self.saved = writer.snapshot
            else:
                identity = self.import_for(source)
                if identity is not None:
                    current = writer.snapshot
                    if not set(identity["canonical"]) <= {
                        event.event_id for event in (current.events if current is not None else ())
                    }:
                        raise HistoryConflict("imported context has no saved canonical originals")
                self.saved = writer.collect(
                    source, events, losses=result.losses, projection_losses=projection_losses
                )
            if self.poll:
                # Bind only the union observed while this save remains serialized.
                self.store._collection_cache = (
                    source,
                    self.raw_reads.get(source.key),
                    imported,
                    self.store._observation(),
                    result,
                )

    def receiving_context(self, source, metadata):
        """Classify explicit receiving intent; copied locations confer no local binding."""
        from .session import current_session, retained_native_sessions

        if (
            self.request.harness is None
            or (
                self.request.session_id is not None
                and source == SourceIdentity(self.target_harness, self.request.session_id)
            )
            or self.request.expected_source is not None
            or not self.initial.events
        ):
            return False, None
        known = retained_native_sessions(self.store.target, source.harness, source.session_id)
        if any(native.launch_directory == self.store.target.launch_directory for native in known):
            return False, None  # Same-context recovery/known materialization keeps its guards.
        if source == self.current:
            try:
                native = current_session(
                    self.store.target,
                    self.adapters,
                    self.budget.remaining(),
                    data=self.data,
                    environment=self.environment,
                    _use_saved_origins=False,
                )
                return True, native  # Actual receiving association wins over copied hints.
            except GitHarnessError as error:
                if error.code != "native_unavailable":
                    raise  # Invalid Native data/target/selection is not a snapshot fallback.
        if (
            metadata
            and metadata["unresolved"] is not None
            and source.harness not in self.resolved_imports
        ):
            raise HistoryConflict("Native import outcome is unresolved; do not repeat its creation")
        self.missing.add(source.key)
        self.warn(
            "Using saved portable history in the receiving context; "
            "latest source data was not collected."
        )
        return True, None

    def collect(self, source):
        from .harnesses.base import MissingHistory
        from .history_origins import import_metadata, native_location

        metadata = import_metadata(self.data.get(source.harness, {})) if self.data else None
        pending = metadata["unresolved"] if metadata else None
        candidate = pending is not None and pending["candidate"] == source.session_id
        identity = self.import_for(source)
        if candidate or identity is not None:
            location = identity["location"] if identity is not None else pending["location"]
            if (
                self.request.expected_source is not None
                or Path(location["cwd"]) == self.store.target.launch_directory
            ):
                native = self.native(source)  # Preserve captured/current SDK coordinates.
            else:
                # Exact materialization readback precedes caller-cwd relocation hints.
                # Coordinates grant no discovery or process authority.
                from .session import NativeSession

                native = NativeSession(
                    source.harness,
                    source.session_id,
                    Path(location["cwd"]),
                    history_context=location["context"],
                    history_path=Path(location["path"]) if location["path"] is not None else None,
                )
        else:
            receiving, native = self.receiving_context(source, metadata)
            if receiving and native is None:
                return
        try:
            result = self.read(source, native=native)
        except GitHarnessError as error:
            if (
                error.code != "native_history_unavailable"
                or self.request.expected_source is not None
                or candidate
                or not self.initial.events
            ):
                raise
            self.unavailable(source)
            return
        if isinstance(result, MissingHistory):
            if candidate:
                raise HistoryConflict("known Native import candidate history is missing")
            if self.request.expected_source is not None:
                if (
                    result.reason != "empty"
                    or not self.request.allow_empty
                    or self.initial.events
                    or self.initial.losses
                    or self.initial.pending_import
                    or self.import_for(source) is not None
                ):
                    raise HistoryConflict(
                        "captured Native history is missing; final collection failed"
                    )
            elif result.reason != "empty":
                self.unavailable(source)
            return
        if candidate:
            copied = self.import_for(source)
            if copied is None:
                by_id = {event.event_id: event for event in self.initial.events}
                if not set(pending["canonical"]) <= by_id.keys():
                    raise HistoryConflict("known Native import has no saved canonical originals")
                expected = tuple(by_id[identity] for identity in pending["canonical"])
                if tuple(_payload_digest(event) for event in result.events) != tuple(
                    _payload_digest(event) for event in expected
                ):
                    raise HistoryConflict(
                        "known Native import cannot yet verify its copied-event identities"
                    )
                copied = {
                    "canonical": pending["canonical"],
                    "native": {event.event_id: _payload_digest(event) for event in result.events},
                    "location": native_location(self.data_origin(result.session)),
                }
                self.recovered_imports[(source.harness, source.session_id)] = copied
            observed = {event.event_id: _payload_digest(event) for event in result.events}
            if copied["canonical"] == pending["canonical"] and all(
                observed.get(identity) == digest for identity, digest in copied["native"].items()
            ):
                self.resolved_imports.add(source.harness)
        self.publish(source, result)

    def import_for(self, source):
        from .history_origins import import_identity

        recovered = self.recovered_imports.get((source.harness, source.session_id))
        return recovered or (
            import_identity(self.data.get(source.harness, {}), source.session_id)
            if self.data
            else None
        )

    def exported(self, source, result):
        identity = self.import_for(source)
        if not identity:
            return result.events
        saved_ids = {event.event_id for event in self.saved.events}
        if not set(identity["canonical"]) <= saved_ids:
            raise HistoryConflict("imported context has no saved canonical originals")
        from .history_origins import native_location

        observed = native_location(self.data_origin(result.session))
        location = identity["location"]
        if (
            observed["cwd"] != location["cwd"]
            or (location["path"] is not None and observed["path"] != location["path"])
            or (
                location["path"] is None
                and location["context"] is not None
                and observed["context"] != location["context"]
            )
        ):
            raise HistoryConflict(
                "imported event identities belong to another Native source location"
            )
        copied = identity["native"]
        own = []
        for event in result.events:
            if event.event_id not in copied:
                own.append(event)
            elif copied[event.event_id] != _payload_digest(event):
                raise HistoryConflict("imported Native event identity changed its contents")
        return tuple(own)

    def covered(self, source):
        from .harnesses.base import MissingHistory

        result = self.reads.get(source.key)
        if result is None or isinstance(result, MissingHistory):
            return False
        identity = self.import_for(source)
        imported = set(identity["canonical"]) if identity else set()
        copied = set(identity["native"]) if imported else set()
        if not copied <= {event.event_id for event in result.events}:
            return False  # A prior copy is not proof of the selected Native context today.
        available = imported | {
            event.event_id for event in result.events if event.event_id not in copied
        }
        return {event.event_id for event in self.saved.events} <= available

    def save_data(self, update):
        from .session import atomic_json, mutation_lock, read_registration, validate_registration

        self.guard()
        with mutation_lock(self.store.target, self.budget.remaining()):
            self.selection_guard()
            latest = (
                read_registration(self.store.target) if self.store.target.path.exists() else None
            )
            data = update(copy.deepcopy(latest))
            validate_registration(data)
            if data != latest:
                self.store.target.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                atomic_json(self.store.target.path, data)
            self.data = data
            sid = data[data["harness"]].get("session_id")
            self.current = SourceIdentity(data["harness"], sid) if sid else None

    def data_origin(self, native):
        """Reuse the owning pure/data preparation seam, outside publication locks."""
        prepare = getattr(self.adapter(native.harness), "prepare_read_origin", None)
        if not callable(prepare):
            return native
        prepared, recheck = prepare(native, self.store.target, self.budget.remaining())
        if prepared is None:
            # Legacy proof bytes remain on disk for conversion; never export
            # their process/boot contents as a replacement read authority.
            return replace(native, history_context=None)
        if (
            not callable(recheck)
            or replace(prepared, history_context=native.history_context) != native
        ):
            raise HistoryConflict("Native source-data preparation changed its association")
        recheck()
        return prepared

    def save_import(self, value, *, native=None):
        from . import history_origins
        from .session import _new_id

        if native is not None:
            native = self.data_origin(native)

        def update(data):
            if data is None:
                data = {"agent_id": _new_id(None), "harness": self.target_harness}
            record = dict(data.get(self.target_harness, {}))
            if native is not None:
                # This is the actual returned inactive destination, never a
                # fabricated session or an action-owner publication.
                record = history_origins.retain_previous({"session_id": native.session_id}, record)
            record["history_import"] = _encode(value).decode("utf-8")
            history_origins.import_metadata(record)
            data[self.target_harness] = record
            if native is not None:
                data = history_origins.preserve(self.store.target, native, data=data)
            return data

        self.save_data(update)

    def verify_import(self, source, result, expected, projection, losses):
        from .harnesses.base import MissingHistory

        if isinstance(result, MissingHistory) or result.projection != projection:
            raise HistoryConflict("Native import readback has no exact canonical projection")
        if not losses and tuple(_payload_digest(event) for event in result.events) != tuple(
            _payload_digest(event) for event in expected
        ):
            raise HistoryConflict("Native import readback changed portable contents")
        if (result.session.harness, result.session.session_id) != (
            source.harness,
            source.session_id,
        ):
            raise HistoryConflict("Native import readback identifies another destination")

    def materialize(self, previous):
        import subprocess

        from .harnesses.base import (
            ReadHistoryResult,
            Unsupported,
            WriteHistoryRequest,
            WriteHistoryResult,
        )
        from .history_origins import import_metadata, native_location
        from .session import NativeSession

        metadata = (
            import_metadata(self.data.get(self.target_harness, {}))
            if self.data
            else {"imports": {}, "unresolved": None}
        )
        if self.target_harness in self.resolved_imports:
            metadata["unresolved"] = None
        for (harness, sid), recovered in self.recovered_imports.items():
            if harness == self.target_harness:
                metadata["imports"][sid] = recovered
        if metadata["unresolved"] is not None:
            raise HistoryConflict("Native import outcome is unresolved; do not repeat its creation")
        if previous is not None:
            identity = self.import_for(previous)
            observed = self.reads.get(previous.key)
            if identity is not None and (
                not isinstance(observed, ReadHistoryResult)
                or not set(identity["native"]) <= {event.event_id for event in observed.events}
            ):
                raise HistoryConflict(
                    "copied context is absent or unavailable in the selected Native branch; "
                    "no automatic import"
                )
        expected = self.saved.events
        projection = self.saved.boundary
        if any(event.provenance.harness != self.target_harness for event in expected):
            self.warn(
                "Resuming transferred history can send prior contents to its provider. "
                "Review privacy and costs."
            )
        if self.before_materialize is not None:
            self.before_materialize(self.saved.source, previous, copy.deepcopy(self.data))
        else:
            from .launch import guard

            guard(
                self.store.target,
                self.data,
                self.adapters,
                self.budget.remaining(),
                (self.target_harness, previous.session_id if previous else None),
                store=self.store,
            )
        self.guard()
        if self.request.dry_run:
            self.warn("Destination losses are assessed after verified materialization.")
            return self.finish("materialize", None, projection_losses=None, would_materialize=True)
        attempt = {
            "canonical": [event.event_id for event in expected],
            "candidate": None,
            "location": None,
        }
        metadata["unresolved"] = attempt
        # Durable before the call: process death inside Native creation cannot
        # turn an unknown outcome into an automatic second creation next run.
        self.save_import(metadata)
        try:
            written = self.adapter(self.target_harness).write_history(
                WriteHistoryRequest(
                    self.store.target.launch_directory,
                    self.environment,
                    expected,
                    projection,
                    self.budget.remaining(),
                )
            )
        except (OSError, subprocess.SubprocessError, ValueError, TypeError) as error:
            raise GitHarnessError(
                "native_import_uncertain",
                "Native import outcome is unknown; do not repeat it",
                ExitCode.UNCERTAIN,
            ) from error
        if isinstance(written, Unsupported):

            def definite_failure(data):
                if metadata["imports"]:
                    data[self.target_harness]["history_import"] = _encode(
                        {"imports": metadata["imports"], "unresolved": None}
                    ).decode("utf-8")
                else:
                    data[self.target_harness].pop("history_import", None)
                if not data[self.target_harness]:
                    data.pop(self.target_harness)
                    if data["harness"] == self.target_harness:
                        # No original descriptor existed; this empty addressing
                        # cannot claim a Native session. Leave no false success.
                        return None
                return data

            # Native Unsupported attests definite noncreation. Preserve an old
            # descriptor, or remove only our still-exact newly-created marker.
            self.clear_definite_import(definite_failure)
            raise GitHarnessError(
                "unsupported",
                written.reason,
                ExitCode.UNSUPPORTED,
                user_message=written.user_message,
            )
        if not isinstance(written, WriteHistoryResult) or not isinstance(
            written.session, NativeSession
        ):
            raise GitHarnessError(
                "native_import_uncertain", "Native import was not verified", ExitCode.UNCERTAIN
            )
        source = SourceIdentity(written.session.harness, written.session.session_id)
        _source(asdict(source))
        if (
            source.harness != self.target_harness
            or written.projection != projection
            or not written.session.launch_directory.is_absolute()
            or written.session.launch_directory != self.store.target.launch_directory
            or source.key in self.reads
        ):
            raise HistoryConflict("Native writer returned a reused or different destination")
        attempt.update(
            candidate=source.session_id, location=native_location(self.data_origin(written.session))
        )
        # Save known actual identity even if later validation/readback fails.
        if written.verified is not True:
            self.save_import(metadata, native=written.session)
            raise GitHarnessError(
                "native_import_uncertain", "Native import was not verified", ExitCode.UNCERTAIN
            )
        _losses([asdict(loss) for loss in written.losses])
        copied = written.imported_events
        if copied is not None:
            copied = chronological_union(copied)
            for event in copied:
                if (event.provenance.harness, event.provenance.session_id) != (
                    source.harness,
                    source.session_id,
                ) or event.event_id != canonical_event_id(event.provenance):
                    raise HistoryConflict(
                        "Native import readback has invalid copied-event identities"
                    )
            metadata["imports"][source.session_id] = {
                "canonical": attempt["canonical"],
                "native": {event.event_id: _payload_digest(event) for event in copied},
                "location": native_location(self.data_origin(written.session)),
            }
        self.save_import(metadata, native=written.session)
        result = self.read(source, native=written.session)
        if copied is None:
            # Compatibility for an owning writer with no exact copied-ID return
            # is limited to complete lossless readback of the requested events.
            if written.losses:
                raise HistoryConflict("Native writer did not return exact copied-event identities")
            self.verify_import(source, result, expected, projection, ())
            copied = result.events
            metadata["imports"][source.session_id] = {
                "canonical": attempt["canonical"],
                "native": {event.event_id: _payload_digest(event) for event in copied},
                "location": native_location(self.data_origin(result.session)),
            }
        observed = {event.event_id: _payload_digest(event) for event in result.events}
        if any(observed.get(event.event_id) != _payload_digest(event) for event in copied):
            raise HistoryConflict("Native import readback differs from its created projection")
        metadata["unresolved"] = None
        self.save_import(metadata, native=result.session)
        self.origins[source.key] = result.session
        # The first later read may already contain a new own turn; only the
        # exact created projection's IDs are excluded from collection.
        self.publish(source, result, projection_losses=written.losses)
        return self.finish("materialize", source, projection_losses=written.losses)

    def clear_definite_import(self, update):
        from .session import atomic_json, mutation_lock, read_registration

        self.guard()
        with mutation_lock(self.store.target, self.budget.remaining()):
            self.selection_guard()
            latest = read_registration(self.store.target)
            restored = update(copy.deepcopy(latest))
            if restored is None:
                self.store.target.path.unlink()
            else:
                atomic_json(self.store.target.path, restored)
            self.data = restored

    def finish(self, direction, target, *, projection_losses=(), would_materialize=False):
        if (
            not self.request.dry_run
            and self.request.expected_source is None
            and self.data is not None
            and self.origins
        ):
            from .history_origins import import_metadata, retain

            origins = tuple(self.data_origin(native) for native in self.origins.values())

            def update(data):
                for harness in self.resolved_imports:
                    metadata = import_metadata(data[harness])
                    metadata["unresolved"] = None
                    for (name, sid), recovered in self.recovered_imports.items():
                        if name == harness:
                            metadata["imports"][sid] = recovered
                    data[harness]["history_import"] = _encode(metadata).decode("utf-8")
                for native in origins:
                    data = retain(data, native)
                return data

            self.save_data(update)
        self.guard()
        if (
            not self.request.dry_run
            and self.legacy_recovered
            and self.store.target.runtime_directory.exists()
        ):
            from .history_origins import retire_legacy
            from .session import mutation_lock

            with mutation_lock(self.store.target, self.budget.remaining()):
                self.selection_guard()
                retire_legacy(self.store.target)
        if not self.request.dry_run and self.legacy_recovered and self.store.runtime.exists():
            from .session import mutation_lock

            with (
                self.store.writer(create=self.request.enable, timeout=self.budget.remaining()),
                mutation_lock(self.store.target, self.budget.remaining()),
            ):
                self.selection_guard()
                self.store.retire_legacy()
        snapshot = self.saved
        if self.store._scan_cache is None or self.store._scan_cache[1] is not snapshot:
            _links(snapshot.events)
        pin = self.store.pin()
        return SyncResult(
            direction,
            snapshot.source or self.current,
            self.target_harness,
            target.session_id if target else None,
            snapshot.revision,
            len(snapshot.events) - len(self.initial.events),
            snapshot.losses,
            projection_losses,
            tuple(self.warnings),
            self.request.dry_run,
            snapshot.events != self.initial.events
            or snapshot.losses != self.initial.losses
            or would_materialize
            or not self.was_enabled,
            "enabled" if self.store.index_path.exists() else "would_enable",
            would_materialize,
            bool(target and target.key in self.missing),
            bool(self.missing),
            pin,
            copy.deepcopy(self.data),
        )

    def recover_legacy(self):
        """Recover old source/import data before retiring its progress representation."""
        from .harnesses.base import MissingHistory
        from .history_origins import distinct, import_metadata, legacy_sources, retain
        from .session import NativeSession, _new_id, retained_native_sessions

        self.agent_legacy_origins = distinct(
            self.data_origin(native) for native in legacy_sources(self.store.target)
        )
        identities = set()
        for native in self.agent_legacy_origins:
            identity = (native.harness, native.session_id)
            if identity in identities:
                raise HistoryConflict("legacy Native source has ambiguous profile locations")
            identities.add(identity)
        index = self.store._index()
        entries = {}
        if index and index.get("version") == 1:
            entries.update(index["sessions"])
        local = None
        if self.store.local_path.exists():
            local = _decode(_read_regular(self.store.local_path))
            _shape(local, {"version", "shared_sha256", "boundary", "canonical_sha256", "sessions"})
            if local.get("version") != 1 or not isinstance(local.get("sessions"), dict):
                raise HistoryConflict("legacy source coordinates cannot be recovered")
            entries.update(local["sessions"])
        pending = self.store._pending()
        if not entries and pending is None and not self.agent_legacy_origins:
            self.legacy_recovered = True
            return
        # Only recovery interprets the old saved prefix. Physical event bytes
        # remain unchanged even when the new presentation sorts late arrivals.
        physical = self.store._scan(complete=False, physical=True)
        events = physical.events if physical else ()
        if local and any(value.get("imported_cursor") is not None for value in entries.values()):
            boundary = _boundary(local["boundary"])
            prefix = events[: boundary.event_count]
            if (
                len(prefix) != boundary.event_count
                or boundary.last_event_id != (prefix[-1].event_id if prefix else None)
                or _hash(b"".join(encode_event(event) for event in prefix))
                != local["canonical_sha256"]
            ):
                raise HistoryConflict(
                    "legacy import identity has a different saved canonical prefix"
                )
        updates, imports = list(self.agent_legacy_origins), {}
        for value in entries.values():
            source = _source(value["source"])
            context = value.get("history_context")
            imported = value.get("imported_cursor")
            if context is None and imported is None:
                continue  # No non-derivable location or import identity to move.
            known = retained_native_sessions(self.store.target, source.harness, source.session_id)
            match = [native for native in known if native.history_context == context]
            if len(match) > 1:
                raise HistoryConflict("legacy Native source location is ambiguous")
            native = (
                match[0]
                if match
                else NativeSession(
                    source.harness,
                    source.session_id,
                    self.store.target.launch_directory,
                    history_context=context,
                )
            )
            result = self.read(source, native=native)
            if isinstance(result, MissingHistory):
                raise HistoryConflict("legacy Native source is missing; retain its recovery data")
            location = self.data_origin(result.session)
            updates.append(location)
            if imported is not None:
                cursor = _cursor(imported)
                projection = _boundary(value["projection"])
                prefix = events[: projection.event_count]
                if len(prefix) != projection.event_count or projection.last_event_id != (
                    prefix[-1].event_id if prefix else None
                ):
                    raise HistoryConflict(
                        "legacy import does not identify a saved canonical prefix"
                    )
                imports[(source.harness, source.session_id)] = self.recover_copied_ids(
                    source,
                    result,
                    cursor,
                    projection,
                    prefix,
                    _losses(value.get("projection_losses", [])),
                )
        if pending is not None:
            # Pending creation has a separate exact readback recovery below;
            # never reinterpret it as an ordinary empty source or re-create it.
            self.recover_pending(pending, events, updates, imports)
            self.recovered_legacy_pending = True
        if not updates and not imports:
            self.legacy_recovered = True
            return
        if self.request.dry_run:
            self.recovered_imports.update(imports)
            self.origins.update({SourceIdentity(n.harness, n.session_id).key: n for n in updates})
            return

        def update(data):
            if data is None:
                first = updates[0]
                data = {
                    "agent_id": _new_id(None),
                    "harness": first.harness,
                    first.harness: {"session_id": first.session_id},
                }
            for native in updates:
                data = retain(data, native)
            for (harness, sid), imported in imports.items():
                metadata = import_metadata(data[harness])
                previous = metadata["imports"].get(sid)
                if previous is not None and previous != imported:
                    raise HistoryConflict("legacy import conflicts with a known saved identity")
                metadata["imports"][sid] = imported
                data[harness]["history_import"] = _encode(metadata).decode("utf-8")
            return data

        self.save_data(update)
        self.recovered_imports.update(imports)
        self.origins.update({SourceIdentity(n.harness, n.session_id).key: n for n in updates})
        if pending is not None:
            # The exact known candidate and copied IDs are now durable in the
            # descriptor before removing the old intent. No Native write ran.
            from .session import mutation_lock

            with (
                self.store.writer(create=self.request.enable, timeout=self.budget.remaining()),
                mutation_lock(self.store.target, self.budget.remaining()),
            ):
                self.selection_guard()
                if self.store._pending() != pending:
                    raise HistoryConflict("legacy pending import changed during readback")
                self.store.import_path.unlink()
                _fsync_directory(self.store.runtime)
        self.legacy_recovered = True

    def recover_copied_ids(self, source, full, cursor, projection, expected, losses):
        from .harnesses.base import ReadHistoryRequest, ReadHistoryResult
        from .history_origins import native_location

        _cursor_record(cursor)
        if (cursor.harness, cursor.session_id) != (source.harness, source.session_id):
            raise HistoryConflict("legacy copied prefix identifies another Native source")
        self.guard()
        suffix = self.adapter(source.harness).read_history(
            ReadHistoryRequest(full.session, self.budget.remaining(), cursor, self.read_dry_run)
        )
        self.guard()
        if (
            not isinstance(suffix, ReadHistoryResult)
            or suffix.cursor != full.cursor
            or (suffix.session.harness, suffix.session.session_id)
            != (source.harness, source.session_id)
        ):
            raise HistoryConflict("legacy Native source changed during import identity recovery")
        suffix_ids = {event.event_id for event in suffix.events}
        if not suffix_ids <= {event.event_id for event in full.events}:
            raise HistoryConflict("legacy suffix has unknown copied-event identities")
        copied = tuple(event for event in full.events if event.event_id not in suffix_ids)
        if not losses and tuple(_payload_digest(event) for event in copied) != tuple(
            _payload_digest(event) for event in expected
        ):
            raise HistoryConflict("legacy imported context changed before recovery")
        return {
            "canonical": [event.event_id for event in expected],
            "native": {event.event_id: _payload_digest(event) for event in copied},
            "location": native_location(self.data_origin(full.session)),
        }

    def recover_pending(self, pending, events, updates, imports):
        from .harnesses.base import MissingHistory

        projection = _boundary(pending["boundary"])
        expected = events[: projection.event_count]
        if len(expected) != projection.event_count or projection.last_event_id != (
            expected[-1].event_id if expected else None
        ):
            raise HistoryConflict("legacy pending import has another canonical context")
        candidate = pending.get("candidate")
        if candidate is None:
            if self.request.harness != pending["harness"] or self.request.session_id is None:
                raise HistoryConflict(
                    "Native import outcome is unknown; do not repeat its creation"
                )
            source = SourceIdentity(pending["harness"], self.request.session_id)
            native = self.native(source)
            losses = ()
        else:
            source = _source(candidate["source"])
            if source.harness != pending["harness"] or candidate.get("verified") is not True:
                raise HistoryConflict("legacy Native import candidate is not exact")
            native = self.native(source)
            native = replace(
                native,
                owner=None,
                endpoints={},
                runtime_context=None,
                history_context=candidate.get("history_context"),
            )
            losses = _losses(candidate["losses"])
        result = self.read(source, native=native)
        if isinstance(result, MissingHistory):
            raise HistoryConflict("legacy Native import readback is missing; retain its intent")
        evidence = getattr(self.adapter(source.harness), "legacy_import_evidence", None)
        if not callable(evidence):
            raise HistoryConflict("legacy Native import has no supported prefix recovery")
        cursor, recorded_projection = evidence(native, self.budget.remaining())
        if recorded_projection != projection:
            raise HistoryConflict("legacy Native import has another recorded projection")
        imports[(source.harness, source.session_id)] = self.recover_copied_ids(
            source, result, cursor, projection, expected, losses
        )
        updates.append(self.data_origin(result.session))

    def execute(self):
        if self.request.expected_source is None:
            self.recover_legacy()
        elif self.store._pending() is not None:
            raise HistoryConflict("legacy Native import needs recovery outside a managed tick")
        if self.request.expected_source is not None:
            self.collect(self.request.expected_source)
            return self.finish("checkpoint", self.request.expected_source)
        sources = []
        if self.data is not None:
            for name, value in self.data.items():
                if name not in {"agent_id", "harness", "tmux", "triggers"} and value.get(
                    "session_id"
                ):
                    sources.append(SourceIdentity(name, value["session_id"]))
        from .session import retained_native_sessions

        for native in retained_native_sessions(self.store.target):
            source = SourceIdentity(native.harness, native.session_id)
            if source not in sources:
                sources.append(source)
        if self.request.session_id is not None:
            chosen = SourceIdentity(self.target_harness, self.request.session_id)
            if chosen not in sources:
                sources.append(chosen)
        else:
            record = self.data.get(self.target_harness, {}) if self.data else {}
            chosen = (
                SourceIdentity(self.target_harness, record["session_id"])
                if record.get("session_id")
                else None
            )
        for source in sources:
            self.collect(source)
        if self.request.harness is not None and self.saved.events:
            if chosen is not None and (
                self.covered(chosen)
                or self.request.session_id is not None
                and chosen.key not in self.missing
            ):
                return self.finish("reuse", chosen)
            return self.materialize(chosen)
        if not self.request.dry_run and not self.store.index_path.exists():
            self.guard()
            with self.store.writer(
                create=self.request.enable, timeout=self.budget.remaining()
            ) as writer:
                self.selection_guard()
                self.saved = writer.collect(None, ())
        return self.finish("checkpoint" if self.saved.events else "no_history", chosen)


def synchronize(
    store: HistoryStore,
    adapters: Mapping[str, Harness],
    environment: Mapping[str, str],
    request: SyncRequest,
    *,
    warning: Callable[[str], None] | None = None,
    before_materialize: Callable[[SourceIdentity | None, SourceIdentity | None, dict | None], None]
    | None = None,
    _read_dry_run: bool | None = None,
    _checkpoint_guard: Callable[[], None] | None = None,
    _captured_read_source: NativeSession | None = None,
    _before_saved_context: Callable[[SourceIdentity], None] | None = None,
    _poll: bool = False,
) -> SyncResult:
    """Shared command/run synchronization, with exact read-only preview semantics."""
    from .session import NativeSession, read_registration

    if (
        type(request.timeout) not in {float, int}
        or not math.isfinite(request.timeout)
        or request.timeout <= 0
        or type(request.dry_run) is not bool
        or type(request.enable) is not bool
        or type(request.require_owner) is not bool
        or type(request.allow_empty) is not bool
        or type(_poll) is not bool
        or (_read_dry_run is not None and type(_read_dry_run) is not bool)
    ):
        raise _invalid("synchronization requires valid explicit options")
    if _captured_read_source is not None:
        if (
            not isinstance(_captured_read_source, NativeSession)
            or _captured_read_source.owner is None
            or _captured_read_source.owner != request.expected_owner
            or SourceIdentity(_captured_read_source.harness, _captured_read_source.session_id)
            != request.expected_source
            or not callable(_checkpoint_guard)
            or request.enable
            or request.dry_run
        ):
            raise _invalid("captured checkpoint needs its original source and selection guard")
        _checkpoint_guard()
    data = read_registration(store.target) if store.target.path.exists() else None
    if not request.enable and not store.index_path.exists() and not store.journal.exists():
        pin = store.pin()  # Validate disabled state without creating a lease/marker.
        if pin.index_sha256 is not None:
            raise HistoryConflict("history became enabled during disabled planning")
        harness = request.harness or (data["harness"] if data else "")
        return SyncResult(
            "disabled",
            None,
            harness,
            None,
            0,
            0,
            (),
            (),
            (),
            request.dry_run,
            False,
            "disabled",
            history_pin=pin,
        )
    _sync_guard(store, data, request, adapters, _captured_read_source)
    # Complete only an existing old save, under the short store lock. Native
    # reads and receiving creation never run inside this context.
    if not request.dry_run:
        with store.writer(
            create=request.enable,
            timeout=request.timeout,
            guard=lambda: _sync_guard(store, data, request, adapters, _captured_read_source),
        ):
            pass
    return _Synchronization(
        store,
        adapters,
        environment,
        request,
        data,
        warning,
        before_materialize,
        _read_dry_run,
        _checkpoint_guard,
        _captured_read_source,
        _before_saved_context,
        _poll,
    ).execute()
