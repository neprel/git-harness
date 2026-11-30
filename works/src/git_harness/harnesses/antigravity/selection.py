"""Private summary/cache candidate construction adapted from session-migrate.

Revision fefb719088dc0157b16f071065daa30434a0b980, copyright(c)2026 xhluca,
MIT; see THIRD_PARTY_NOTICES.md. Changes: captured1.5.20 summary schema,
pinned summary fields/enums, complete-backup codec and fresh-only publication.
This does not establish native admission, Core writer authority or live-profile
installation. Existing native summary/cache files are deliberately not replaced.
"""

import hashlib
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime

from ...history import HistoryConflict, Role
from .history import decode, session_id
from .wire import bytes_field, integer_field, text_field

SUMMARY_SCHEMA = '''conversation_id TEXT PRIMARY KEY,
title TEXT NOT NULL DEFAULT "",preview TEXT NOT NULL DEFAULT "",
step_count INTEGER NOT NULL DEFAULT 0,last_modified_time datetime NOT NULL,
workspace_uris TEXT NOT NULL,status TEXT NOT NULL DEFAULT "",
source TEXT NOT NULL DEFAULT "",project_id TEXT NOT NULL DEFAULT "",
agent_name TEXT NOT NULL DEFAULT "",parent_conversation_id TEXT NOT NULL DEFAULT "",
nesting_depth INTEGER NOT NULL DEFAULT 0,battle_id TEXT NOT NULL DEFAULT "",
winning_conversation_id TEXT NOT NULL DEFAULT "",not_fully_idle numeric NOT NULL DEFAULT false,
killed numeric NOT NULL DEFAULT false,last_user_input_time datetime NOT NULL,
last_user_input_step_index INTEGER NOT NULL DEFAULT -1,app_data_dir TEXT NOT NULL DEFAULT "",
raw_summary BLOB,group_id TEXT NOT NULL DEFAULT ""'''


def render(data, native_id, trajectory_id, cwd, timestamp):
    """Return fresh index/cache bytes; no profile reads or native invocation."""
    session_id(trajectory_id)
    snapshot = decode(data, native_id)
    if any(
        event.provenance.source_id != f"{trajectory_id}:{event.provenance.record_index}"
        for event in snapshot.events
    ):
        raise HistoryConflict("Antigravity selection trajectory differs")
    users = [event for event in snapshot.events if event.role == Role.USER]
    if not users:
        raise HistoryConflict("Antigravity selection requires user history")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.timestamp() < 0 or not cwd.is_absolute():
            raise ValueError
        seconds = int(parsed.timestamp())
    except (ValueError, TypeError, AttributeError, OverflowError) as error:
        raise HistoryConflict("Antigravity selection timestamp or workspace is invalid") from error
    title, preview = "Imported conversation", users[0].content.text[:16384]
    last = users[-1].provenance.record_index
    uri, at = cwd.as_uri(), parsed.isoformat(sep=" ")
    root = (
        bytes_field(2, integer_field(1, seconds))
        + text_field(6, native_id)
        + text_field(18, "default-cli-project")
        + bytes_field(1, text_field(1, uri))
        + text_field(7, uri)
    )
    instant = integer_field(1, seconds)
    # Native1.5.20 descriptors retain the MIT summary field map; add its verified
    # CLI source17 / CASCADE type4 so the candidate is not an unspecified source.
    summary = (
        text_field(1, title)
        + integer_field(2, snapshot.cursor.record_count)
        + bytes_field(3, instant)
        + text_field(4, trajectory_id)
        + integer_field(5, 1)
        + bytes_field(7, instant)
        + bytes_field(9, text_field(1, uri))
        + bytes_field(10, instant)
        + bytes_field(15, text_field(1, preview))
        + integer_field(16, last)
        + bytes_field(17, root)
        + integer_field(20, 17)
        + integer_field(22, 4)
    )
    values = (
        native_id,
        title,
        preview,
        snapshot.cursor.record_count,
        at,
        json.dumps([uri], ensure_ascii=False, separators=(",", ":")),
        "",
        "antigravity-cli",
        "default-cli-project",
        "",
        "",
        0,
        "",
        "",
        0,
        0,
        at,
        last,
        "antigravity-cli",
        summary,
        "",
    )
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute(f"CREATE TABLE conversation_summaries ({SUMMARY_SCHEMA})")
        for name in ("last_user_input_time", "last_modified_time"):
            db.execute(
                f"CREATE INDEX idx_conversation_summaries_{name} ON conversation_summaries({name})"
            )
        db.execute(
            "INSERT INTO conversation_summaries VALUES(" + ",".join("?" for _ in values) + ")",
            values,
        )
        db.commit()
        database = db.serialize()
    cache = bytes_field(1, text_field(1, native_id) + bytes_field(2, summary))
    return database, cache


def publish_fresh(profile, data, native_id, trajectory_id, cwd, timestamp):
    """Fresh, caller-owned inactive profile ONLY; never replace any existing file.

    Caller owns inactivity/admission. Full existing-profile transactions remain
    outside this private helper. Native/summary/cache bytes become visible whole.
    """
    session_id(native_id)
    database, cache = render(data, native_id, trajectory_id, cwd, timestamp)
    targets = {
        profile / "conversations" / (native_id + ".db"): data,
        profile / "conversation_summaries.db": database,
        profile / "jetbox_summaries_proto.pb": cache,
    }
    if any(os.path.lexists(path) for path in targets):
        raise HistoryConflict("Antigravity fresh selection files already exist")
    published = []
    try:
        for path, raw in targets.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            fd, staged = tempfile.mkstemp(prefix=".git-harness-antigravity-", dir=path.parent)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.link(staged, path)  # Atomic complete create-if-absent, not replacement.
                info = path.stat()
                published.append((path, info.st_dev, info.st_ino))
                directory = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
            finally:
                os.unlink(staged)
    except BaseException:
        for path, device, inode in reversed(published):
            try:
                current = path.lstat()
                if (current.st_dev, current.st_ino) == (device, inode):
                    path.unlink()
            except OSError:
                pass
        raise
    return {
        path.name: {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        for path, raw in targets.items()
    }
