"""Coherent read-only native SQLite backup; no initialization or live-file edits."""

import os
import sqlite3
import stat
from contextlib import closing
from dataclasses import replace
from pathlib import Path

from ...history import HistoryConflict, NativeCursor, _cursor_record
from ...runtime import Budget
from ..base import Capability, MissingHistory, ReadHistoryResult, Unsupported
from . import read_context, runtime
from .history import FORMAT, MAX_DATABASE, decode


def read(request):
    request = replace(request, session=read_context.resolve(request.session))
    imported = None  # Legacy import evidence is consulted only for conversion.
    origin = {"home": str(read_context.home(request.session))}
    if request.dry_run:
        return Unsupported(
            Capability.READ_HISTORY, "Antigravity strict WAL preview is not verified"
        )
    budget = Budget(request.timeout)
    path = (
        Path(origin["home"])
        / ".gemini/antigravity-cli/conversations"
        / (request.session.session_id + ".db")
    )
    if request.session.history_path is not None and request.session.history_path != path:
        raise HistoryConflict("Antigravity captured history path differs")
    if request.cache is not None:
        from ..base import cached_history

        return cached_history(request, path, lambda: read(replace(request, cache=None)))
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError:
        cursor = request.cursor
        if cursor is not None:
            if not isinstance(cursor, NativeCursor):
                raise HistoryConflict("Antigravity missing source has an invalid cursor") from None
            _cursor_record(cursor)
            if (cursor.harness, cursor.session_id, cursor.format_version) != (
                "antigravity",
                request.session.session_id,
                FORMAT,
            ) or any(
                value is not None
                for value in (cursor.byte_offset, cursor.last_record_id, cursor.branch_head)
            ):
                raise HistoryConflict("Antigravity missing source has a foreign cursor") from None
        if imported or (cursor is not None and request.session.history_context is not None):
            return MissingHistory(request.session)  # Absence is not writer inactivity.
        from ...session import process_alive

        if (
            request.allow_empty
            and request.cursor is None
            and request.session.owner
            and process_alive(request.session.owner.process) is True
            and runtime.current(request.session, budget.remaining()).available is True
            and not path.exists()
        ):
            return MissingHistory(request.session, "empty")
        if request.session.owner and process_alive(request.session.owner.process) is False:
            return MissingHistory(
                request.session,
                "empty" if request.allow_empty and request.cursor is None else "not_found",
            )
        return MissingHistory(request.session)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= MAX_DATABASE:
            raise HistoryConflict("Antigravity history file is invalid")
        with (
            closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)) as source,
            closing(sqlite3.connect(":memory:")) as backup,
        ):
            source.execute("PRAGMA trusted_schema=OFF")
            source.execute("PRAGMA query_only=ON")
            source.set_progress_handler(lambda: budget.remaining() <= 0, 1000)
            page_size = source.execute("PRAGMA page_size").fetchone()[0]

            def progress(status, remaining, total):
                budget.remaining()
                if total * page_size > MAX_DATABASE:
                    raise HistoryConflict("Antigravity history backup exceeds limit")

            source.backup(backup, pages=32, progress=progress, sleep=0.01)
            raw = backup.serialize()
        after = path.stat()
        if (after.st_dev, after.st_ino) != (info.st_dev, info.st_ino):
            raise HistoryConflict("Antigravity history file was replaced")
        budget.remaining()
        projection = None
        snapshot = decode(raw, request.session.session_id, request.cursor)
        return ReadHistoryResult(
            replace(request.session, history_path=path),
            snapshot.events,
            snapshot.cursor,
            snapshot.losses,
            projection,
            losses_cumulative=True,
        )
    except sqlite3.Error as error:
        name = getattr(error, "sqlite_errorname", "SQLITE_ERROR")
        raise HistoryConflict(f"Antigravity backup failed ({name})") from error
    finally:
        os.close(fd)
