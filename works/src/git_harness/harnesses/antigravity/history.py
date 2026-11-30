"""Private SQLite/protobuf text codec candidate; not native resume support.

Adapted from session-migrate formats/antigravity.py, revision
fefb719088dc0157b16f071065daa30434a0b980, copyright(c)2026 xhluca, MIT;
see THIRD_PARTY_NOTICES.md. Changes: captured 1.5.20 column layout, typed
portable messages, exact row-prefix cursors, explicit omissions and bytes-only
candidate construction. Installation, native selection and writer authority are
deliberately outside this codec and remain unverified/unsupported.
"""

import hashlib
import json
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from uuid import UUID

from ...history import (
    EventKind,
    HistoryConflict,
    LossCounter,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    canonical_event_id,
    encode_event,
)
from .wire import bytes_field, fields, integer_field, one, text_field

VERSION = "1.5.20"
# v1 checkpointed external input101 as unsupported. Reject those cursors so a
# caller cannot silently retain the old omission after upgrading this reader.
FORMAT = "antigravity-1.5.20-sqlite-step-prefix-v2"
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


def _schema(db):
    with closing(sqlite3.connect(":memory:")) as expected:
        _create(expected)
        objects = db.execute(
            "SELECT type,name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"
        ).fetchall()
        if {name for kind, name in objects if kind == "table"} != set(SCHEMA) or any(
            kind not in ("table", "index") for kind, _ in objects
        ):
            raise HistoryConflict("Antigravity database schema is unsupported")
        for table in SCHEMA:
            if (
                db.execute(f'PRAGMA table_info("{table}")').fetchall()
                != expected.execute(f'PRAGMA table_info("{table}")').fetchall()
            ):
                raise HistoryConflict("Antigravity native column declarations changed")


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
    losses["antigravity.omitted_system_message_fields"] += sum(
        number != 4 for number, _, _ in payload
    )
    if agent is None:
        return None
    message = fields(agent)
    text = one(message, 4, 2, required=False)
    embedded_step = one(message, 9, 2, required=False)
    if text is not None and embedded_step is not None:
        raise HistoryConflict("Antigravity agent message oneof is ambiguous")
    losses["antigravity.omitted_agent_message_fields"] += sum(
        number != 4 for number, _, _ in message
    )
    return text


def decode(data: bytes, native_id: str, cursor: NativeCursor | None = None) -> Snapshot:
    """Decode a complete immutable SQLite backup; never open a native profile.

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
            _schema(db)
            identities = db.execute("SELECT * FROM trajectory_meta").fetchall()
            if len(identities) != 1 or identities[0][1] != native_id:
                raise HistoryConflict("Antigravity database identity is ambiguous or changed")
            trajectory_id = session_id(identities[0][0])
            if db.execute("SELECT count(*) FROM steps").fetchone()[0] > MAX_STEPS:
                raise HistoryConflict("Antigravity database has too many steps")
            rows = db.execute("SELECT * FROM steps ORDER BY idx").fetchall()
            auxiliary_records = sum(
                db.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
                for table in SCHEMA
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
        if row[2] != 3:
            end = index
            break  # Do not checkpoint a mutable/incomplete step or anything after it.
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
    if start == 0:
        losses["antigravity.omitted_auxiliary_records"] += auxiliary_records
    for index, row in enumerate(rows[:end]):
        if index >= start:
            losses["antigravity.omitted_native_metadata"] += sum(
                value is not None for value in row[4:9]
            )
        if row[1] not in (14, 15, 101):
            if index >= start:
                losses["antigravity.unsupported_step"] += 1
            continue
        outer = fields(row[9])
        if one(outer, 1, 0) != row[1] or one(outer, 4, 0) != row[2]:
            raise HistoryConflict("Antigravity row and protobuf envelope disagree")
        payload = fields(one(outer, {14: 19, 15: 20, 101: 114}[row[1]], 2))
        # Validate all completed known records, including the checkpointed prefix.
        message_losses = Counter()
        if row[1] == 101:
            raw_text = _external_text(payload, message_losses)
        else:
            allowed = 2 if row[1] == 14 else 1
            raw_text = one(payload, allowed, 2, required=False)
            message_losses["antigravity.omitted_message_fields"] += sum(
                number != allowed for number, _, _ in payload
            )
        if index < start:
            continue
        # Unknown message fields are counted, never flattened into portable text.
        losses.update(message_losses)
        if raw_text is None:
            losses["antigravity.missing_message_text"] += 1
            continue
        try:
            text = raw_text.decode("utf-8")
        except UnicodeError as error:
            raise HistoryConflict("Antigravity message text is invalid") from error
        provenance = Provenance("antigravity", native_id, index, f"{trajectory_id}:{index}")
        event = PortableEvent(
            canonical_event_id(provenance),
            provenance,
            EventKind.MESSAGE,
            MessageContent(text),
            Role.ASSISTANT if row[1] == 15 else Role.USER,
        )
        encode_event(event)
        events.append(event)
    return Snapshot(
        tuple(events),
        NativeCursor(
            "antigravity", native_id, FORMAT, end, _prefix(native_id, trajectory_id, rows[:end])
        ),
        _losses(losses),
    )


@dataclass(frozen=True)
class ReceiverModel:
    plan_model: int
    model_name: str


def _model_config(model):
    if (
        not isinstance(model, ReceiverModel)
        or type(model.plan_model) is not int
        or not 0 < model.plan_model < 2**31
        or not isinstance(model.model_name, str)
        or not model.model_name
    ):
        raise HistoryConflict("Antigravity receiver model is unavailable or invalid")
    return bytes_field(1, integer_field(1, model.plan_model) + text_field(28, model.model_name))


def model_from_receiver(data, native_id, selected_model_id):
    """Extract only the model pair from a complete owned receiver snapshot.

    Caller verifies current origin/selected status ID before and after reading.
    No default, catalog guess, execution ID or unrelated configuration is copied.
    """
    snapshot = decode(data, native_id)
    copied = data[:18] + b"\x01\x01" + data[20:]
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(copied)
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        if db.execute("SELECT count(*) FROM steps").fetchone()[0] != snapshot.cursor.record_count:
            raise HistoryConflict("Antigravity receiver history is incomplete")
        row = db.execute("SELECT data FROM executor_metadata ORDER BY idx DESC LIMIT 1").fetchone()
    if row is None or not isinstance(row[0], bytes):
        raise HistoryConflict("Antigravity receiver has no executor model")
    config = fields(one(fields(row[0]), 10, 2))
    planner = fields(one(config, 1, 2))
    try:
        model = ReceiverModel(one(planner, 1, 0), one(planner, 28, 2).decode("utf-8"))
    except UnicodeError as error:
        raise HistoryConflict("Antigravity receiver model name is invalid") from error
    _model_config(model)
    if model.model_name != selected_model_id:
        raise HistoryConflict("Antigravity receiver model differs from current native selection")
    return model


def serialize_candidate(
    events, native_id: str, trajectory_id: str, cwd: Path, timestamp: str, *, receiver_model=None
):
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
    rows, losses = [], Counter()
    for event in events:
        encode_event(event)
        if event.kind != EventKind.MESSAGE or event.role not in (Role.USER, Role.ASSISTANT):
            losses["antigravity.unsupported_event"] += 1
            continue
        text = event.content.text
        losses["antigravity.omitted_images"] += len(event.content.images)
        if event.timestamp is not None:
            losses["antigravity.omitted_timestamp"] += 1
        if len(rows) == MAX_STEPS:
            raise HistoryConflict("Antigravity candidate has too many steps")
        index = len(rows)
        step_type, payload_field, text_number = (
            (14, 19, 2) if event.role == Role.USER else (15, 20, 1)
        )
        reference = (
            text_field(1, trajectory_id) + integer_field(2, index) + text_field(4, native_id)
        )
        metadata = bytes_field(20, reference)
        message = text_field(text_number, text)
        if event.role == Role.ASSISTANT:
            identity = UUID(
                bytes=hashlib.sha256(f"{native_id}:{index}".encode()).digest()[:16], version=4
            )
            message += text_field(6, str(identity))
        envelope = (
            integer_field(1, step_type)
            + integer_field(4, 3)
            + bytes_field(5, metadata)
            + bytes_field(payload_field, message)
        )
        rows.append((index, step_type, 3, 0, metadata, None, None, None, None, envelope, 0))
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
        if receiver_model is not None:
            # Fresh configuration only: no old execution identity, permissions or prompt.
            metadata = bytes_field(10, _model_config(receiver_model))
            db.execute("INSERT INTO executor_metadata VALUES(0,?)", (metadata,))
        # Native 1.5.20 rejects existing version-zero databases as uninitialized.
        # This fresh database uses its captured schema version; readers stay unchanged.
        db.execute("PRAGMA user_version=1")
        db.commit()
        data = db.serialize()
    if len(data) > MAX_DATABASE:
        raise HistoryConflict("Antigravity candidate exceeds the database bound")
    return data, _losses(losses)
