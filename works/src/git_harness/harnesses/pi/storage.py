"""Fresh file-only Pi projections; immutable receipt uses existing Core context.

No new sidecar, native backend, writer store or inactivity attestation. Common
import activity admission remains separate from publication/readback validity.
"""

import hashlib
import os
import re
import uuid
from dataclasses import asdict, replace
from datetime import UTC, datetime

from ...history import HistoryConflict, _boundary
from ...runtime import Budget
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


def _continued_leaf(raw, cursor):
    """Qualify a linear cold continuation; never guess a changed native branch."""
    try:
        leaf = cursor.branch_head
        if (
            cursor.record_count > 1
            and leaf != cursor.last_record_id
            and len(raw) != cursor.byte_offset
        ):
            raise ValueError  # An unchanged historical branch can only no-op.
        records = raw.splitlines()
        for line in records[cursor.record_count :]:
            record = history._load(line)
            if not isinstance(record, dict) or record["parentId"] != leaf:
                raise ValueError
            leaf = record["id"]
        return leaf
    except (KeyError, TypeError, ValueError) as error:
        raise HistoryConflict(
            "Pi cold continuation has an unverified or divergent branch"
        ) from error


def read_import(request):
    """Read the sealed file projection, never infer a live SDK branch or activity."""
    budget = Budget(request.timeout)
    session = request.session
    origin = read_context.decode(session)
    receipt = origin.get("import")
    if (session.owner is not None and not ended(session)) or receipt is None:
        raise HistoryConflict("Pi sealed projection needs an ownerless import receipt")
    path = origin["session_file"]
    raw = native.raw_file(path, 256 * 1024**2)
    prefix(session, raw)
    leaf = receipt["leaf_id"]
    if len(raw) != receipt["byte_offset"]:
        return read_checkpoint(request)
    value = history.decode(
        raw,
        session.session_id,
        session.launch_directory,
        native_version=origin["client_version"],
        leaf_id=leaf,
        cursor=request.cursor,
    )
    budget.remaining()
    return ReadHistoryResult(
        replace(session, history_path=path),
        value.events,
        value.cursor,
        value.losses,
        _boundary(receipt["projection"]) if len(raw) == receipt["byte_offset"] else None,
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
    """Stable linear cold-load prefix; never a writer-inactivity or SEND claim.

    Pinned Pi1.11 SessionManager._buildIndex loads the persisted entries, while
    _appendEntry links each new entry to its leaf. Require that single chain;
    unlike Native cold loading, never resolve competing branches by file order.
    """
    budget = Budget(request.timeout)
    session, cursor = request.session, request.cursor
    origin = read_context.decode(session)
    path = origin["session_file"]
    raw = native.raw_file(path, 256 * 1024**2)
    # A writer may be midway through one JSONL append. Decode only LF-complete
    # records; their physical hash/cursor remains the next read's exact basis.
    raw = raw[: raw.rfind(b"\n") + 1]
    imported = prefix(session, raw)
    anchor = cursor or (imported.cursor if imported is not None else None)
    if anchor is None:
        anchor = history.decode(
            raw.split(b"\n", 1)[0] + b"\n",
            session.session_id,
            session.launch_directory,
            native_version=origin["client_version"],
            leaf_id=None,
        ).cursor
    leaf = _continued_leaf(raw, anchor)
    value = history.decode(
        raw,
        session.session_id,
        session.launch_directory,
        native_version=origin["client_version"],
        leaf_id=leaf,
        cursor=cursor,
    )
    if imported is not None:
        history.decode(
            raw,
            session.session_id,
            session.launch_directory,
            native_version=origin["client_version"],
            leaf_id=leaf,
            cursor=imported.cursor,
        )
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
    projection = _boundary(asdict(request.projection))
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
    observed = native.raw_file(path, 256 * 1024**2)
    if observed != projected.data:
        raise HistoryConflict("Pi Native import changed before actual readback")
    verified = history.decode(observed, sid, cwd, native_version=None, leaf_id=projected.leaf_id)
    budget.remaining()
    return WriteHistoryResult(session, projection, True, projected.losses, verified.events)


def legacy_import_evidence(session, timeout):
    """Validate an old copied prefix only while recovering its import identity."""
    origin = read_context.decode(session)
    imported = origin.get("import")
    if imported is None:
        raise HistoryConflict("legacy Pi import has no recorded copied prefix")
    value = prefix(session, native.raw_file(origin["session_file"], 256 * 1024**2))
    return value.cursor, _boundary(imported["projection"])
