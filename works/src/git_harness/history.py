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
import shutil
import tempfile
import uuid
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager, suppress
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


def chronological_union(*sources: tuple[PortableEvent, ...]) -> tuple[PortableEvent, ...]:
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
        return (origin.harness, origin.session_id, origin.record_index,
                -1 if origin.block_index is None else origin.block_index, event.event_id)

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
                call = calls.get((event.provenance.harness, event.provenance.session_id,
                                  event.content.call_id))
                if call is None:
                    raise HistoryConflict("portable tool result has no preceding call")
                before(call, event)

    ready = []

    def enqueue(identity):
        stamp = clocks[identity]
        heappush(ready, (stamp is None, stamp or datetime.max.replace(tzinfo=UTC),
                        native_key(events[identity]), identity))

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


class HistoryStore:
    """One opt-in canonical stream. Readers do not acquire mutation locks or write."""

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

    def _pair(self, index, snapshot):
        shared = copy.deepcopy(index)
        shared["version"] = 2
        shared["sessions"] = {
            key: _portable_record(value) for key, value in index["sessions"].items()
        }
        for value in shared["sessions"].values():
            value["generation"] = min(value["generation"], shared["generation"])
        local = {
            "version": 1,
            "shared_sha256": _hash(_encode(shared) + b"\n"),
            "boundary": asdict(snapshot.boundary),
            "canonical_sha256": _hash(b"".join(encode_event(event) for event in snapshot.events)),
            "sessions": {
                key: _checkpoint_record(entry) for key, entry in snapshot.sessions.items()
            },
        }
        return shared, local

    def snapshot(self) -> HistorySnapshot | None:
        try:
            if self.journal.exists():
                raise HistoryConflict("history transaction needs recovery")
            if self.runtime.exists() and any(
                p.name.startswith("stage-") for p in self.runtime.iterdir()
            ):
                raise HistoryConflict("unresolved history staging requires inspection")
            before = self.index_path.read_bytes() if self.index_path.exists() else None
            local = self.local_path.read_bytes() if self.local_path.exists() else None
            pending = self.import_path.read_bytes() if self.import_path.exists() else None
            if before is None and (self.import_path.exists() or local is not None):
                raise HistoryConflict("local history state has no canonical history")
            result = (
                self._read(_decode(before), local=_decode(local) if local is not None else None)
                if before is not None
                else self._read()
            )
            after = self.index_path.read_bytes() if self.index_path.exists() else None
            if (
                before != after
                or self.journal.exists()
                or local != (self.local_path.read_bytes() if self.local_path.exists() else None)
                or pending != (self.import_path.read_bytes() if self.import_path.exists() else None)
            ):
                raise HistoryConflict("history changed during read-only inspection")
            return result
        except (OSError, GitHarnessError) as exc:
            if isinstance(exc, HistoryConflict):
                raise
            raise HistoryConflict("canonical history cannot be validated") from exc

    def pin(self) -> HistoryPin:
        self._layout()
        before = self.index_path.read_bytes() if self.index_path.exists() else None
        pending = self.import_path.read_bytes() if self.import_path.exists() else None
        local = self.local_path.read_bytes() if self.local_path.exists() else None
        self.snapshot()
        after = self.index_path.read_bytes() if self.index_path.exists() else None
        current = self.import_path.read_bytes() if self.import_path.exists() else None
        if (
            before != after
            or pending != current
            or local != (self.local_path.read_bytes() if self.local_path.exists() else None)
        ):
            raise HistoryConflict("history changed while binding launch state")
        return HistoryPin(
            _hash(before) if before is not None else None,
            _hash(pending) if pending is not None else None,
            _hash(local) if local is not None else None,
        )

    def check_pin(self, expected: HistoryPin) -> None:
        if not isinstance(expected, HistoryPin) or self.pin() != expected:
            raise HistoryConflict("prepared history changed; run synchronization again")

    @contextmanager
    def unchanged(self, expected: HistoryPin, timeout=15) -> Iterator[None]:
        """Serialize final spawn against writers, without enabling or recovering."""
        from .session import mutation_lock

        self._layout()
        with mutation_lock(self.lock_target, timeout):
            self.check_pin(expected)
            if expected.import_sha256 is not None:
                raise HistoryConflict("unresolved native import cannot authorize launch")
            yield

    def status(self) -> dict:
        if self.journal.exists():
            return {"status": "recovery_required"}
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
        except HistoryConflict:
            return {"status": "conflict"}

    @contextmanager
    def writer(
        self, *, create=False, timeout=15, guard: Callable[[], None] | None = None
    ) -> Iterator[HistoryWriter]:
        from .session import mutation_lock

        self._layout()
        if not create and not self.index_path.exists() and not self.journal.exists():
            raise HistoryConflict("history is not enabled")
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        # Persist the history directory itself before publishing its opt-in index.
        _fsync_directory(self.root.parent)
        with mutation_lock(self.lock_target, timeout):
            # The lease can create the runtime directory holding recovery records.
            _fsync_directory(self.root)
            if guard is not None:
                guard()
            self._recover()
            snapshot = self.snapshot()
            if snapshot is None:
                if not create:
                    raise HistoryConflict("history is not enabled")
                self._commit(None, _empty_index(), {})
            writer = HistoryWriter(self)
            try:
                yield writer
                writer.pair()
            finally:
                writer.closed = True

    @contextmanager
    def preview(self) -> Iterator[HistoryWriter]:
        """Validate and simulate the same storage operations without any writes."""
        self.snapshot()
        writer = HistoryWriter(self, preview=True)
        try:
            yield writer
        finally:
            writer.closed = True

    def enable(self, timeout=15) -> HistorySnapshot:
        with self.writer(create=True, timeout=timeout) as writer:
            return writer.snapshot

    def _commit(self, base: bytes | None, index: dict, files: Mapping[str, bytes]) -> None:
        if self.journal.exists():
            raise HistoryConflict("history transaction is already pending")
        if base is None:
            if self.index_path.exists():
                raise HistoryConflict("history was enabled by another writer")
            old = None
        else:
            if self.index_path.read_bytes() != base:
                raise HistoryConflict("history index changed during publication")
            old = self._read(_decode(base))
        future = self._read(index, files, operational=True)
        previous_segments = _validate_publication(old, future, files)
        index, local = self._pair(index, future)
        base_local = self.local_path.read_bytes() if self.local_path.exists() else None
        identifier = uuid.uuid4().hex
        directory = self.runtime / f"stage-{identifier}"
        directory.mkdir(mode=0o700)
        journal_written = False
        try:
            publications = []
            for number, (name, raw) in enumerate(files.items()):
                _segment_name(name)
                previous = previous_segments.get(name)
                stage = f"{number:06d}.data"
                _private_write(directory / stage, raw, exclusive=True)
                publications.append(
                    {
                        "name": name,
                        "stage": stage,
                        "old_size": previous.size if previous else 0,
                        "old_sha256": previous.sha256 if previous else None,
                        "new_size": len(raw),
                        "new_sha256": _hash(raw),
                    }
                )
            _fsync_directory(directory)
            journal = {
                "version": 2,
                "id": identifier,
                "base_sha256": _hash(base) if base is not None else None,
                "index": index,
                "files": publications,
                "base_local_sha256": _hash(base_local) if base_local is not None else None,
                "local": local,
            }
            _private_write(self.journal, _encode(journal) + b"\n", exclusive=True)
            journal_written = True
            self._finish(journal)
        except BaseException:
            if not journal_written and not self.journal.exists():
                # A journal link can succeed just before its directory fsync fails.
                # Preserve staged data whenever the recovery fence may be visible.
                with suppress(OSError):
                    shutil.rmtree(directory)
            raise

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
            elif any(p.name.startswith("stage-") for p in self.runtime.iterdir()):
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


class HistoryWriter:
    """A lock-scoped canonical writer; never parses or writes native history."""

    def __init__(self, store: HistoryStore, *, preview: bool = False):
        self.store = store
        self.closed = False
        self.preview = preview
        self._virtual_files = {}
        self._disk_raw = (
            self.store.index_path.read_bytes() if self.store.index_path.exists() else None
        )
        self._disk_pending = (
            self.store.import_path.read_bytes() if self.store.import_path.exists() else None
        )
        self._disk_local = (
            self.store.local_path.read_bytes() if self.store.local_path.exists() else None
        )
        self._local_raw = self._disk_local
        self._virtual_pending = copy.deepcopy(self.store._pending())
        if preview:
            self._raw = self._disk_raw or (_encode(_empty_index()) + b"\n")
        self._refresh()

    def _refresh(self) -> None:
        if not self.preview:
            self._raw = self.store.index_path.read_bytes()
            self._local_raw = (
                self.store.local_path.read_bytes() if self.store.local_path.exists() else None
            )
        self._index = _decode(self._raw)
        self._snapshot = self.store._read(
            self._index,
            self._virtual_files,
            local=_decode(self._local_raw) if self._local_raw is not None else None,
        )
        self._index["sessions"].update(
            {key: _checkpoint_record(entry) for key, entry in self._snapshot.sessions.items()}
        )

    def _open(self) -> None:
        if self.closed:
            raise HistoryConflict("history writer lease is closed")
        self.store._layout()
        if self.store.journal.exists():
            raise HistoryConflict("history writer requires transaction recovery")
        actual = self.store.index_path.read_bytes() if self.store.index_path.exists() else None
        expected = self._disk_raw if self.preview else self._raw
        if actual != expected:
            raise HistoryConflict("history index changed outside its writer lease")
        actual_local = (
            self.store.local_path.read_bytes() if self.store.local_path.exists() else None
        )
        if actual_local != (self._disk_local if self.preview else self._local_raw):
            raise HistoryConflict("local history checkpoint changed outside its writer lease")
        if self.preview:
            pending = (
                self.store.import_path.read_bytes() if self.store.import_path.exists() else None
            )
            if pending != self._disk_pending:
                raise HistoryConflict("native import changed during read-only planning")

    @property
    def snapshot(self) -> HistorySnapshot:
        self._open()
        return replace(
            copy.deepcopy(self._snapshot), pending_import=self.pending_import is not None
        )

    @property
    def pending_import(self) -> dict | None:
        self._open()
        return copy.deepcopy(self._virtual_pending) if self.preview else self.store._pending()

    def _write_pending(self, value: dict | None, *, exclusive=False) -> None:
        self._open()
        if self.preview:
            self._virtual_pending = copy.deepcopy(value)
        elif value is None:
            self.store.import_path.unlink()
            _fsync_directory(self.store.runtime)
        else:
            _private_write(self.store.import_path, _encode(value) + b"\n", exclusive=exclusive)

    def _no_import(self) -> None:
        self._open()
        if self.pending_import is not None:
            raise HistoryConflict("native import needs verified recovery before another mutation")

    def pair(self) -> None:
        """Finish a normal write's legacy conversion or compatible-pull pairing."""
        if self.preview or self.store.journal.exists():
            return
        unpaired = self._local_raw is None or (
            _decode(self._local_raw)["shared_sha256"] != _hash(self._raw)
        )
        if self._index["version"] == 1 or unpaired:
            self._open()
            if self.pending_import is not None:
                return
            index = copy.deepcopy(self._index)
            index["generation"] += 1
            self._save(index, {})

    def _save(self, index: dict, files: Mapping[str, bytes]) -> HistorySnapshot:
        self._open()
        if self.preview:
            future_files = {**self._virtual_files, **files}
            future = self.store._read(index, future_files, operational=True)
            _validate_publication(self._snapshot, future, files)
            self._virtual_files = future_files
            if index["version"] == 2:
                index, local = self.store._pair(index, future)
                self._local_raw = _encode(local) + b"\n"
            self._raw = _encode(index) + b"\n"
        else:
            self.store._commit(self._raw, index, files)
        self._refresh()
        return self.snapshot

    def _append(self, index: dict, additions: tuple[PortableEvent, ...]) -> dict[str, bytes]:
        if not additions:
            return {}
        now = self.store.clock()
        if not isinstance(now, datetime) or now.tzinfo is None:
            raise _invalid("history publication clock must be timezone aware")
        day = now.astimezone(UTC).date().isoformat()
        if index["last_date"] is not None and day < index["last_date"]:
            raise HistoryConflict("history publication clock moved to an earlier UTC date")
        limit = self.store.environment.history_max_size
        files = {}
        segments = index["segments"]
        for event in additions:
            line = encode_event(event)
            active = segments[-1] if segments else None
            if active is not None and (
                active["closed"]
                or _segment_name(active["name"])[0] != day
                or active["size"] + len(line) > limit
            ):
                active["closed"] = True
                active = None
            if active is None:
                sequence = 1
                if segments and _segment_name(segments[-1]["name"])[0] == day:
                    sequence = _segment_name(segments[-1]["name"])[1] + 1
                name = f"{day}.{sequence:03d}.jsonl"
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
                files[name] = (
                    self._virtual_files[name]
                    if name in self._virtual_files
                    else (self.store.root / name).read_bytes()
                )
            files[name] += line
            active["size"] = len(files[name])
            active["sha256"] = _hash(files[name])
            active["events"] += 1
            active["closed"] = active["size"] >= limit
            index["identities"][event.event_id] = _payload_digest(event)
        index["last_date"] = day
        index["event_count"] += len(additions)
        index["revision"] += 1
        return files

    def checkpoint(
        self,
        source: SourceIdentity,
        events: tuple[PortableEvent, ...],
        cursor: NativeCursor,
        *,
        validated_from: NativeCursor | None = None,
        losses: tuple[LossCounter, ...] = (),
        losses_cumulative: bool = False,
        initialize_source: bool = False,
        history_context: str | None = None,
    ) -> HistorySnapshot:
        """Checkpoint a validated source, with deliberate first-source selection.

        initialize_source permits a new source only while canonical history is
        empty. Prior source cursors/losses remain intact; it invents no events.
        It never bypasses pending imports, cursor validation or divergence guards.
        """
        self._no_import()
        if type(losses_cumulative) is not bool:
            raise _invalid("loss counter mode must be an explicit boolean")
        if type(initialize_source) is not bool:
            raise _invalid("first-source initialization must be an explicit boolean")
        if initialize_source and self._snapshot.events:
            raise HistoryConflict("first-source initialization requires empty canonical history")
        _source(asdict(source))
        _cursor_record(cursor)
        _losses([asdict(item) for item in losses])
        if (cursor.harness, cursor.session_id) != (source.harness, source.session_id):
            raise HistoryConflict("native cursor does not identify the checkpoint source")
        previous = self._snapshot.sessions.get(source.key)
        if history_context is not None:
            _text(history_context)
            if previous and previous.history_context not in (None, history_context):
                raise HistoryConflict("native checkpoint changed its saved read context")
        if (
            previous is not None
            and losses_cumulative
            and previous.history_context is not None
            and history_context != previous.history_context
        ):
            raise HistoryConflict("cumulative losses require the exact saved read context")
        stale_boundary = False
        if previous is None:
            if validated_from is not None or (
                self._snapshot.source is not None and not initialize_source
            ):
                raise HistoryConflict("unmapped native history is not the authoritative source")
            start = 0
            imported_count = 0
        else:
            stale_boundary = previous.boundary != self._snapshot.boundary
            if validated_from != previous.cursor:
                raise HistoryConflict("native checkpoint did not validate its exact saved cursor")
            old = previous.cursor
            if (
                not _same_cursor_lineage(old, cursor)
                or cursor.record_count < old.record_count
                or (
                    old.byte_offset is not None
                    and (cursor.byte_offset is None or cursor.byte_offset < old.byte_offset)
                )
                or (cursor.record_count == old.record_count and cursor != old)
            ):
                raise HistoryConflict("native cursor was rewound, replaced or changed lineage")
            start = old.record_count
            imported_count = (
                previous.imported_cursor.record_count if previous.imported_cursor else 0
            )
        additions = []
        observed = set()
        order = None
        for incoming in events:
            # Round-trip validates and snapshots mutable argument dictionaries.
            event = event_from_record(event_record(incoming))
            provenance = event.provenance
            if (provenance.harness, provenance.session_id) != (
                source.harness,
                source.session_id,
            ) or provenance.record_index >= cursor.record_count:
                raise HistoryConflict("portable provenance is outside its exact native checkpoint")
            position = (
                provenance.record_index,
                -1 if provenance.block_index is None else provenance.block_index,
            )
            if order is not None and position < order:
                raise HistoryConflict("portable source event order is inconsistent")
            order = position
            event = replace(event, event_id=canonical_event_id(provenance))
            digest = _payload_digest(event)
            if provenance.record_index < imported_count:
                continue
            if provenance.record_index < start:
                if self._index["identities"].get(event.event_id) != digest:
                    raise HistoryConflict("validated native prefix changed portable payload")
                continue
            if event.event_id in observed or event.event_id in self._index["identities"]:
                raise HistoryConflict("native identity was reused after its checkpoint")
            observed.add(event.event_id)
            additions.append(event)
        incremental_losses = losses if not previous or cursor != previous.cursor else ()
        if losses_cumulative:
            recorded = (
                {item.reason: item.count for item in previous.source_losses} if previous else {}
            )
            current = {item.reason: item.count for item in losses}
            if any(current.get(reason, 0) < count for reason, count in recorded.items()):
                raise HistoryConflict("native cumulative loss count decreased")
            incremental_losses = tuple(
                LossCounter(reason, count - recorded.get(reason, 0))
                for reason, count in sorted(current.items())
                if count > recorded.get(reason, 0)
            )
        if stale_boundary:
            if cursor == previous.cursor and not additions and not incremental_losses:
                return self.snapshot
            raise HistoryConflict(
                "native histories independently extended an older canonical boundary"
            )
        _links((*self._snapshot.events, *additions))
        if (
            previous
            and cursor == previous.cursor
            and not additions
            and not incremental_losses
            and not initialize_source
            and history_context in (None, previous.history_context)
        ):
            return self.snapshot
        index = copy.deepcopy(self._index)
        files = self._append(index, tuple(additions))
        index["generation"] += 1
        boundary = ProjectionBoundary(
            index["revision"],
            index["event_count"],
            additions[-1].event_id if additions else self._snapshot.boundary.last_event_id,
        )
        source_losses = _merge_losses(
            previous.source_losses if previous else (), incremental_losses
        )
        index["losses"] = _merge_losses(self._snapshot.losses, incremental_losses)
        if not losses_cumulative or previous is None or additions or initialize_source:
            index["source"] = asdict(source)
        entry = copy.deepcopy(
            index["sessions"].get(
                source.key,
                {
                    "source": asdict(source),
                    "imported_cursor": None,
                    "projection": None,
                    "projection_losses": [],
                    "import_id": None,
                },
            )
        )
        entry.update(
            cursor=_cursor_record(cursor),
            boundary=asdict(boundary),
            source_losses=source_losses,
            generation=index["generation"],
        )
        if history_context is not None:
            entry["history_context"] = history_context
        index["sessions"][source.key] = entry
        return self._save(index, files)

    def begin_import(self, harness: str) -> dict:
        self._no_import()
        _text(harness)
        if not self._snapshot.events:
            raise HistoryConflict("no canonical history to materialize")
        intent = {
            "version": 1,
            "id": uuid.uuid4().hex,
            "harness": harness,
            "boundary": asdict(self._snapshot.boundary),
        }
        self._write_pending(intent, exclusive=True)
        self._refresh()
        return copy.deepcopy(intent)

    def record_import_result(
        self,
        identifier: str,
        source: SourceIdentity,
        *,
        verified: bool,
        losses: tuple[LossCounter, ...] = (),
        history_context: str | None = None,
    ) -> dict:
        """Retain a verified native result before readback; never record transcript data."""
        self._open()
        _uuid(identifier)
        _source(asdict(source))
        pending = self.pending_import
        if (
            verified is not True
            or pending is None
            or pending["id"] != identifier
            or pending["harness"] != source.harness
            or pending["boundary"] != asdict(self._snapshot.boundary)
            or source.key in self._snapshot.sessions
        ):
            raise HistoryConflict("native import result does not match its pending destination")
        candidate = {
            "source": asdict(source),
            "losses": _merge_losses((), losses),
            "verified": True,
        }
        if history_context is not None:
            candidate["history_context"] = _text(history_context)
        if "candidate" in pending:
            if pending["candidate"] != candidate:
                raise HistoryConflict("native import already has a different verified result")
            return copy.deepcopy(pending)
        pending["candidate"] = candidate
        self._write_pending(pending)
        return copy.deepcopy(pending)

    def complete_import(
        self,
        identifier: str,
        source: SourceIdentity,
        cursor: NativeCursor,
        projection: ProjectionBoundary,
        *,
        verified: bool,
        losses: tuple[LossCounter, ...] = (),
        native_losses: tuple[LossCounter, ...] = (),
        history_context: str | None = None,
    ) -> HistorySnapshot:
        self._open()
        _uuid(identifier)
        _source(asdict(source))
        _cursor_record(cursor)
        _boundary(asdict(projection))
        _losses([asdict(item) for item in losses])
        _losses([asdict(item) for item in native_losses])
        if verified is not True:
            raise HistoryConflict("native materialization was not verified")
        if history_context is not None:
            _text(history_context)
        previous = self._snapshot.sessions.get(source.key)
        pending = self.pending_import
        if pending is None:
            if (
                previous
                and previous.import_id == identifier
                and previous.projection == projection
                and previous.imported_cursor == cursor
                and previous.history_context == history_context
            ):
                return self.snapshot
            raise HistoryConflict("native import has no matching intent")
        if (
            pending["id"] != identifier
            or pending["harness"] != source.harness
            or pending["boundary"] != asdict(projection)
            or projection != self._snapshot.boundary
            or (cursor.harness, cursor.session_id) != (source.harness, source.session_id)
        ):
            raise HistoryConflict("native import result does not match its exact intent")
        candidate = pending.get("candidate")
        if candidate is not None and (
            candidate["source"] != asdict(source)
            or candidate["losses"] != _merge_losses((), losses)
            or candidate.get("history_context") != history_context
        ):
            raise HistoryConflict("native import resolution differs from its verified result")
        if previous is not None:
            raise HistoryConflict(
                "native materialization would replace an existing session mapping"
            )
        index = copy.deepcopy(self._index)
        index["generation"] += 1
        index["losses"] = _merge_losses(self._snapshot.losses, native_losses)
        index["sessions"][source.key] = {
            "source": asdict(source),
            "cursor": _cursor_record(cursor),
            "boundary": asdict(projection),
            "imported_cursor": _cursor_record(cursor),
            "projection": asdict(projection),
            "source_losses": _merge_losses((), native_losses),
            "projection_losses": _merge_losses((), losses),
            "import_id": identifier,
            "generation": index["generation"],
        }
        if history_context is not None:
            index["sessions"][source.key]["history_context"] = history_context
        self._save(index, {})
        self._write_pending(None)
        self._refresh()
        return self.snapshot

    def abort_import(self, identifier: str, *, definite_failure: bool) -> None:
        self._open()
        pending = self.pending_import
        if definite_failure is not True or pending is None or pending["id"] != identifier:
            raise HistoryConflict("unresolved native import cannot be guessed or retried")
        self._write_pending(None)
        self._refresh()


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
    store: HistoryStore, data: dict | None, request: SyncRequest, adapters=None,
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
    """One exact-target operation; all native interpretation stays in adapters."""

    def __init__(
        self,
        store,
        writer,
        adapters,
        environment,
        request,
        data,
        warning,
        was_enabled,
        before_materialize,
        read_dry_run=None,
        checkpoint_guard=None,
        captured_read_source=None,
        before_saved_context=None,
    ):
        from .harnesses.base import clean_environment

        self.store, self.writer, self.adapters = store, writer, adapters
        self.request, self.data, self.warning = request, data, warning
        self.read_dry_run = request.dry_run if read_dry_run is None else read_dry_run
        self.warnings, self.reads, self.processed, self.missing = [], {}, set(), set()
        self.recovered = False
        self.before_materialize = before_materialize
        self.before_saved_context = before_saved_context
        self.checkpoint_guard = checkpoint_guard
        self.captured_read_source = captured_read_source
        self.initial = writer.snapshot
        self.was_enabled = was_enabled
        try:
            self.environment = clean_environment(adapters, environment)
        except ValueError as error:
            raise GitHarnessError(
                "invalid_environment", "adapter environment is invalid", ExitCode.INVALID
            ) from error
        sid = data[data["harness"]].get("session_id") if data else None
        self.current = (
            SourceIdentity(data["harness"], sid) if sid is not None else None
        )
        from .session import portable_predecessor

        if portable_predecessor(store.target, data, snapshot=self.initial):
            self.current = None
        self.target_harness = request.harness or (data["harness"] if data else None)
        if self.target_harness is None:
            raise _invalid("a synchronization target harness is required")
        _text(self.target_harness)
        if request.session_id is not None:
            _text(request.session_id)
        self.guard()

    def warn(self, message: str) -> None:
        if message not in self.warnings:
            self.warnings.append(message)
            if self.warning is not None:
                self.warning(message)

    def guard(self) -> None:
        _sync_guard(self.store, self.data, self.request, self.adapters,
                    getattr(self, "captured_read_source", None))

    def observe_checkpoint(self):
        if self.checkpoint_guard is not None:
            self.checkpoint_guard()

    def adapter(self, harness: str):
        adapter = self.adapters.get(harness)
        if adapter is None:
            raise GitHarnessError(
                "unsupported", "history harness is unsupported", ExitCode.UNSUPPORTED
            )
        if adapter.name != harness:
            raise HistoryConflict("history adapter registry identity is inconsistent")
        return adapter

    def native(self, source: SourceIdentity) -> NativeSession:
        from .session import (
            NativeSession,
            current_session,
            native_session,
            retained_native_sessions,
        )

        entry = self.writer.snapshot.sessions.get(source.key)

        def captured(native):
            if entry is not None and entry.history_context is not None:
                from .session import validated_read_context

                return validated_read_context(
                    native, entry.history_context, self.adapters.get(source.harness),
                    self.request.timeout,
                )
            return native

        original = getattr(self, "captured_read_source", None)
        if original is not None and source == SourceIdentity(original.harness, original.session_id):
            return captured(original)
        if self.data is not None and source == self.current:
            owner = self.request.expected_owner
            if owner is None:
                try:
                    actual = current_session(
                        self.store.target, self.adapters, self.request.timeout,
                        data=self.data, environment=self.environment,
                    )
                except (OSError, ValueError, GitHarnessError):
                    pass  # A durable read locator does not require a living recipient.
                else:
                    return captured(actual)
            return captured(native_session(self.store.target, self.data, owner))
        retained = tuple(captured(native) for native in retained_native_sessions(
            self.store.target, source.harness, source.session_id,
        ))
        if retained:
            contexts = {
                (
                    native.launch_directory,
                    native.history_context,
                    native.runtime_context,
                    tuple(sorted(native.endpoints.items())),
                )
                for native in retained
            }
            if len(contexts) != 1:
                raise GitHarnessError(
                    "uncertain_native_context",
                    "former native history context is ambiguous",
                    ExitCode.UNCERTAIN,
                )
            return retained[0]
        return captured(
            NativeSession(source.harness, source.session_id, self.store.target.launch_directory)
        )

    def identity(self, native, source: SourceIdentity, *, launch_directory=None) -> None:
        from .session import NativeSession

        if (
            not isinstance(native, NativeSession)
            or not isinstance(native.launch_directory, Path)
            or (native.harness, native.session_id) != (source.harness, source.session_id)
            or native.launch_directory.resolve()
            != (
                self.store.target.launch_directory if launch_directory is None else launch_directory
            )
        ):
            raise HistoryConflict("native history result has another session or launch target")

    def read(self, source: SourceIdentity, cursor=None, *, native=None, persisted_context=False):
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
        self.observe_checkpoint()
        expected = native or self.native(source)
        entry = self.writer.snapshot.sessions.get(source.key)
        captured_directory = (
            source != self.current
            and expected.history_context is not None
            and (
                persisted_context
                or (native is None and entry and entry.history_context == expected.history_context)
            )
        )
        try:
            result = self.adapter(source.harness).read_history(
                ReadHistoryRequest(
                    expected,
                    self.request.timeout,
                    cursor,
                    self.read_dry_run,
                    allow_empty=bool(
                        self.request.allow_empty
                        and self.request.expected_owner is not None
                        and self.request.expected_source == source
                    ),
                )
            )
        except (OSError, subprocess.SubprocessError) as error:
            raise GitHarnessError(
                "native_history_unavailable", "native history could not be read", ExitCode.UNCERTAIN
            ) from error
        except (ValueError, TypeError) as error:
            raise HistoryConflict("native history could not be validated") from error
        self.observe_checkpoint()
        self.guard()
        if isinstance(result, Unsupported):
            raise GitHarnessError(
                "unsupported", "native history reading is unsupported", ExitCode.UNSUPPORTED
            )
        if not isinstance(result, (ReadHistoryResult, MissingHistory)):
            raise HistoryConflict("native history adapter returned an invalid result")
        directory = expected.launch_directory
        if captured_directory and isinstance(result.session, NativeSession):
            directory = result.session.launch_directory
            if (
                not isinstance(directory, Path)
                or not directory.is_absolute()
                or directory.resolve() != directory
            ):
                raise HistoryConflict("native saved read directory is not canonical")
        self.identity(result.session, source, launch_directory=directory)
        if result.session.history_context is not None:
            _text(result.session.history_context)
        if (
            expected.history_context is not None
            and result.session.history_context != expected.history_context
        ):
            raise HistoryConflict("native history result changed its saved read context")
        if isinstance(result, MissingHistory):
            self.missing.add(source.key)
            self.reads[source.key] = result
            self.warn(
                "Native history is missing; restoration requires validated canonical history."
            )
            return result
        try:
            if (
                not isinstance(result.cursor, NativeCursor)
                or not isinstance(result.events, tuple)
                or type(result.losses_cumulative) is not bool
            ):
                raise ValueError
            _cursor_record(result.cursor)
            if (result.cursor.harness, result.cursor.session_id) != (
                source.harness,
                source.session_id,
            ):
                raise ValueError
            events = tuple(event_from_record(event_record(event)) for event in result.events)
            positions, identities = [], set()
            for event in events:
                positions.append(
                    (
                        event.provenance.record_index,
                        event.provenance.block_index
                        if event.provenance.block_index is not None
                        else -1,
                    )
                )
                identity = canonical_event_id(event.provenance)
                if identity in identities:
                    raise ValueError
                identities.add(identity)
                if (event.provenance.harness, event.provenance.session_id) != (
                    source.harness,
                    source.session_id,
                ) or event.provenance.record_index >= result.cursor.record_count:
                    raise ValueError
            if positions != sorted(positions):
                raise ValueError
            _losses([asdict(value) for value in result.losses])
            if result.projection is not None:
                if not isinstance(result.projection, ProjectionBoundary):
                    raise ValueError
                _boundary(asdict(result.projection))
        except (GitHarnessError, ValueError, TypeError, AttributeError, RecursionError) as error:
            raise HistoryConflict(
                "native history has invalid portable provenance or content"
            ) from error
        result = replace(result, events=events)
        self.reads[source.key] = result
        return result

    def checkpoint(self, source: SourceIdentity, *, deliberate=False) -> None:
        from .harnesses.base import MissingHistory

        if source.key in self.processed:
            return
        previous = self.writer.snapshot.sessions.get(source.key)
        try:
            result = self.read(source, previous.cursor if previous else None)
        except GitHarnessError as error:
            if (error.code != "native_history_unavailable"
                    or self.before_saved_context is None
                    or self.request.expected_source is not None
                    or not self.writer.snapshot.events
                    or self.initial.pending_import):
                raise
            # A run may explicitly choose this validated saved snapshot. The
            # caller makes that choice outside storage locks, never here.
            self.before_saved_context(source)
            self.processed.add(source.key)
            self.missing.add(source.key)
            self.warn(
                "Latest Native data is unavailable; using saved history, not current context."
            )
            return
        self.processed.add(source.key)
        if isinstance(result, MissingHistory):
            if (self.before_saved_context is not None and self.writer.snapshot.events
                    and self.request.expected_source is None):
                self.before_saved_context(source)
            if self.request.expected_source is not None and (
                previous is not None
                or self.writer.snapshot.events
                or self.writer.snapshot.losses
                or result.reason != "empty"
                or not self.request.allow_empty
            ):
                raise HistoryConflict("captured native history is missing; final checkpoint failed")
            return
        self.guard()
        self.publish(
            self.writer.checkpoint,
            source,
            result.events,
            result.cursor,
            validated_from=previous.cursor if previous else None,
            losses=result.losses,
            losses_cumulative=result.losses_cumulative,
            initialize_source=bool(
                deliberate and previous is None and not self.writer.snapshot.events
            ),
            history_context=result.session.history_context,
        )

    def publish(self, method, *args, **kwargs):
        # History lease precedes the short target mutation lease. No adapter call
        # runs here: init stays free to register while native I/O is in progress.
        from .session import mutation_lock

        self.observe_checkpoint()
        if self.request.dry_run:
            self.guard()
            return method(*args, **kwargs)
        with mutation_lock(self.store.target, self.request.timeout):
            self.guard()
            return method(*args, **kwargs)

    def inactive_import(self, native) -> None:
        import subprocess

        from .harnesses.base import ProbeRequest, ProbeResult, Unsupported

        self.guard()
        try:
            state = self.adapter(native.harness).probe(
                ProbeRequest(native, self.request.timeout, registration_path=self.store.target.path)
            )
        except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
            raise GitHarnessError(
                "native_import_uncertain",
                "native import activity cannot be verified",
                ExitCode.UNCERTAIN,
            ) from error
        self.guard()
        if isinstance(state, Unsupported):
            raise GitHarnessError(
                "unsupported", "native import activity probe is unsupported", ExitCode.UNSUPPORTED
            )
        if not isinstance(state, ProbeResult) or state.available is None:
            raise GitHarnessError(
                "native_import_uncertain", "native import activity is unknown", ExitCode.UNCERTAIN
            )
        if state.available is not False:
            raise HistoryConflict(
                "materialized native session is active; import remains unresolved"
            )

    def verify_import(self, source, result, projection, losses) -> None:
        from .harnesses.base import MissingHistory

        if isinstance(result, MissingHistory):
            raise HistoryConflict(
                "materialized native history is missing; import remains unresolved"
            )
        if result.projection != projection:
            raise HistoryConflict("native readback has no verified canonical projection")
        _links(result.events)
        if not losses and tuple(_payload_digest(value) for value in result.events) != tuple(
            _payload_digest(value) for value in self.writer.snapshot.events
        ):
            raise HistoryConflict("native readback changed ordered portable contents")
        # read() already checked exact source/context and the captured directory;
        # a recovered locator need not use the caller's current alias directory.

    def recover(self) -> None:
        pending = self.writer.pending_import
        if pending is None:
            return
        projection = _boundary(pending["boundary"])
        if projection != self.writer.snapshot.boundary:
            raise HistoryConflict("pending native import belongs to another canonical boundary")
        candidate = pending.get("candidate")
        if candidate is not None:
            source = _source(candidate["source"])
            losses = _losses(candidate["losses"])
            if self.request.session_id is not None and (
                self.target_harness != source.harness
                or self.request.session_id != source.session_id
            ):
                raise HistoryConflict("requested session differs from the known native import")
        elif self.request.session_id is not None and self.target_harness == pending["harness"]:
            source = SourceIdentity(self.target_harness, self.request.session_id)
            losses = ()
        else:
            raise HistoryConflict(
                "native import outcome is unknown; do not repeat the native write"
            )
        native = self.native(source)
        if candidate is not None:
            context = candidate.get("history_context")
            if native.history_context is not None and native.history_context != context:
                raise HistoryConflict("native import differs from its saved read context")
            native = replace(native, history_context=context)
        result = self.read(
            source,
            native=native,
            persisted_context=bool(candidate and candidate.get("history_context") is not None),
        )
        self.verify_import(source, result, projection, losses)
        self.inactive_import(result.session)
        self.guard()
        self.publish(
            self.writer.record_import_result,
            pending["id"],
            source,
            verified=True,
            losses=losses,
            history_context=result.session.history_context,
        )
        self.publish(
            self.writer.complete_import,
            pending["id"],
            source,
            result.cursor,
            projection,
            verified=True,
            losses=losses,
            native_losses=result.losses,
            history_context=result.session.history_context,
        )
        self.recovered = True
        self.warn("Recovered a verified native import without repeating its native write.")

    def target(self) -> SourceIdentity | None:
        if self.request.session_id is not None:
            source = SourceIdentity(self.target_harness, self.request.session_id)
            snapshot = self.writer.snapshot
            if source.key in snapshot.portable_sessions and source.key not in snapshot.sessions:
                raise HistoryConflict("requested native session has no receiving local binding")
            return source
        if (self.data is not None and self.data["harness"] == self.target_harness
                and self.data[self.target_harness].get("session_id") is None):
            return None
        snapshot = self.writer.snapshot
        current = snapshot.sessions.get(self.current.key) if self.current else None
        if (
            self.current is not None
            and self.current.harness == self.target_harness
            and current is not None
            and current.boundary == snapshot.boundary
            and self.current.key not in self.missing
        ):
            return self.current
        entries = sorted(
            (
                entry
                for entry in snapshot.sessions.values()
                if entry.source.harness == self.target_harness
            ),
            key=lambda entry: (-entry.generation, entry.source.key),
        )
        for entry in entries:
            if entry.boundary == snapshot.boundary and entry.source.key not in self.missing:
                return entry.source
        if entries:
            return entries[0].source
        if self.data and self.target_harness in self.data:
            source = SourceIdentity(
                self.target_harness, self.data[self.target_harness]["session_id"]
            )
            if source.key not in snapshot.portable_sessions or source.key in snapshot.sessions:
                return source
        return None

    def finish(self, direction, target, *, projection_losses=(), would_materialize=False):
        if not self.request.dry_run:
            self.publish(self.writer.pair)
        snapshot = self.writer.snapshot
        self.guard()
        pin = self.store.pin()
        expected = self.writer._disk_raw if self.request.dry_run else self.writer._raw
        if pin.index_sha256 != (_hash(expected) if expected is not None else None):
            raise HistoryConflict("synchronized history changed before launch binding")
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
            snapshot.generation != self.initial.generation
            or would_materialize
            or not self.was_enabled,
            "enabled" if self.store.index_path.exists() else "would_enable",
            would_materialize,
            bool(target and target.key in self.missing),
            bool(self.missing),
            pin,
        )

    def materialize(self, previous: SourceIdentity | None):
        import subprocess

        from .harnesses.base import Unsupported, WriteHistoryRequest, WriteHistoryResult

        snapshot = self.writer.snapshot
        if any(event.provenance.harness != self.target_harness for event in snapshot.events):
            self.warn(
                "Resuming transferred history can send prior contents to its provider. "
                "Review privacy and costs."
            )
        direction = "restore" if previous and previous.key in self.missing else "materialize"
        if self.before_materialize is not None:
            self.before_materialize(snapshot.source, previous)
        else:
            from .launch import guard

            guard(
                self.store.target,
                self.data,
                self.adapters,
                self.request.timeout,
                (self.target_harness, previous.session_id if previous else None),
                store=self.store,
                sources=(snapshot.source,) if snapshot.source is not None else (),
            )
        self.guard()
        if self.request.dry_run:
            self.warn("Destination losses are assessed after verified materialization.")
            return self.finish(direction, None, projection_losses=None, would_materialize=True)
        adapter = self.adapter(self.target_harness)
        self.guard()
        intent = self.publish(self.writer.begin_import, self.target_harness)
        try:
            written = adapter.write_history(
                WriteHistoryRequest(
                    self.store.target.launch_directory,
                    self.environment,
                    copy.deepcopy(snapshot.events),
                    snapshot.boundary,
                    self.request.timeout,
                )
            )
        except (OSError, subprocess.SubprocessError, ValueError, TypeError) as error:
            raise GitHarnessError(
                "native_import_uncertain",
                "native import outcome is uncertain; do not repeat it",
                ExitCode.UNCERTAIN,
            ) from error
        if isinstance(written, Unsupported):
            self.publish(self.writer.abort_import, intent["id"], definite_failure=True)
            raise GitHarnessError(
                "unsupported",
                written.reason,
                ExitCode.UNSUPPORTED,
                user_message=written.user_message,
            )
        if not isinstance(written, WriteHistoryResult) or written.verified is not True:
            raise GitHarnessError(
                "native_import_uncertain", "native import was not verified", ExitCode.UNCERTAIN
            )
        from .session import NativeSession

        if not isinstance(written.session, NativeSession) or not isinstance(
            written.projection, ProjectionBoundary
        ):
            raise HistoryConflict("native writer returned an invalid session or projection")
        source = SourceIdentity(written.session.harness, written.session.session_id)
        try:
            _source(asdict(source))
            _boundary(asdict(written.projection))
            _losses([asdict(value) for value in written.losses])
        except (GitHarnessError, TypeError, AttributeError) as error:
            raise HistoryConflict("native writer returned invalid portable metadata") from error
        self.identity(written.session, source)
        if source.harness != self.target_harness or written.projection != snapshot.boundary:
            raise HistoryConflict("native import result disagrees with its requested projection")
        forbidden = set(snapshot.portable_sessions) | set(snapshot.sessions) | set(self.reads)
        if (self.data and self.target_harness in self.data
                and self.data[self.target_harness].get("session_id") is not None):
            forbidden.add(
                SourceIdentity(
                    self.target_harness, self.data[self.target_harness]["session_id"]
                ).key
            )
        if source.key in forbidden:
            raise HistoryConflict("native writer reused an existing native identity")
        self.publish(
            self.writer.record_import_result,
            intent["id"],
            source,
            verified=True,
            losses=written.losses,
            history_context=written.session.history_context,
        )
        self.guard()
        result = self.read(source, native=written.session)
        self.verify_import(source, result, snapshot.boundary, written.losses)
        self.inactive_import(result.session)
        self.guard()
        self.publish(
            self.writer.complete_import,
            intent["id"],
            source,
            result.cursor,
            snapshot.boundary,
            verified=True,
            losses=written.losses,
            native_losses=result.losses,
            history_context=result.session.history_context,
        )
        if written.losses:
            self.warn(
                "Destination projection reports losses; canonical originals remain available."
            )
        return self.finish(direction, source, projection_losses=written.losses)

    def execute(self) -> SyncResult:
        if self.request.expected_source is not None:
            # Captured lifecycle authority covers only this source, never a
            # former writer, replacement import or another pending candidate.
            self.checkpoint(self.request.expected_source, deliberate=True)
            return self.finish("checkpoint", self.request.expected_source)
        self.recover()
        source = self.writer.snapshot.source
        if source is not None and source.key in self.writer.snapshot.sessions:
            self.checkpoint(source)
        if self.current is not None:
            self.checkpoint(self.current, deliberate=True)
        target = self.target()
        if target is not None and target.key not in self.processed:
            previous = self.writer.snapshot.sessions.get(target.key)
            if (
                previous is not None
                or not self.writer.snapshot.events
                or self.request.session_id is not None
            ):
                self.checkpoint(
                    target, deliberate=bool(self.request.harness or self.request.session_id)
                )
            else:
                self.warn(
                    "A new destination session will preserve the previous destination separately."
                )
        snapshot = self.writer.snapshot
        if not snapshot.events:
            if snapshot.losses:
                self.warn(
                    "Canonical history has no portable events; source omissions are recorded."
                )
            return self.finish("no_history", target)
        entry = snapshot.sessions.get(target.key) if target else None
        if (
            entry is not None
            and entry.boundary == snapshot.boundary
            and target.key not in self.missing
        ):
            direction = (
                "recover"
                if self.recovered
                else ("checkpoint" if self.request.harness is None else "reuse")
            )
            return self.finish(direction, target, projection_losses=entry.projection_losses)
        return self.materialize(target)


def synchronize(
    store: HistoryStore,
    adapters: Mapping[str, Harness],
    environment: Mapping[str, str],
    request: SyncRequest,
    *,
    warning: Callable[[str], None] | None = None,
    before_materialize: Callable[[SourceIdentity | None, SourceIdentity | None], None]
    | None = None,
    _read_dry_run: bool | None = None,
    _checkpoint_guard: Callable[[], None] | None = None,
    _captured_read_source: NativeSession | None = None,
    _before_saved_context: Callable[[SourceIdentity], None] | None = None,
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
            or not callable(_checkpoint_guard) or request.enable or request.dry_run
        ):
            raise _invalid("captured checkpoint needs its original source and selection guard")
        _checkpoint_guard()
    data = read_registration(store.target) if store.target.path.exists() else None
    was_enabled = store.index_path.exists()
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
    context = (
        store.preview()
        if request.dry_run
        else store.writer(
            create=request.enable,
            timeout=request.timeout,
            guard=lambda: _sync_guard(store, data, request, adapters, _captured_read_source),
        )
    )
    with context as writer:
        return _Synchronization(
            store,
            writer,
            adapters,
            environment,
            request,
            data,
            warning,
            was_enabled,
            before_materialize,
            request.dry_run if _read_dry_run is None else _read_dry_run,
            _checkpoint_guard,
            _captured_read_source,
            _before_saved_context,
        ).execute()
