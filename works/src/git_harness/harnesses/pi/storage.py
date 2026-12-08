"""Fresh file-only Pi projections; immutable receipt uses existing Core context.

No new sidecar, native backend, writer store or inactivity attestation. Common
import activity admission remains separate from publication/readback validity.
"""

import hashlib
import os
import re
import uuid
from dataclasses import replace
from datetime import UTC, datetime

from ...activation import Budget
from ...history import HistoryConflict, _boundary
from ...session import NativeSession, local_boot, process_alive
from ..base import ReadHistoryResult, WriteHistoryResult
from . import history, native, read_context


def session_directory(agent_dir, cwd):
    # Pinned SDK getDefaultSessionDirPath: remove one leading slash/backslash,
    # replace slash/backslash/colon, wrap with --. No ancestor discovery lookup.
    encoded = re.sub(r"[/\\:]", "-", re.sub(r"^[/\\]", "", str(cwd)))
    return agent_dir / "sessions" / ("--" + encoded + "--")


def _directory(path):
    if path.exists():
        if not path.is_dir() or path.resolve() != path or path.is_symlink():
            raise HistoryConflict("Pi native publication directory is unverified")
        return
    _directory(path.parent)
    try:
        path.mkdir(mode=0o700)
    except FileExistsError:
        if not path.is_dir() or path.is_symlink():
            raise HistoryConflict("Pi native publication parent changed") from None


def prefix(session, raw):
    origin = read_context.decode(session)
    receipt = origin.get("import")
    if receipt is None:
        return None
    count = receipt["byte_offset"]
    data = raw[:count]
    if len(data) != count or hashlib.sha256(data).hexdigest() != receipt["prefix_sha256"]:
        raise HistoryConflict("Pi imported native prefix changed")
    return history.decode(
        data,
        session.session_id,
        session.launch_directory,
        native_version=origin["client_version"],
        leaf_id=receipt["leaf_id"],
    )


def read_import(request):
    """Read the sealed file projection, never infer a live SDK branch or activity."""
    budget = Budget(request.timeout)
    session = request.session
    origin = read_context.decode(session)
    receipt = origin.get("import")
    if session.owner is not None or receipt is None:
        raise HistoryConflict("Pi sealed projection needs an ownerless import receipt")
    path = origin["session_file"]
    raw = native.raw_file(path, 256 * 1024**2)
    prefix(session, raw)
    if len(raw) != receipt["byte_offset"]:
        raise HistoryConflict("Pi extended native file needs a verified SDK branch")
    value = history.decode(
        raw,
        session.session_id,
        session.launch_directory,
        native_version=origin["client_version"],
        leaf_id=receipt["leaf_id"],
        cursor=request.cursor,
    )
    budget.remaining()
    return ReadHistoryResult(
        replace(session, history_path=path),
        value.events,
        value.cursor,
        value.losses,
        _boundary(receipt["projection"]),
    )


def ended(session):
    origin = read_context.decode(session)
    if session.owner is not None:
        return process_alive(session.owner.process) is False
    backend = origin.get("backend")
    return backend is not None and (
        backend["boot"] != local_boot() or process_alive(backend["process"]) is False
    )


def read_checkpoint(request):
    """Ended view's exact known checkpoint; no replacement-inactivity claim."""
    budget = Budget(request.timeout)
    session, cursor = request.session, request.cursor
    if not ended(session) or cursor is None:
        raise HistoryConflict("Pi cold read needs an ended owner and explicit checkpoint")
    origin = read_context.decode(session)
    path = origin["session_file"]
    raw = native.raw_file(path, 256 * 1024**2)
    if cursor.byte_offset != len(raw) or cursor.prefix_sha256 != hashlib.sha256(raw).hexdigest():
        raise HistoryConflict("Pi cold native file differs from the known checkpoint")
    imported = prefix(session, raw)
    value = history.decode(
        raw,
        session.session_id,
        session.launch_directory,
        native_version=origin["client_version"],
        leaf_id=cursor.branch_head,
        cursor=cursor,
    )
    if imported is not None:
        history.decode(
            raw,
            session.session_id,
            session.launch_directory,
            native_version=origin["client_version"],
            leaf_id=cursor.branch_head,
            cursor=imported.cursor,
        )
    if not ended(session):
        raise HistoryConflict("Pi ended native view lifetime became unverified")
    budget.remaining()
    return ReadHistoryResult(
        replace(session, history_path=path),
        value.events,
        value.cursor,
        value.losses,
        _boundary(origin["import"]["projection"]) if imported else None,
    )


def materialize(request):
    if request.dry_run:
        raise HistoryConflict("shared planning must handle Pi native dry-run")
    budget = Budget(request.timeout)
    projection = request.projection
    if projection.event_count != len(request.events) or projection.last_event_id != (
        request.events[-1].event_id if request.events else None
    ):
        raise HistoryConflict("Pi projection differs from the canonical boundary")
    cwd = read_context.path(str(request.launch_directory))
    agent = read_context.agent_directory(request.environment, cwd)
    folder = session_directory(agent, cwd)
    sid = str(uuid.uuid4())
    stamp = datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    projected = history.serialize(request.events, sid, cwd, timestamp=stamp)
    filename = stamp.replace(":", "-").replace(".", "-") + "_" + sid + ".jsonl"
    path = folder / filename
    session = NativeSession("pi", sid, cwd, history_path=path)
    session = replace(
        session,
        history_context=read_context.encode(
            session,
            agent_dir=agent,
            session_file=path,
            session_dir=folder,
        ),
    )
    session = replace(
        session, history_context=read_context.with_import(session, projected, projection)
    )
    read_context.decode(session)  # Validate all metadata before any native write.
    budget.remaining()
    _directory(folder)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(projected.data)
        stream.flush()
        os.fsync(stream.fileno())
    parent = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(parent)
    finally:
        os.close(parent)
    budget.remaining()
    if native.raw_file(path, 256 * 1024**2) != projected.data:
        raise HistoryConflict("Pi fresh native publication changed during readback")
    prefix(session, projected.data)
    budget.remaining()
    return WriteHistoryResult(session, projection, True, projected.losses)
