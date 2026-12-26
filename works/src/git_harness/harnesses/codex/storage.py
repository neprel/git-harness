"""Fresh native rollout publication and exact-session read-only index lookup.

Durable exclusive-publication patterns adapt session-migrate jsonl.py at
fefb719088dc0157b16f071065daa30434a0b980, copyright (c) 2026 xhluca, MIT;
see THIRD_PARTY_NOTICES.md. Python never edits the native database or replaces
existing rollouts. Actual imports resolve native config with a scoped backend.
"""

from __future__ import annotations

import errno
import hashlib
import math
import os
import re
import sqlite3
import stat
import tempfile
import time
import uuid
from contextlib import closing, contextmanager
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from ...history import HistoryConflict, ProjectionBoundary
from ...session import NativeSession
from ..base import MissingHistory, ReadHistoryResult, WriteHistoryResult
from . import read_context
from .history import _json, decode, serialize, session_id


def native_home(environment) -> Path:
    value = environment.get("CODEX_HOME")
    if "CODEX_HOME" in environment and (not isinstance(value, str) or not value.strip()):
        raise HistoryConflict("Codex home must contain an absolute path")
    if value is None:
        parent = environment.get("HOME")
        if not parent:
            raise HistoryConflict("Codex home cannot be identified")
        value = str(Path(parent) / ".codex")
    path = Path(value)
    if not path.is_absolute():
        raise HistoryConflict("relative Codex home is not supported")
    return path.resolve()


def _deadline(timeout):
    if type(timeout) not in {int, float} or not math.isfinite(timeout) or timeout <= 0:
        raise HistoryConflict("Codex history time budget must be positive and finite")
    return time.monotonic() + timeout


def _budget(deadline):
    if time.monotonic() >= deadline:
        raise HistoryConflict("Codex history operation exceeded its time budget")


def _directory_sync(path):
    if os.name == "nt":
        return
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _ensure_directory(path):
    if path.exists():
        return
    _ensure_directory(path.parent)
    try:
        path.mkdir(mode=0o700)
    except FileExistsError:
        if not path.is_dir():
            raise
    _directory_sync(path.parent)


def _create(path: Path, raw: bytes):
    """Publish a complete file with no replacement, including a symlink collision."""
    _ensure_directory(path.parent)
    descriptor, name = tempfile.mkstemp(prefix=".git-harness-import-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
        _directory_sync(path.parent)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def _regular_file(path):
    try:
        descriptor = os.open(
            path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
        )
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise HistoryConflict("Codex history must be a regular file") from error
        raise
    with os.fdopen(descriptor, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise HistoryConflict("Codex history must be a regular file")
        yield stream


def _rollout_path(home, path):
    pattern = r"rollout-[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}-[0-9]{2}-[0-9]{2}-[0-9a-f-]{36}\.jsonl"
    if (
        not path.is_absolute()
        or not re.fullmatch(pattern, path.name)
        or not any(
            path.resolve().is_relative_to(root.resolve())
            for root in (home / "sessions", home / "archived_sessions")
        )
    ):
        raise HistoryConflict("Codex rollout is outside supported native history paths")
    return path


def _sidecar_path(home, native_id):
    return home / ".git-harness-imports" / (session_id(native_id) + ".json")


def _sidecar(home, native_id):
    path = _sidecar_path(home, native_id)
    if not path.exists() and not path.is_symlink():
        return None
    if path.is_symlink():
        raise HistoryConflict("Codex import evidence cannot be a symlink")
    try:
        with _regular_file(path) as stream:
            value = _json(stream.read())
        projection = value["projection"]
        relative = Path(value["relative_path"])
        if (
            set(value)
            != {
                "version",
                "session_id",
                "relative_path",
                "prefix_sha256",
                "byte_offset",
                "record_count",
                "projection",
            }
            or type(value["version"]) is not int
            or value["version"] != 1
            or value["session_id"] != native_id
            or relative.is_absolute()
            or ".." in relative.parts
            or relative.parts[:1] != ("sessions",)
            or not relative.name.endswith("-" + native_id + ".jsonl")
            or type(value["byte_offset"]) is not int
            or value["byte_offset"] <= 0
            or type(value["record_count"]) is not int
            or value["record_count"] <= 0
            or not isinstance(value["prefix_sha256"], str)
            or len(value["prefix_sha256"]) != 64
            or any(character not in "0123456789abcdef" for character in value["prefix_sha256"])
            or set(projection) != {"canonical_revision", "event_count", "last_event_id"}
            or type(projection["canonical_revision"]) is not int
            or projection["canonical_revision"] < 0
            or type(projection["event_count"]) is not int
            or projection["event_count"] < 0
            or (projection["event_count"] == 0 and projection["last_event_id"] is not None)
            or (
                projection["event_count"] > 0
                and (
                    not isinstance(projection["last_event_id"], str)
                    or not projection["last_event_id"]
                )
            )
        ):
            raise ValueError
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError) as error:
        raise HistoryConflict("Codex import evidence is malformed") from error
    return value


def _index(home, native_id, cwd, deadline):
    database = home / "state_5.sqlite"
    if database.is_symlink():
        raise HistoryConflict("Codex native index cannot be a symlink")
    if not database.exists():
        return None
    if not stat.S_ISREG(database.stat().st_mode):
        raise HistoryConflict("Codex native index must be a regular file")
    try:
        _budget(deadline)
        with closing(
            sqlite3.connect(
                database.as_uri() + "?mode=ro",
                uri=True,
                timeout=min(1, max(0.001, deadline - time.monotonic())),
            )
        ) as connection:
            connection.execute("PRAGMA query_only=ON")
            row = connection.execute(
                "SELECT id,rollout_path,cwd FROM threads WHERE id=?", (native_id,)
            ).fetchone()
        _budget(deadline)
        if row is None:
            return None
        if (
            row[0] != native_id
            or not isinstance(row[1], str)
            or not Path(row[1]).is_absolute()
            or not isinstance(row[2], str)
            or Path(row[2]).resolve() != cwd.resolve()
        ):
            raise HistoryConflict("Codex native index identifies an unsupported history root")
        return Path(row[1])
    except sqlite3.Error as error:
        raise HistoryConflict("Codex native index could not be read") from error


def absent_source(native, timeout):
    """Qualify absence across Native locations; a prospective path alone is not content."""
    deadline = _deadline(timeout)
    home = read_context.home(native)
    if not stat.S_ISDIR(home.stat().st_mode):
        raise HistoryConflict("Codex captured home is not a directory")
    if native.history_path is not None:
        path = _rollout_path(home, native.history_path)
        if not path.name.endswith("-" + session_id(native.session_id) + ".jsonl"):
            raise HistoryConflict("Codex prospective rollout identifies another session")
        try:
            path.lstat()
        except FileNotFoundError:
            pass  # Native can publish its prospective path before creating a transcript.
        else:
            return False
    if (
        _sidecar(home, native.session_id) is not None
        or _index(home, native.session_id, native.launch_directory, deadline) is not None
    ):
        return False

    def walk(directory):
        _budget(deadline)
        try:
            info = directory.lstat()
        except FileNotFoundError:
            return False
        if not stat.S_ISDIR(info.st_mode):
            raise HistoryConflict("Codex history namespace is not a directory")
        with os.scandir(directory) as entries:
            for entry in entries:
                _budget(deadline)
                if native.session_id in entry.name:
                    return True
                if entry.is_symlink():
                    raise HistoryConflict("Codex history absence is ambiguous")
                if entry.is_dir(follow_symlinks=False) and walk(Path(entry.path)):
                    return True
        return False

    if any(walk(home / name) for name in ("sessions", "archived_sessions")):
        return False
    _budget(deadline)
    return True


def _legacy_locator(home, native_id):
    path = _sidecar_path(home, native_id)
    if not path.exists() and not path.is_symlink():
        return None
    if path.is_symlink():
        raise HistoryConflict("legacy Codex source location is an unsafe alias")
    with _regular_file(path) as stream:
        value = _json(stream.read())
    relative = Path(value["relative_path"])
    if (
        value.get("session_id") != native_id
        or relative.is_absolute()
        or ".." in relative.parts
        or relative.parts[:1] != ("sessions",)
        or not relative.name.endswith("-" + native_id + ".jsonl")
    ):
        raise HistoryConflict("legacy Codex source location is invalid")
    return {"relative_path": str(relative)}


def _locate(native, home, evidence, deadline):
    indexed = _index(home, native.session_id, native.launch_directory, deadline)
    supplied = native.history_path
    if supplied is not None:
        if not supplied.is_absolute():
            raise HistoryConflict("Codex rollout path must be absolute")
        if indexed is not None and supplied.resolve() != indexed.resolve():
            raise HistoryConflict("Codex supplied rollout differs from its native index")
        return _rollout_path(home, supplied)
    if indexed is not None:
        return _rollout_path(home, indexed)
    evidence = evidence or _legacy_locator(home, native.session_id)
    if evidence is not None:
        return _rollout_path(home, home / evidence["relative_path"])
    raise HistoryConflict("Codex history has no verified path or exact-session index entry")


def read(request, environment):
    deadline = _deadline(request.timeout)
    _budget(deadline)
    from . import read_context

    native = read_context.resolve(request.session)
    request = replace(request, session=native)
    if native.harness != "codex":
        raise HistoryConflict("Codex history request identifies another harness")
    session_id(native.session_id)
    home = (
        read_context.home(native)
        if native.history_context is not None
        else native_home(environment)
    )
    evidence = None  # Source location may use an old record; progress never does.
    path = _locate(native, home, evidence, deadline)
    if request.cache is not None:
        from ..base import cached_history

        return cached_history(
            request,
            path,
            lambda: read(replace(request, cache=None), environment),
        )
    resolved = replace(
        native,
        history_path=path,
        history_context=native.history_context or read_context.encode(native, home),
    )
    try:
        with _regular_file(path) as stream:
            before = os.fstat(stream.fileno())
            remaining, parts = before.st_size, []
            while remaining:
                _budget(deadline)
                chunk = stream.read(min(1024**2, remaining))
                if not chunk:
                    raise HistoryConflict("Codex rollout was truncated while reading")
                parts.append(chunk)
                remaining -= len(chunk)
            after = os.fstat(stream.fileno())
        current = path.stat()
    except FileNotFoundError:
        # Only a supplied native path, exact index row or validated import record
        # attests absence. An unknown UUID does not invent missing history.
        if _locate(native, home, evidence, deadline).resolve() != path.resolve():
            raise HistoryConflict("Codex native index changed while reading") from None
        return MissingHistory(resolved)
    _budget(deadline)
    if (
        (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino)
        or after.st_size < before.st_size
        or (after.st_size == before.st_size and after.st_mtime_ns != before.st_mtime_ns)
    ):
        raise HistoryConflict("Codex rollout was replaced while reading")
    raw = b"".join(parts)
    snapshot = decode(raw, native.session_id, native.launch_directory, request.cursor)
    observed_version = _json(raw.splitlines()[0])["payload"].get("cli_version")
    resolved = replace(
        native,
        history_path=path,
        # Existing Core receipts bind the opaque origin byte-for-byte. Keep its
        # original observation; capture provenance only when creating context.
        history_context=native.history_context
        or read_context.encode(native, home, observed_version),
    )
    projection = None
    if _locate(native, home, evidence, deadline).resolve() != path.resolve():
        raise HistoryConflict("Codex native index changed while reading")
    _budget(deadline)
    return ReadHistoryResult(
        resolved, snapshot.events, snapshot.cursor, snapshot.losses, projection
    )


def materialize(request):
    if request.dry_run:
        raise HistoryConflict("shared history planning must handle native dry-run")
    deadline = _deadline(request.timeout)
    _budget(deadline)
    projection = request.projection
    if (
        type(projection.canonical_revision) is not int
        or projection.canonical_revision < 0
        or type(projection.event_count) is not int
        or projection.event_count != len(request.events)
        or len({event.event_id for event in request.events}) != len(request.events)
        or projection.last_event_id != (request.events[-1].event_id if request.events else None)
    ):
        raise HistoryConflict("Codex import projection does not match canonical history")
    native_id = str(uuid.uuid4())
    when = datetime.now(UTC)
    home = native_home(request.environment)
    relative = Path(f"sessions/{when.year:04d}/{when.month:02d}/{when.day:02d}") / (
        f"rollout-{when.year:04d}-" + when.strftime("%m-%dT%H-%M-%S") + "-" + native_id + ".jsonl"
    )
    path = home / relative
    _budget(deadline)
    if (
        _sidecar_path(home, native_id).exists()
        or _sidecar_path(home, native_id).is_symlink()
        or path.exists()
        or path.is_symlink()
        or _index(home, native_id, request.launch_directory, deadline) is not None
    ):
        raise HistoryConflict("fresh Codex native identity already exists")
    for folder in (home / "sessions", home / "archived_sessions"):
        for _ in folder.rglob("rollout-*-" + native_id + ".jsonl"):
            raise HistoryConflict("fresh Codex native identity already exists")
        _budget(deadline)
    # Resolve destination settings through Codex itself, including native layer
    # and managed precedence. This actual write may use a temporary scoped
    # backend; preview/read/probe/send never enter this path.
    from .import_config import provider

    selected_provider, observed_version = provider(
        request.launch_directory, request.environment, deadline
    )
    raw, losses = serialize(
        request.events,
        native_id,
        request.launch_directory,
        when.isoformat().replace("+00:00", "Z"),
        model_provider=selected_provider,
        client_version=observed_version,
    )
    _budget(deadline)
    try:
        _create(path, raw)
    except FileExistsError as error:
        raise HistoryConflict("fresh Codex native identity already exists") from error
    _budget(deadline)
    native = NativeSession("codex", native_id, request.launch_directory, history_path=path)
    # Import verification reads the published native bytes and projection, never
    # accepts a write return value or a text-only checksum as native readback.
    from ..base import ReadHistoryRequest

    verified = read(
        ReadHistoryRequest(native, max(0.001, deadline - time.monotonic())), request.environment
    )
    if (
        not isinstance(verified, ReadHistoryResult)
        or verified.cursor.prefix_sha256 != hashlib.sha256(raw).hexdigest()
        or verified.cursor.byte_offset != len(raw)
    ):
        raise HistoryConflict("Codex fresh import could not be verified")
    return WriteHistoryResult(verified.session, projection, True, losses, verified.events)


def legacy_import_evidence(native, timeout):
    """Validate old bytes for one import conversion, never normal read admission."""
    from . import read_context

    native = read_context.resolve(native)
    home = read_context.home(native)
    evidence = _sidecar(home, native.session_id)
    if evidence is None:
        raise HistoryConflict("legacy Codex import has no copied prefix")
    path = _locate(native, home, evidence, _deadline(timeout))
    if evidence is None:
        raise HistoryConflict("legacy Native import has no recorded copied prefix")
    with _regular_file(path) as stream:
        raw = stream.read(evidence["byte_offset"])
    if (
        len(raw) != evidence["byte_offset"]
        or hashlib.sha256(raw).hexdigest() != evidence["prefix_sha256"]
    ):
        raise HistoryConflict("legacy Native import prefix changed")
    copied = decode(raw, native.session_id, native.launch_directory)
    if copied.cursor.record_count != evidence["record_count"]:
        raise HistoryConflict("legacy Native import record count differs")
    return copied.cursor, ProjectionBoundary(**evidence["projection"])
