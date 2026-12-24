"""Private summary/cache candidate construction adapted from session-migrate.

Revision fefb719088dc0157b16f071065daa30434a0b980, copyright(c)2026 xhluca,
MIT; see THIRD_PARTY_NOTICES.md. Changes: captured1.5.20 summary schema,
pinned summary fields/enums, observed additive1.6.4 summary columns, complete-backup
codec and selective inactive publication.
This does not establish native admission, Core writer authority or live-profile
installation. Existing native rows/cache entries are preserved; callers must
verify inactivity before the selective index/cache transaction.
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


# Exact additive PRAGMA table_info signature from Native1.6.4 initialization.
# Match structure, not a version label; unknown declarations remain unsupported.
ADDITIONAL_SUMMARY_COLUMNS = [
    (21, "non_top_level", "numeric", 1, "false", 0),
    (22, "pinned", "numeric", 1, "false", 0),
    (23, "coordinator", "numeric", 1, "false", 0),
    (24, "has_waiting_steps", "numeric", 1, "false", 0),
    (25, "spawner_conversation_id", "TEXT", 1, '""', 0),
]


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
    # Native1.5.20's actual CLI summary omits source20 (default0). This differs
    # from trajectory_meta.source=CLI17; do not copy that value into the summary.
    summary = (
        text_field(1, preview)
        + integer_field(2, snapshot.cursor.record_count)
        + bytes_field(3, instant)
        + text_field(4, trajectory_id)
        + integer_field(5, 1)
        + bytes_field(7, instant)
        + bytes_field(9, text_field(1, uri))
        + bytes_field(10, instant)
        + bytes_field(15, text_field(1, title))
        + integer_field(16, last)
        + bytes_field(17, root)
        + integer_field(22, 4)
    )
    values = (
        native_id,
        title,
        preview,
        snapshot.cursor.record_count,
        at,
        json.dumps([uri], ensure_ascii=False, separators=(",", ":")),
        "CASCADE_RUN_STATUS_IDLE",
        "",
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


def _snapshot(path, limit=2 * 1024 * 1024):
    """Bounded regular-file cache snapshot; no creation or symlink following."""
    import stat

    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError:
        return None, None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise HistoryConflict("Antigravity cache is not a bounded regular file")
        with os.fdopen(os.dup(fd), "rb") as stream:
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise HistoryConflict("Antigravity cache exceeds limit")
        return raw, (info.st_dev, info.st_ino, stat.S_IMODE(info.st_mode))
    finally:
        os.close(fd)


def _replace_cache(path, raw, expected):
    """Compare and publish complete bytes; caller already owns profile inactivity."""
    before, identity = _snapshot(path)
    if (before, identity) != expected:
        raise HistoryConflict("Antigravity cache changed during publication")
    fd, staged = tempfile.mkstemp(prefix=".git-harness-antigravity-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            if identity:
                os.fchmod(stream.fileno(), identity[2])
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if _snapshot(path) != expected:
            raise HistoryConflict("Antigravity cache changed before publication")
        info = os.stat(staged, follow_symlinks=False)
        if identity is None:
            os.link(staged, path)
        else:
            os.replace(staged, path)
        return raw, (info.st_dev, info.st_ino, info.st_mode & 0o777)
    finally:
        if os.path.lexists(staged):
            os.unlink(staged)


def publish_inactive(profile, data, native_id, trajectory_id, cwd, timestamp, timeout, guard):
    """Append a fresh candidate to an existing INACTIVE native index/cache.

    Adapted MIT install_database/_published_summary_cache patterns. The caller
    must verify every known Native/Core writer before and during publication via
    guard(); this helper does not establish inactivity, Core writer authority,
    native admission or projection recovery. No current UI selection is changed.
    Existing rows, tables, indexes and unknown cache fields remain intact.
    """
    import stat

    from ...runtime import Budget
    from .wire import fields, one

    budget = Budget(timeout)
    session_id(native_id)
    generated, entry = render(data, native_id, trajectory_id, cwd, timestamp)
    with closing(sqlite3.connect(":memory:")) as template:
        template.deserialize(generated)
        columns = template.execute("PRAGMA table_info(conversation_summaries)").fetchall()
        values = template.execute("SELECT * FROM conversation_summaries").fetchone()
    summary_path = profile / "conversation_summaries.db"
    cache_path = profile / "jetbox_summaries_proto.pb"
    path = profile / "conversations" / (native_id + ".db")
    if profile.resolve() != profile or profile.is_symlink() or not profile.is_dir():
        raise HistoryConflict("Antigravity inactive profile is not canonical")
    guard()
    budget.remaining()
    # Do not initialize/replace an existing native index. Fresh profiles use the
    # separate exclusive publisher; Native creates its own extra search tables.
    fd = os.open(summary_path, os.O_RDWR | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    native_file = None
    cache_published = None
    cache_original = None
    committed = False
    commit_started = False
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise HistoryConflict("Antigravity native summary is not a regular file")
        with closing(
            sqlite3.connect(
                summary_path.as_uri() + "?mode=rw",
                uri=True,
                timeout=min(0.1, budget.remaining()),
            )
        ) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA synchronous=FULL")
            actual_columns = db.execute("PRAGMA table_info(conversation_summaries)").fetchall()
            if actual_columns not in (columns, columns + ADDITIONAL_SUMMARY_COLUMNS):
                raise HistoryConflict("Antigravity native summary schema differs")
            # These names come only from the fixed in-memory product template.
            # Omitted Native-owned additive fields receive their declared defaults.
            column_names = ",".join('"' + column[1] + '"' for column in columns)
            expected_row = values + ((0, 0, 0, 0, "") if actual_columns != columns else ())
            budget.remaining()
            db.execute("BEGIN IMMEDIATE")
            try:
                current = summary_path.stat()
                if (current.st_dev, current.st_ino) != (info.st_dev, info.st_ino):
                    raise HistoryConflict("Antigravity native summary path changed")
                if (
                    os.path.lexists(path)
                    or db.execute(
                        "SELECT 1 FROM conversation_summaries WHERE conversation_id=?", (native_id,)
                    ).fetchone()
                ):
                    raise HistoryConflict("Antigravity candidate identity already exists")
                cache_original = _snapshot(cache_path)
                for number, kind, value in fields(cache_original[0] or b""):
                    if (number, kind) == (1, 2):
                        key = one(fields(value), 1, 2).decode("utf-8")
                        if key == native_id:
                            raise HistoryConflict("Antigravity cache candidate already exists")
                combined = (cache_original[0] or b"") + entry
                if len(combined) > 2 * 1024 * 1024:
                    raise HistoryConflict("Antigravity combined cache exceeds limit")
                guard()
                budget.remaining()
                path.parent.mkdir(parents=True, exist_ok=True)
                if path.parent.resolve() != path.parent or path.parent.is_symlink():
                    raise HistoryConflict("Antigravity candidate directory changed")
                staged_fd, staged = tempfile.mkstemp(
                    prefix=".git-harness-antigravity-", dir=path.parent
                )
                try:
                    with os.fdopen(staged_fd, "wb") as stream:
                        stream.write(data)
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.link(staged, path)
                    created = path.stat()
                    native_file = (created.st_dev, created.st_ino)
                    directory = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                    try:
                        os.fsync(directory)
                    finally:
                        os.close(directory)
                finally:
                    os.unlink(staged)
                db.execute(
                    "INSERT INTO conversation_summaries ("
                    + column_names
                    + ") VALUES("
                    + ",".join("?" for _ in values)
                    + ")",
                    values,
                )
                guard()
                budget.remaining()
                cache_published = _replace_cache(cache_path, combined, cache_original)
                directory = os.open(profile, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
                guard()
                budget.remaining()
                current = summary_path.stat()
                if (current.st_dev, current.st_ino) != (info.st_dev, info.st_ino):
                    raise HistoryConflict("Antigravity native summary replaced before commit")
                commit_started = True
                db.commit()
                committed = True
            except BaseException:
                # A failed commit can be uncertain. Preserve a potentially
                # committed candidate/cache rather than leave a committed row
                # pointing at deleted history. Never repeat an uncertain write.
                if not commit_started:
                    db.rollback()
                    if cache_published is not None and _snapshot(cache_path) == cache_published:
                        if cache_original[0] is None:
                            cache_path.unlink()
                        else:
                            _replace_cache(cache_path, cache_original[0], cache_published)
                    if cache_published is not None:
                        directory = os.open(profile, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                        try:
                            os.fsync(directory)
                        finally:
                            os.close(directory)
                    if native_file is not None and path.exists():
                        # A writer that just became active may already have
                        # extended our inode or created a SQLite journal/WAL.
                        # Those bytes are no longer ours to remove.
                        from .history import MAX_DATABASE

                        try:
                            current_raw, current_identity = _snapshot(path, MAX_DATABASE)
                            untouched = (
                                current_raw == data
                                and current_identity[:2] == native_file
                                and not any(
                                    os.path.lexists(str(path) + suffix)
                                    for suffix in ("-wal", "-shm", "-journal")
                                )
                            )
                        except (OSError, HistoryConflict):
                            untouched = False
                        if untouched:
                            path.unlink()
                            directory = os.open(
                                path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
                            )
                            try:
                                os.fsync(directory)
                            finally:
                                os.close(directory)
                raise
        guard()
        budget.remaining()
        from .history import MAX_DATABASE

        if _snapshot(path, MAX_DATABASE)[0] != data or _snapshot(cache_path) != cache_published:
            raise HistoryConflict("Antigravity publication readback changed; outcome uncertain")
        current = summary_path.stat()
        if (current.st_dev, current.st_ino) != (info.st_dev, info.st_ino):
            raise HistoryConflict("Antigravity native summary replaced after commit")
        with closing(
            sqlite3.connect(
                summary_path.as_uri() + "?mode=ro",
                uri=True,
                timeout=min(0.1, budget.remaining()),
            )
        ) as verify:
            verify.execute("PRAGMA trusted_schema=OFF")
            if (
                verify.execute(
                    "SELECT * FROM conversation_summaries WHERE conversation_id=?", (native_id,)
                ).fetchone()
                != expected_row
            ):
                raise HistoryConflict("Antigravity summary readback changed; outcome uncertain")
        budget.remaining()
        return {
            "native_id": native_id,
            "candidate_sha256": hashlib.sha256(data).hexdigest(),
            "cache_sha256": hashlib.sha256(cache_published[0]).hexdigest(),
            "summary_committed": committed,
            "native_admission_verified": False,
        }
    except sqlite3.Error as error:
        raise HistoryConflict(
            "Antigravity inactive publication failed; verify outcome before retry"
        ) from error
    finally:
        os.close(fd)
