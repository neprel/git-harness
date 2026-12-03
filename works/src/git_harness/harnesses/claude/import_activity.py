"""Read-only activity of a sealed fresh projection and its known native references."""

import os
import re
import stat
import sys

import psutil

from ...activation import Budget
from ...history import HistoryConflict
from ..base import MissingHistory, ReadHistoryRequest
from . import metadata, read_context, storage
from .history import _json, session_id


def _stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _file(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o022:
        raise metadata.MetadataUnknown("Claude fresh projection file is unverified")
    return _stamp(info)


def _published(home, budget):
    budget.remaining()
    directory = metadata._directory(home)
    try:
        parent = os.fstat(directory)
        try:
            sessions = metadata._directory("sessions", parent=directory)
        except FileNotFoundError:
            result = None
        else:
            try:
                names = sorted(os.listdir(sessions))
                if len(names) > 4096:
                    raise metadata.MetadataUnknown("Claude published snapshot exceeds budget")
                records = []
                for name in names:
                    budget.remaining()
                    if not name.endswith(".json"):
                        continue
                    if not re.fullmatch(r"[1-9][0-9]*\.json", name):
                        raise metadata.MetadataUnknown("Claude published PID name is unverified")
                    if sys.platform == "darwin":
                        raw, stamp = metadata._read_snapshot(sessions, name)
                        records.append((name, raw, stamp))
                    else:
                        records.append((name, metadata._read(sessions, name)))
                opened = os.fstat(sessions)
                current = os.stat("sessions", dir_fd=directory, follow_symlinks=False)
                if _stamp(opened) != _stamp(current) or names != sorted(os.listdir(sessions)):
                    raise metadata.MetadataUnknown("Claude published directory changed")
                result = _stamp(current), tuple(names), tuple(records)
            finally:
                os.close(sessions)
        if home.resolve() != home or _stamp(home.lstat()) != _stamp(parent):
            raise metadata.MetadataUnknown("Claude captured home changed")
        return _stamp(parent), result
    finally:
        os.close(directory)


def _writers(snapshot, native, budget):
    registry = snapshot[1]
    if registry is None:
        return ()
    states = []
    for reference in registry[2]:
        name, raw = reference[:2]
        stamp = reference[2] if sys.platform == "darwin" and len(reference) == 3 else None
        budget.remaining()
        record = _json(raw)
        if (
            not isinstance(record, dict)
            or type(record.get("pid")) is not int
            or record["pid"] != int(name[:-5])
        ):
            raise metadata.MetadataUnknown("Claude published record is unverified")
        existing = session_id(record.get("sessionId"))
        if existing != native.session_id:
            continue
        missing_start = sys.platform == "darwin" and "procStart" not in record
        if (
            record.get("version") != metadata.VERSION
            or record.get("cwd") != str(native.launch_directory)
            or record.get("pidDomain") != metadata.pid_domain()
            or (not missing_start and not metadata.valid_proc_start(record.get("procStart")))
        ):
            raise metadata.MetadataUnknown("Claude matching writer identity is unverified")
        pid = record["pid"]
        if not psutil.pid_exists(pid):
            if missing_start:
                raise metadata.MetadataUnknown("Claude missing-token writer birth is unverified")
            states.append((pid, record["procStart"], False))
            continue
        process = metadata._process(pid, budget.deadline)
        if (
            not metadata._matches_start(record, process, stamp)
            or process[3] != native.launch_directory
        ):
            raise metadata.MetadataUnknown("Claude matching writer changed")
        # Preserve full Darwin birth in the existing before/after writer witness.
        states.append((pid, process if sys.platform == "darwin" else record["procStart"], True))
    return tuple(states)


def active(request):
    """Return activity at this observation only; uncertainty raises, never caches."""
    native = request.session
    if native.owner is not None or native.enrollment is not None:
        raise HistoryConflict("Claude fresh import has runtime ownership")
    budget = Budget(request.timeout)
    home = read_context.home(native)
    relative = storage._relative({}, native.launch_directory, native.session_id)
    path = storage._locate(native, home, relative)
    sidecar = storage._sidecar_path(home, native.session_id)
    stamps = _file(path), _file(sidecar)
    evidence = storage._sidecar(home, native.session_id, relative)
    if evidence is None:
        raise HistoryConflict("Claude fresh projection evidence is missing")

    def sealed():
        result = storage.read(
            ReadHistoryRequest(native, budget.remaining()), {"CLAUDE_CONFIG_DIR": str(home)}
        )
        if (
            isinstance(result, MissingHistory)
            or result.projection is None
            or result.cursor.byte_offset != evidence["byte_offset"]
            or result.cursor.prefix_sha256 != evidence["prefix_sha256"]
            or path.stat().st_size != evidence["byte_offset"]
            or (_file(path), _file(sidecar)) != stamps
        ):
            raise HistoryConflict("Claude fresh projection is extended or changed")
        return result

    before = sealed()
    first = _published(home, budget)
    writers = _writers(first, native, budget)
    after = sealed()
    second = _published(home, budget)
    if (
        first != second
        or writers != _writers(second, native, budget)
        or before != after
        or storage._sidecar(home, native.session_id, relative) != evidence
        or (_file(path), _file(sidecar)) != stamps
    ):
        raise HistoryConflict("Claude fresh import activity changed")
    budget.remaining()
    return any(alive for _, _, alive in writers)
