"""SQLite/protobuf projection; linked-tool additions require native continuation proof.

Adapted from session-migrate formats/antigravity.py, revision
fefb719088dc0157b16f071065daa30434a0b980, copyright(c)2026 xhluca, MIT;
see THIRD_PARTY_NOTICES.md. Changes: captured 1.5.20 column layout, typed
portable messages/linked tool pairs, complete-prefix cursors, explicit omissions and bytes-only
candidate construction. Installation, native selection and writer authority are
deliberately outside this codec and remain unverified/unsupported.
"""

import base64
import binascii
import hashlib
import json
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from uuid import UUID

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
from .wire import bytes_field, fields, integer_field, one, text_field

VERSION = "1.5.20"
# v1/v2 had external/system text defects; v3 omitted tools, v4 images, v5 summaries.
# Reject older projections rather than silently skip newly supported content.
FORMAT = "antigravity-1.5.20-sqlite-step-prefix-v6"
MAX_DATABASE = 256 * 1024 * 1024
MAX_STEPS = 100_000

# Column declarations match the captured native schema. The remaining candidate
# metadata construction follows MIT upstream; native 1.5.20 loading is unverified.
SCHEMA = {
    "trajectory_meta": (
        "trajectory_id text PRIMARY KEY,cascade_id text,trajectory_type integer,source integer"
    ),
    "steps": (
        "idx integer PRIMARY KEY,step_type integer NOT NULL DEFAULT 0,"
        "status integer NOT NULL DEFAULT 0,has_subtrajectory numeric NOT NULL DEFAULT false,"
        "metadata blob,error_details blob,permissions blob,task_details blob,render_info blob,"
        "step_payload blob,step_format integer NOT NULL DEFAULT 0"
    ),
    "gen_metadata": "idx integer PRIMARY KEY,data blob,size integer NOT NULL DEFAULT 0",
    "executor_metadata": "idx integer PRIMARY KEY,data blob",
    "parent_references": "idx integer PRIMARY KEY,data blob",
    "trajectory_metadata_blob": 'id text PRIMARY KEY DEFAULT "main",data blob',
    "battle_mode_infos": "idx integer PRIMARY KEY,data blob",
}


@dataclass(frozen=True)
class Snapshot:
    events: tuple[PortableEvent, ...]
    cursor: NativeCursor
    losses: tuple[LossCounter, ...]


def session_id(value):
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError
    except (ValueError, AttributeError) as error:
        raise HistoryConflict("Antigravity session identity is invalid") from error
    return value


def _create(db):
    for table, declaration in SCHEMA.items():
        db.execute(f'CREATE TABLE "{table}" ({declaration})')
    db.execute("CREATE INDEX idx_steps_status ON steps(status)")
    db.execute("CREATE INDEX idx_steps_step_type ON steps(step_type)")


def _warn_fields(value, known, optional=(), *, operation="read_history"):
    native_fields("Antigravity", value, known, optional, operation=operation)


def _schema(db):
    """Select known columns by name; optional metadata is not schema authority."""
    with closing(sqlite3.connect(":memory:")) as expected:
        _create(expected)
        objects = db.execute(
            "SELECT type,name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"
        ).fetchall()
        tables = {name for kind, name in objects if kind == "table"}
        required = {
            "trajectory_meta": {"trajectory_id", "cascade_id"},
            "steps": {
                "idx",
                "step_type",
                "status",
                "has_subtrajectory",
                "step_payload",
                "step_format",
            },
        }
        for name in sorted(tables - set(SCHEMA)):
            warn_native(
                "Antigravity",
                "read_history",
                ("table", name),
                f"warning: Antigravity read_history: additional native table {name!a:.80}",
            )
        projection = {}
        for table in SCHEMA:
            if table not in tables:
                if table in required:
                    raise HistoryConflict(f"Antigravity read_history requires native table {table}")
                warn_native(
                    "Antigravity",
                    "read_history",
                    ("table", table),
                    f"warning: Antigravity read_history: missing optional native table {table}",
                )
                continue
            columns = {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
            known = [row[1] for row in expected.execute(f'PRAGMA table_info("{table}")')]
            missing = required.get(table, set()) - columns
            if missing:
                raise HistoryConflict(
                    f"Antigravity read_history requires native field {table}.{sorted(missing)[0]}"
                )
            for name in sorted(columns - set(known)):
                warn_native(
                    "Antigravity",
                    "read_history",
                    (table, name),
                    "warning: Antigravity read_history: additional native field "
                    f"{table}.{name!a:.80}",
                )
            for name in sorted(set(known) - columns):
                warn_native(
                    "Antigravity",
                    "read_history",
                    (table, name),
                    "warning: Antigravity read_history: missing optional native field "
                    f"{table}.{name}",
                )
            # Fixed known names only, never interpolate an untrusted SQL identifier.
            projection[table] = ",".join(
                f'"{name}"' if name in columns else "NULL" for name in known
            )
        return projection


def _prefix(native_id, trajectory_id, rows):
    digest = hashlib.sha256()
    digest.update(json.dumps([FORMAT, native_id, trajectory_id]).encode())
    for row in rows:
        for value in row:
            raw = b"b" + value if isinstance(value, bytes) else b"j" + json.dumps(value).encode()
            digest.update(len(raw).to_bytes(8, "big"))
            digest.update(raw)
    return digest.hexdigest()


def _losses(counts):
    return tuple(LossCounter(reason, count) for reason, count in sorted(counts.items()) if count)


def _external_text(payload, losses):
    """Read AgentMessage.content, never the SystemMessage's system/context text.

    Field identities come from the pinned ELF descriptors; the earlier native
    SEND established101/114 and receiving USER semantics, not retained body bytes.
    """
    agent = one(payload, 4, 2, required=False)
    _warn_fields(
        dict.fromkeys(n for n, _, _ in payload), {4}, operation="read_history system-step payload"
    )
    losses["antigravity.omitted_system_message_fields"] += sum(
        number != 4 for number, _, _ in payload
    )
    if agent is None:
        return None
    message = fields(agent)
    _warn_fields(
        dict.fromkeys(n for n, _, _ in message),
        {3, 4, 9, 11},
        operation="read_history agent message",
    )
    text = one(message, 4, 2, required=False)
    embedded_step = one(message, 9, 2, required=False)
    if text is not None and embedded_step is not None:
        raise HistoryConflict("Antigravity agent message oneof is ambiguous")
    losses["antigravity.omitted_agent_message_fields"] += sum(
        number != 4 for number, _, _ in message
    )
    hidden = one(message, 11, 0, required=False)
    if hidden not in (None, 0, 1):
        raise HistoryConflict("Antigravity agent message visibility is invalid")
    sender = one(message, 3, 2, required=False)
    if hidden == 1 and sender == b"system":
        losses["antigravity.omitted_runtime_system_message"] += 1
        return None
    return text


def _text(items, number, *, required=True):
    value = one(items, number, 2, required=required)
    try:
        return value.decode("utf-8") if value is not None else None
    except UnicodeError as error:
        raise HistoryConflict("Antigravity tool text is invalid") from error


def _tool_call(raw):
    value = fields(raw)
    _warn_fields(
        dict.fromkeys(n for n, _, _ in value), {1, 2, 3, 4, 5}, operation="read_history tool call"
    )
    identity, name = _text(value, 1), _text(value, 2)

    def pairs(items):
        result = {}
        for key, item in items:
            if key in result:
                raise ValueError
            result[key] = item
        return result

    def constant(_):
        raise ValueError

    try:
        argument_text = _text(value, 3, required=False)
        if not argument_text and any(one(value, n, 2, required=False) for n in (4, 5)):
            raise ValueError
        arguments = json.loads(
            argument_text or "{}",
            object_pairs_hook=pairs,
            parse_constant=constant,
        )
        if not identity or not name or not isinstance(arguments, dict):
            raise ValueError
        json.dumps(arguments, sort_keys=True, ensure_ascii=False, allow_nan=False)
        content = ToolCallContent(identity, name, arguments)
    except (ValueError, TypeError, RecursionError, GitHarnessError) as error:
        raise HistoryConflict("Antigravity tool call is invalid") from error
    return content, sum(number not in (1, 2, 3) for number, _, _ in value)


def _same_call(left, right):
    return (
        left.call_id == right.call_id
        and left.name == right.name
        and json.dumps(left.arguments, sort_keys=True, ensure_ascii=False, allow_nan=False)
        == json.dumps(right.arguments, sort_keys=True, ensure_ascii=False, allow_nan=False)
    )


def _event(trajectory, native_id, index, kind, content, role, block=None):
    provenance = Provenance("antigravity", native_id, index, f"{trajectory}:{index}", block)
    event = PortableEvent(canonical_event_id(provenance), provenance, kind, content, role)
    encode_event(event)
    return event


def _media_images(payload, formats, losses):
    """Read pinned Media inline bytes or legacy ImageData; never resolve references."""
    images = []
    for number, kind, raw in payload:
        if number not in formats:
            continue
        if kind != 2:
            raise HistoryConflict("Antigravity image field encoding is invalid")
        media = fields(raw)
        legacy = formats[number]
        _warn_fields(
            dict.fromkeys(n for n, _, _ in media),
            {1, 2} if legacy else {1, 2, 3, 5},
            operation="read_history image metadata",
        )
        try:
            mime = _text(media, 2 if legacy else 1, required=False)
            data = _text(media, 1, required=False) if legacy else one(media, 2, 2, required=False)
        except HistoryConflict as error:
            raise HistoryConflict("Antigravity image metadata is invalid") from error
        if not legacy:
            # URI5 is independent metadata; only inline2/blobref3 share data oneof0.
            blobref = one(media, 3, 2, required=False)
            if data is not None and blobref is not None:
                raise HistoryConflict("Antigravity media data oneof is ambiguous")
        losses["antigravity.omitted_image_fields"] += sum(
            n not in ((1, 2) if legacy else (1, 2, 3)) for n, _, _ in media
        )
        if mime not in {"image/gif", "image/jpeg", "image/png", "image/webp"}:
            losses["antigravity.unsupported_image_mime"] += 1
            continue
        if data is None:
            losses["antigravity.image_without_inline_data"] += 1
            continue
        try:
            if legacy:
                decoded = base64.b64decode(data.replace("\r", "").replace("\n", ""), validate=True)
                encoded = base64.b64encode(decoded).decode("ascii")
                if encoded != data:
                    losses["antigravity.normalized_image_base64"] += 1
            else:
                decoded = data
                encoded = base64.b64encode(data).decode("ascii")
            if not decoded:
                raise ValueError
        except (ValueError, UnicodeError, binascii.Error) as error:
            raise HistoryConflict("Antigravity inline image data is invalid") from error
        images.append(Image(mime, encoded))
    return tuple(images)


def _image_fields(number, images):
    return b"".join(
        bytes_field(
            number,
            text_field(1, image.mime_type)
            + bytes_field(2, base64.b64decode(image.data_base64, validate=True)),
        )
        for image in images
    )


def _tool_output(step_type, payload, losses):
    if step_type == 132:
        _warn_fields(
            dict.fromkeys(n for n, _, _ in payload),
            {1, 2},
            operation="read_history generic-tool payload",
        )
        result = fields(one(payload, 2, 2))
        _warn_fields(
            dict.fromkeys(n for n, _, _ in result),
            {1, 4},
            operation="read_history generic-tool result",
        )
        losses["antigravity.omitted_tool_fields"] += sum(n not in (1, 4) for n, _, _ in result)
        losses["antigravity.omitted_tool_fields"] += sum(n not in (1, 2) for n, _, _ in payload)
        return _text(result, 1, required=False) or ""
    if step_type == 38:
        _warn_fields(
            dict.fromkeys(n for n, _, _ in payload),
            {2, 3, 5, 6},
            operation="read_history MCP result",
        )
        losses["antigravity.omitted_tool_fields"] += sum(
            n not in (2, 3, 5, 6) for n, _, _ in payload
        )
        return _text(payload, 3, required=False) or ""
    if step_type == 8:
        _warn_fields(
            dict.fromkeys(n for n, _, _ in payload), {4, 9}, operation="read_history file result"
        )
        content = _text(payload, 4, required=False)
        selected = 4 if content is not None else 9
        losses["antigravity.omitted_tool_fields"] += sum(n != selected for n, _, _ in payload)
        return content if content is not None else (_text(payload, 9, required=False) or "")
    if step_type == 21:
        _warn_fields(
            dict.fromkeys(n for n, _, _ in payload),
            {4, 5, 21, 26},
            operation="read_history command result",
        )
        for number in (21, 26):
            raw = one(payload, number, 2, required=False)
            if raw is not None:
                output = fields(raw)
                _warn_fields(
                    dict.fromkeys(n for n, _, _ in output),
                    {1, 2},
                    operation="read_history command output",
                )
                full = _text(output, 1, required=False)
                if full is None:
                    full = _text(output, 2, required=False)
                    if full is not None:
                        losses["antigravity.truncated_tool_result"] += 1
                losses["antigravity.omitted_tool_fields"] += sum(n != number for n, _, _ in payload)
                losses["antigravity.omitted_tool_fields"] += sum(
                    n not in (1, 2) for n, _, _ in output
                )
                return full or ""
        numbers = (4, 5)
    else:  # source-verified shell_exec output and error_message
        numbers = (3, 4)
        _warn_fields(
            dict.fromkeys(n for n, _, _ in payload),
            set(numbers),
            operation="read_history shell result",
        )
    values = [_text(payload, n, required=False) for n in numbers]
    losses["antigravity.omitted_tool_fields"] += sum(n not in numbers for n, _, _ in payload)
    if all(v is not None for v in values):
        losses["antigravity.tool_output_channels_encoded"] += 1
        return json.dumps(
            dict(
                zip(
                    ("stdout", "stderr") if step_type == 21 else ("output", "error_message"),
                    values,
                    strict=True,
                )
            ),
            ensure_ascii=False,
            separators=(",", ":"),
        )
    return next((v for v in values if v is not None), "")


def _project_rows(rows, native_id, trajectory):
    """Adapt MIT projection using exact current metadata IDs, not FIFO guesses.

    A planner row and all its completed results form one checkpointable prefix.
    Native raw rows remain cursor authority; block identities keep multi-call rows distinct.
    """
    pending, seen, projected, completed = {}, set(), [], []
    payload_fields = {14: 19, 15: 20, 23: 30, 101: 114, 132: 140, 8: 14, 21: 28, 38: 47, 112: 127}
    for index, row in enumerate(rows):
        events, losses = [], Counter()
        projected.append((events, losses))
        losses["antigravity.omitted_native_metadata"] += sum(v is not None for v in row[4:9])
        if row[1] not in payload_fields:
            losses["antigravity.unsupported_step"] += 1
            continue
        outer = fields(row[9])
        _warn_fields(dict.fromkeys(n for n, _, _ in outer), {1, 4, 5, payload_fields[row[1]]})
        if one(outer, 1, 0) != row[1] or one(outer, 4, 0) != row[2]:
            raise HistoryConflict("Antigravity row and protobuf envelope disagree")
        payload = fields(one(outer, payload_fields[row[1]], 2))
        if row[1] == 14:
            _warn_fields(
                dict.fromkeys(n for n, _, _ in payload),
                {2, 5, 9},
                operation="read_history user-step payload",
            )
        elif row[1] == 15:
            _warn_fields(
                dict.fromkeys(n for n, _, _ in payload),
                {1, 7, 20},
                operation="read_history assistant-step payload",
            )
        if row[1] == 23:
            _warn_fields(
                dict.fromkeys(n for n, _, _ in payload),
                {5},
                operation="read_history compaction payload",
            )
            if row[2] != 3:
                losses["antigravity.unsuccessful_compaction"] += 1
                continue
            summary = one(payload, 5, 2, required=False)
            losses["antigravity.omitted_compaction_fields"] += sum(n != 5 for n, _, _ in payload)
            if summary is None:
                losses["antigravity.compaction_without_session_summary"] += 1
            else:
                try:
                    summary = summary.decode("utf-8")
                except UnicodeError as error:
                    raise HistoryConflict("Antigravity compaction summary is invalid") from error
                events.append(
                    _event(
                        trajectory,
                        native_id,
                        index,
                        EventKind.COMPACTION,
                        CompactionContent(summary),
                        None,
                    )
                )
            continue
        if row[1] in (14, 15, 101):
            image_formats = (
                {5: True, 9: False} if row[1] == 14 else {20: False} if row[1] == 15 else {}
            )
            images = _media_images(payload, image_formats, losses)
            if row[1] == 101:
                raw_text = _external_text(payload, losses)
            else:
                allowed = 2 if row[1] == 14 else 1
                raw_text = one(payload, allowed, 2, required=False)
                losses["antigravity.omitted_message_fields"] += sum(
                    n not in ((1, 7, 20) if row[1] == 15 else (2, 5, 9)) for n, _, _ in payload
                )
            if raw_text is not None or images:
                try:
                    text = raw_text.decode("utf-8") if raw_text is not None else ""
                except UnicodeError as error:
                    raise HistoryConflict("Antigravity message text is invalid") from error
                events.append(
                    _event(
                        trajectory,
                        native_id,
                        index,
                        EventKind.MESSAGE,
                        MessageContent(text, images),
                        Role.ASSISTANT if row[1] == 15 else Role.USER,
                    )
                )
            elif (
                not losses["antigravity.omitted_runtime_system_message"]
                and not (row[1] == 15 and any(n == 7 for n, _, _ in payload))
                and not any(n in image_formats for n, _, _ in payload)
            ):
                losses["antigravity.missing_message_text"] += 1
            if row[1] == 15:
                if any(n == 7 and k != 2 for n, k, _ in payload):
                    raise HistoryConflict("Antigravity planner tool encoding is invalid")
                for block, raw in enumerate(v for n, k, v in payload if (n, k) == (7, 2)):
                    call, omitted = _tool_call(raw)
                    if call.call_id in seen:
                        raise HistoryConflict("Antigravity tool call identity is repeated")
                    seen.add(call.call_id)
                    pending[call.call_id] = (index, call)
                    losses["antigravity.omitted_tool_fields"] += omitted
                    events.append(
                        _event(
                            trajectory,
                            native_id,
                            index,
                            EventKind.TOOL_CALL,
                            call,
                            Role.ASSISTANT,
                            block,
                        )
                    )
            continue
        metadata = one(outer, 5, 2, required=False)
        metadata_fields = fields(metadata) if metadata is not None else ()
        column_fields = fields(row[4]) if row[4] is not None else ()
        _warn_fields(
            dict.fromkeys(n for n, _, _ in metadata_fields),
            {4},
            operation="read_history tool metadata",
        )
        _warn_fields(
            dict.fromkeys(n for n, _, _ in column_fields),
            {4},
            operation="read_history tool metadata column",
        )
        native_call = one(metadata_fields, 4, 2, required=False)
        column_call = one(column_fields, 4, 2, required=False)
        if (
            native_call is not None
            and column_call is not None
            and not _same_call(_tool_call(native_call)[0], _tool_call(column_call)[0])
        ):
            raise HistoryConflict("Antigravity tool metadata columns disagree")
        native_call = column_call if column_call is not None else native_call
        mcp_call = one(payload, 2, 2, required=False) if row[1] == 38 else None
        if native_call is None and mcp_call is None:
            # Internal context steps can have no tool identity. Never guess a pending call.
            losses["antigravity.unlinked_tool_step"] += 1
            continue
        call, omitted = _tool_call(native_call if native_call is not None else mcp_call)
        if (
            native_call is not None
            and mcp_call is not None
            and not _same_call(_tool_call(mcp_call)[0], call)
        ):
            raise HistoryConflict("Antigravity tool result identities disagree")
        planned = pending.pop(call.call_id, None)
        if planned is not None:
            if not _same_call(planned[1], call):
                raise HistoryConflict("Antigravity completed tool differs from its call")
            completed.append((planned[0], index))
            block = None
        elif call.call_id in seen:
            raise HistoryConflict("Antigravity tool result identity is repeated")
        else:
            seen.add(call.call_id)
            losses["antigravity.reconstructed_tool_call"] += 1
            events.append(
                _event(trajectory, native_id, index, EventKind.TOOL_CALL, call, Role.ASSISTANT, 0)
            )
            block = 1
        losses["antigravity.omitted_tool_fields"] += omitted
        images = ()
        if row[1] == 132:
            images = _media_images(fields(one(payload, 2, 2)), {4: False}, losses)
        elif row[1] == 38:
            images = _media_images(payload, {5: True, 6: False}, losses)
        content = ToolResultContent(
            call.call_id, _tool_output(row[1], payload, losses), images, is_error=row[2] == 7
        )
        events.append(
            _event(trajectory, native_id, index, EventKind.TOOL_RESULT, content, Role.TOOL, block)
        )
    end = min((index for index, _ in pending.values()), default=len(rows))
    # A resolved call can also cross this cut. Descending starts propagate any
    # earlier cut through all enclosing/interleaved pairs without splitting one.
    for start, finish in sorted(completed, reverse=True):
        if start < end <= finish:
            end = start
    return projected, end


def decode(data: bytes, native_id: str, cursor: NativeCursor | None = None) -> Snapshot:
    """Decode a complete immutable SQLite backup; never open a native profile.

    Events follow the supplied step cursor; losses cover the full validated prefix
    and current omitted auxiliary records, including when no new step exists.
    A live WAL main file without its committed WAL pages is NOT such a backup.
    The caller must first make a coherent SQLite backup, including committed WAL.
    """
    session_id(native_id)
    if not isinstance(data, bytes) or not 0 < len(data) <= MAX_DATABASE:
        raise HistoryConflict("Antigravity database size is invalid")
    if len(data) < 100 or not data.startswith(b"SQLite format 3\0"):
        raise HistoryConflict("Antigravity database header is invalid")
    if data[18:20] == b"\x02\x02":
        # sqlite3_deserialize cannot open WAL-mode images in memory. SQLite's
        # documented workaround changes these two format bytes on the input
        # COPY, not a native file. Backup pages and native row-prefix facts stay
        # identical. https://www.sqlite.org/c3ref/deserialize.html
        data = data[:18] + b"\x01\x01" + data[20:]
    elif data[18:20] != b"\x01\x01":
        raise HistoryConflict("Antigravity SQLite file format is unsupported")
    try:
        with closing(sqlite3.connect(":memory:")) as db:
            db.deserialize(data)
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA query_only=ON")
            if db.execute("PRAGMA integrity_check(1)").fetchone() != ("ok",):
                raise HistoryConflict("Antigravity database integrity failed")
            projection = _schema(db)
            identities = db.execute(
                "SELECT " + projection["trajectory_meta"] + " FROM trajectory_meta"
            ).fetchall()
            if len(identities) != 1 or identities[0][1] != native_id:
                raise HistoryConflict("Antigravity database identity is ambiguous or changed")
            trajectory_id = session_id(identities[0][0])
            if db.execute("SELECT count(*) FROM steps").fetchone()[0] > MAX_STEPS:
                raise HistoryConflict("Antigravity database has too many steps")
            rows = db.execute(
                "SELECT " + projection["steps"] + " FROM steps ORDER BY idx"
            ).fetchall()
            auxiliary_records = sum(
                db.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
                for table in projection
                if table not in ("steps", "trajectory_meta")
            )
    except sqlite3.Error as error:
        # SQLite's stable result name is useful without exposing native values.
        name = getattr(error, "sqlite_errorname", "SQLITE_ERROR")
        raise HistoryConflict(f"Antigravity database is invalid ({name})") from error

    end = len(rows)
    for index, row in enumerate(rows):
        if row[0] != index or any(type(row[i]) is not int for i in (0, 1, 2, 3, 10)):
            raise HistoryConflict("Antigravity step identity or storage type is invalid")
        if row[3] != 0 or row[10] != 0:
            raise HistoryConflict("Antigravity linked trajectory or step encoding is unsupported")
        if any(value is not None and not isinstance(value, bytes) for value in row[4:10]):
            raise HistoryConflict("Antigravity native blob storage is invalid")
        if row[2] not in (3, 7):
            end = index
            break  # Do not checkpoint a mutable/incomplete step or anything after it.
    projected, end = _project_rows(rows[:end], native_id, trajectory_id)
    start = 0
    if cursor is not None:
        if (
            cursor.harness != "antigravity"
            or cursor.session_id != native_id
            or cursor.format_version != FORMAT
            or type(cursor.record_count) is not int
            or not 0 <= cursor.record_count <= end
            or cursor.byte_offset is not None
            or cursor.branch_head is not None
            or cursor.last_record_id is not None
            or cursor.prefix_sha256
            != _prefix(native_id, trajectory_id, rows[: cursor.record_count])
        ):
            raise HistoryConflict("Antigravity native prefix changed")
        start = cursor.record_count
    events, losses = [], Counter()
    losses["antigravity.omitted_auxiliary_records"] += auxiliary_records
    for index, (additions, omitted) in enumerate(projected[:end]):
        if index >= start:
            events.extend(additions)
        losses.update(omitted)
    return Snapshot(
        tuple(events),
        NativeCursor(
            "antigravity", native_id, FORMAT, end, _prefix(native_id, trajectory_id, rows[:end])
        ),
        _losses(losses),
    )


def serialize_candidate(events, native_id: str, trajectory_id: str, cwd: Path, timestamp: str):
    """Build bytes only. Native 1.5.20 import/resume is NOT verified by roundtrip.

    The caller must separately prove native admission, fresh exclusive publication,
    complete selection state and resume before exposing WRITE_HISTORY support.
    """
    session_id(native_id)
    session_id(trajectory_id)
    if trajectory_id == native_id:
        raise HistoryConflict("Antigravity conversation and trajectory identities must differ")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.timestamp() < 0 or not cwd.is_absolute():
            raise ValueError
        seconds = int(parsed.timestamp())
    except (ValueError, TypeError, AttributeError, OverflowError) as error:
        raise HistoryConflict("Antigravity candidate timestamp or workspace is invalid") from error
    rows, losses, pending, seen, native_ids = [], Counter(), {}, set(), set()
    checkpoints = 0

    def append(step_type, payload_field, message, *, status=3, call=None, error=None):
        if len(rows) == MAX_STEPS:
            raise HistoryConflict("Antigravity candidate has too many steps")
        index = len(rows)
        reference = (
            text_field(1, trajectory_id) + integer_field(2, index) + text_field(4, native_id)
        )
        metadata = bytes_field(20, reference)
        if call is not None:
            metadata = bytes_field(4, call) + metadata
        envelope = (
            integer_field(1, step_type)
            + integer_field(4, status)
            + bytes_field(5, metadata)
            + bytes_field(payload_field, message)
        )
        if error is not None:
            envelope += bytes_field(31, error)
        rows.append((index, step_type, status, 0, metadata, error, None, None, None, envelope, 0))

    def call_bytes(call):
        return (
            text_field(1, call.call_id)
            + text_field(2, call.name)
            + text_field(
                3,
                json.dumps(
                    call.arguments,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                    allow_nan=False,
                ),
            )
        )

    def message_id():
        return str(
            UUID(bytes=hashlib.sha256(f"{native_id}:{len(rows)}".encode()).digest()[:16], version=4)
        )

    for event in events:
        encode_event(event)
        if event.kind not in (
            EventKind.MESSAGE,
            EventKind.TOOL_CALL,
            EventKind.TOOL_RESULT,
            EventKind.COMPACTION,
        ):
            losses["antigravity.unsupported_event"] += 1
            continue
        if event.timestamp is not None:
            losses["antigravity.omitted_timestamp"] += 1
        if event.kind == EventKind.COMPACTION:
            # Portable summaries carry no native cut/branch/index metadata.
            # Preserve every earlier row; never infer a rewind or delete a prefix.
            append(23, 30, integer_field(1, checkpoints) + text_field(5, event.content.summary))
            checkpoints += 1
            losses["antigravity.compaction_boundary_normalized"] += 1
            losses["antigravity.compaction_role_normalized"] += event.role is not None
        elif event.kind == EventKind.MESSAGE:
            if event.role == Role.USER:
                append(
                    14,
                    19,
                    text_field(2, event.content.text) + _image_fields(9, event.content.images),
                )
            else:
                # Pinned default serializer omits planner media from model context.
                # Retain its native bytes and portable originals; report that loss.
                losses["antigravity.default_assistant_image_context_omitted"] += len(
                    event.content.images
                )
                append(
                    15,
                    20,
                    text_field(1, event.content.text)
                    + text_field(6, message_id())
                    + _image_fields(20, event.content.images),
                )
        elif event.kind == EventKind.TOOL_CALL:
            call = event.content
            key = (event.provenance.harness, event.provenance.session_id, call.call_id)
            if key in seen:
                raise HistoryConflict("Antigravity candidate tool call identity is repeated")
            seen.add(key)
            identifier, attempt = call.call_id, len(seen)
            while identifier in native_ids:
                identifier = f"{call.call_id}-git-harness-{attempt}"
                attempt += 1
            if identifier != call.call_id:
                losses["antigravity.renamed_tool_call_id"] += 1
                call = ToolCallContent(identifier, call.name, call.arguments)
            native_ids.add(identifier)
            pending[key] = call
            append(15, 20, text_field(6, message_id()) + bytes_field(7, call_bytes(call)))
            if event.role is None:
                losses["antigravity.tool_role_normalized"] += 1
        else:
            result = event.content
            key = (event.provenance.harness, event.provenance.session_id, result.call_id)
            call = pending.pop(key, None)
            if call is None:
                raise HistoryConflict("Antigravity candidate tool result has no linked call")
            args = b"".join(
                bytes_field(
                    1,
                    text_field(1, key)
                    + text_field(
                        2,
                        json.dumps(
                            value,
                            ensure_ascii=False,
                            sort_keys=True,
                            separators=(",", ":"),
                            allow_nan=False,
                        ),
                    ),
                )
                for key, value in sorted(call.arguments.items())
            )
            # Adapt MIT generic result and result-side metadata4 replay linkage.
            append(
                132,
                140,
                args + bytes_field(2, text_field(1, result.text) + _image_fields(4, result.images)),
                status=7 if result.is_error else 3,
                call=call_bytes(call),
                # Supply Native's separate error channel as well as the generic result.
                # Pinned defaultStatusOutputString reads short_error2 for status7.
                error=(
                    text_field(1, result.text)
                    + text_field(2, result.text)
                    + text_field(9, result.text)
                )
                if result.is_error
                else None,
            )
            if event.role is None:
                losses["antigravity.tool_role_normalized"] += 1
    if pending:
        raise HistoryConflict("Antigravity candidate requires completed tool pairs")
    if not rows or not any(row[1] == 14 for row in rows) or len(rows) > MAX_STEPS:
        raise HistoryConflict("Antigravity candidate requires a bounded user history")
    uri = cwd.as_uri()
    root_metadata = (
        bytes_field(2, integer_field(1, seconds))
        + text_field(6, native_id)
        + text_field(18, "default-cli-project")
        + bytes_field(1, text_field(1, uri))
        + text_field(7, uri)
    )
    with closing(sqlite3.connect(":memory:")) as db:
        _create(db)
        db.execute("INSERT INTO trajectory_meta VALUES(?,?,4,17)", (trajectory_id, native_id))
        db.executemany("INSERT INTO steps VALUES(?,?,?,?,?,?,?,?,?,?,?)", rows)
        db.execute("INSERT INTO trajectory_metadata_blob VALUES('main',?)", (root_metadata,))
        # Native 1.5.20 rejects existing version-zero databases as uninitialized.
        # This fresh database uses its captured schema version; readers stay unchanged.
        db.execute("PRAGMA user_version=1")
        db.commit()
        data = db.serialize()
    if len(data) > MAX_DATABASE:
        raise HistoryConflict("Antigravity candidate exceeds the database bound")
    return data, _losses(losses)
