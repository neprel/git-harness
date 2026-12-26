"""Fresh native transcript publication and exact-prefix readback.

Durable exclusive-publication patterns adapt session-migrate jsonl.py at
fefb719088dc0157b16f071065daa30434a0b980, copyright (c) 2026 xhluca, MIT;
see THIRD_PARTY_NOTICES.md. No native process/configuration writes or existing-file replacement.
"""

from __future__ import annotations

import errno
import hashlib
import math
import os
import stat
import time
import uuid
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from ...history import HistoryConflict, NativeCursor, ProjectionBoundary, _cursor_record
from ...session import NativeSession
from ..base import MissingHistory, ReadHistoryResult, WriteHistoryResult
from .history import _json, decode, project_directory_name, serialize, session_id


def native_home(environment) -> Path:
    value = environment.get("CLAUDE_CONFIG_DIR")
    if "CLAUDE_CONFIG_DIR" in environment and (not isinstance(value, str) or not value.strip()):
        raise HistoryConflict("Claude home must contain an absolute path")
    if value is None:
        parent = environment.get("HOME")
        if not isinstance(parent, str) or not parent.strip():
            raise HistoryConflict("Claude home cannot be identified")
        value = str(Path(parent) / ".claude")
    path = Path(value)
    if not path.is_absolute():
        raise HistoryConflict("relative Claude home is not supported")
    return path.resolve()


def _relative(environment, cwd, native_id):
    if "CLAUDE_CODE_PROJECT_DIR_NAME" in environment:
        raise HistoryConflict("custom Claude project directory names are not verified")
    name = project_directory_name(cwd)
    if len(name) > 200:
        raise HistoryConflict("long Claude project directory hashing is not verified")
    return Path("projects") / name / (session_id(native_id) + ".jsonl")


def _deadline(timeout):
    if type(timeout) not in {int, float} or not math.isfinite(timeout) or timeout <= 0:
        raise HistoryConflict("Claude history time budget must be positive and finite")
    return time.monotonic() + timeout


def _budget(deadline):
    if time.monotonic() >= deadline:
        raise HistoryConflict("Claude history operation exceeded its time budget")


def _directory_sync(path):
    if os.name == "nt":
        return
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _ensure_directory(path):
    if path.is_symlink() or path.resolve() != path:
        raise HistoryConflict("Claude history directory cannot contain symlinks")
    if path.exists():
        if not path.is_dir():
            raise HistoryConflict("Claude history parent must be a directory")
        return
    _ensure_directory(path.parent)
    try:
        path.mkdir(mode=0o700)
    except FileExistsError:
        if not path.is_dir():
            raise
    _directory_sync(path.parent)


def _create(path: Path, raw: bytes):
    """Publish complete bytes exclusively through one opened directory."""
    _ensure_directory(path.parent)
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    temporary = ".git-harness-import-" + str(uuid.uuid4())
    created = False
    try:
        descriptor = os.open(
            temporary,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=directory,
        )
        created = True
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(
            temporary, path.name, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False
        )
        os.fsync(directory)
    finally:
        try:
            if created:
                os.unlink(temporary, dir_fd=directory)
                os.fsync(directory)
        finally:
            os.close(directory)


@contextmanager
def _regular_file(path):
    try:
        descriptor = os.open(
            path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
        )
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise HistoryConflict("Claude history must be a regular file") from error
        raise
    with os.fdopen(descriptor, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise HistoryConflict("Claude history must be a regular file")
        yield stream


def _sidecar_path(home, native_id):
    return home / ".git-harness-imports" / (session_id(native_id) + ".json")


def _sidecar(home, native_id, relative_path):
    path = _sidecar_path(home, native_id)
    if not path.exists() and not path.is_symlink():
        return None
    if path.is_symlink() or path.resolve() != path:
        raise HistoryConflict("Claude import evidence cannot contain symlinks")
    try:
        with _regular_file(path) as stream:
            value = _json(stream.read(65537))
            if stream.read(1) or path.stat().st_size > 65536:
                raise ValueError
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
            or relative != relative_path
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
        raise HistoryConflict("Claude import evidence is malformed") from error
    return value


def _locate(native, home, relative):
    expected = home / relative
    if native.history_path is not None and (
        not native.history_path.is_absolute() or native.history_path != expected
    ):
        raise HistoryConflict("Claude supplied history differs from its verified native layout")
    if expected.is_symlink() or expected.resolve() != expected:
        raise HistoryConflict("Claude history path cannot contain symlinks")
    return expected


def read(request, environment):
    deadline = _deadline(request.timeout)
    _budget(deadline)
    from . import read_context

    native = read_context.resolve(request.session)
    request = replace(request, session=native)
    if native.harness != "claude":
        raise HistoryConflict("Claude history request identifies another harness")
    session_id(native.session_id)
    home = native_home(environment)
    relative = _relative(environment, native.launch_directory, native.session_id)
    evidence = _sidecar(home, native.session_id, relative)
    path = _locate(native, home, relative)
    resolved = replace(native, history_path=path)
    try:
        with _regular_file(path) as stream:
            before = os.fstat(stream.fileno())
            remaining, parts = before.st_size, []
            while remaining:
                _budget(deadline)
                chunk = stream.read(min(1024**2, remaining))
                if not chunk:
                    raise HistoryConflict("Claude transcript was truncated while reading")
                parts.append(chunk)
                remaining -= len(chunk)
            after = os.fstat(stream.fileno())
        current = path.stat()
    except FileNotFoundError:
        from ...session import process_alive

        if request.allow_empty and request.cursor is None and native.owner is not None:
            alive = process_alive(native.owner.process)
            if alive is False:
                return MissingHistory(resolved, "empty")
            if alive is True and evidence is None:
                from . import metadata

                try:
                    observed = metadata.observe(
                        home,
                        native.owner.process.pid,
                        native.session_id,
                        native.launch_directory,
                        deadline - time.monotonic(),
                    )
                except metadata.MetadataUnknown as error:
                    raise HistoryConflict("Claude fresh history absence is unverified") from error
                if (
                    observed.pid == native.owner.process.pid
                    and observed.created_at == native.owner.process.created_at
                    and observed.cwd == native.launch_directory
                    and observed.session_id == native.session_id
                    and observed.status in {"idle", "busy"}
                    and not path.exists()
                ):
                    return MissingHistory(resolved, "empty")
        cursor = request.cursor
        if cursor is not None:
            from . import history, read_context

            if not isinstance(cursor, NativeCursor):
                raise HistoryConflict("Claude missing source has an invalid cursor") from None
            _cursor_record(cursor)
            if (
                (cursor.harness, cursor.session_id) != ("claude", native.session_id)
                or cursor.format_version
                not in {history.FORMAT, history._CHANNEL_FORMAT, history._PREVIOUS_FORMAT}
                or type(cursor.byte_offset) is not int
            ):
                raise HistoryConflict("Claude missing source has a foreign cursor") from None
            if native.history_context is not None and read_context.home(native) == home:
                if _locate(native, home, relative) != path:
                    raise HistoryConflict("Claude history path changed while reading") from None
                return MissingHistory(resolved)
        # An arbitrary UUID or supplied path does not attest native absence.
        # A recorded import or exact saved context/cursor does; neither is
        # writer inactivity or permission for another Native publication.
        if evidence is None:
            raise HistoryConflict("Claude history absence cannot be verified") from None
        if _locate(native, home, relative) != path:
            raise HistoryConflict("Claude history path changed while reading") from None
        return MissingHistory(resolved)
    _budget(deadline)
    if (
        (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino)
        or after.st_size < before.st_size
        or (after.st_size == before.st_size and after.st_mtime_ns != before.st_mtime_ns)
    ):
        raise HistoryConflict("Claude transcript was replaced while reading")
    raw = b"".join(parts)
    snapshot = decode(raw, native.session_id, native.launch_directory, request.cursor)
    projection = None
    if evidence is not None and path.resolve() == (home / evidence["relative_path"]).resolve():
        prefix = raw[: evidence["byte_offset"]]
        if (
            len(prefix) != evidence["byte_offset"]
            or hashlib.sha256(prefix).hexdigest() != evidence["prefix_sha256"]
        ):
            raise HistoryConflict("Claude imported native prefix changed")
        if len(raw) == evidence["byte_offset"]:
            if snapshot.cursor.record_count != evidence["record_count"]:
                raise HistoryConflict("Claude import cursor is inconsistent")
            projection = ProjectionBoundary(**evidence["projection"])
    if _locate(native, home, relative).resolve() != path.resolve():
        raise HistoryConflict("Claude history path changed while reading")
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
        raise HistoryConflict("Claude import projection does not match canonical history")
    native_id = str(uuid.uuid4())
    when = datetime.now(UTC)
    raw, losses = serialize(
        request.events,
        native_id,
        request.launch_directory,
        timestamp=when.isoformat().replace("+00:00", "Z"),
    )
    home = native_home(request.environment)
    relative = _relative(request.environment, request.launch_directory, native_id)
    path = home / relative
    _budget(deadline)
    for parent in (path.parent,):
        if (
            parent.is_symlink()
            or parent.resolve() != parent
            or (parent.exists() and not parent.is_dir())
        ):
            raise HistoryConflict("Claude import parent must be a directory without symlinks")
    if (
        _sidecar_path(home, native_id).exists()
        or _sidecar_path(home, native_id).is_symlink()
        or path.exists()
        or path.is_symlink()
    ):
        raise HistoryConflict("fresh Claude native identity already exists")
    # Check other project roots too: native --resume can locate another project.
    for _ in (home / "projects").glob("*/" + native_id + ".jsonl"):
        raise HistoryConflict("fresh Claude native identity already exists")
    registry = home / "sessions"
    if registry.is_symlink() or registry.resolve() != registry:
        raise HistoryConflict("Claude published session directory cannot contain symlinks")
    for published in registry.glob("*.json"):
        _budget(deadline)
        if not published.stem.isdigit() or published.is_symlink():
            raise HistoryConflict("Claude published session identity cannot be checked")
        try:
            with _regular_file(published) as stream:
                record = _json(stream.read(65537))
            if published.stat().st_size > 65536 or not isinstance(record, dict):
                raise ValueError
            existing_id = session_id(record.get("sessionId"))
        except (OSError, ValueError, TypeError) as error:
            raise HistoryConflict("Claude published session identity cannot be checked") from error
        if existing_id == native_id:
            raise HistoryConflict("fresh Claude native identity already exists")
    _budget(deadline)
    try:
        _create(path, raw)
    except FileExistsError as error:
        raise HistoryConflict("fresh Claude native identity already exists") from error
    _budget(deadline)
    native = NativeSession("claude", native_id, request.launch_directory, history_path=path)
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
        raise HistoryConflict("Claude fresh import could not be verified")
    return WriteHistoryResult(verified.session, projection, True, losses, verified.events)


def legacy_import_evidence(native, timeout):
    """Validate old bytes for one import conversion, never normal read admission."""
    from . import read_context

    native = read_context.resolve(native)
    home = read_context.home(native)
    relative = _relative(
        {"CLAUDE_CONFIG_DIR": str(home)}, native.launch_directory, native.session_id
    )
    evidence = _sidecar(home, native.session_id, relative)
    path = _locate(native, home, relative)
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
