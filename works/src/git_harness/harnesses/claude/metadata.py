"""Read-only native session metadata and actual executable observations.

This private reader never starts Claude, reads credential keys or contacts its
messaging socket. An observation is not an activation generation, hook cleanup
permission, terminal prompt proof or a guarantee that a missing session is dead.
Executable identity and required native fields are verified; acceptance is separate.
"""

from __future__ import annotations

import datetime
import hashlib
import math
import os
import re
import shutil
import stat
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import psutil

from ...errors import GitHarnessError
from ...processes import ProcessIdentity
from ...session import process_alive
from .history import _json, release, session_id

VERSION = "2.1.295"
_LIMIT = 65536


class MetadataUnknown(Exception):
    """The private native observation cannot establish the requested identity."""


def _unknown():
    return MetadataUnknown("Claude native metadata cannot be verified")


def _budget(deadline):
    if time.monotonic() >= deadline:
        raise _unknown()


def _entry(process, executable, cwd):
    """Bind actual OS executable to that process's entry and PATH, without build pins."""
    arguments = process.cmdline()
    if not arguments or not isinstance(arguments[0], str) or not arguments[0]:
        raise _unknown()
    selected = Path(arguments[0])
    if not selected.is_absolute():
        if "/" in arguments[0]:
            selected = cwd / selected
        else:
            search = process.environ().get("PATH")
            if not isinstance(search, str):
                raise _unknown()
            search = os.pathsep.join(
                str((cwd / part).resolve()) for part in search.split(os.pathsep)
            )
            found = shutil.which(arguments[0], path=search)
            if found is None:
                raise _unknown()
            selected = Path(found)
    if process.uids().real != os.geteuid() or not executable.samefile(selected):
        raise _unknown()


def pid_domain():
    return "darwin" if sys.platform == "darwin" else "linux::" + os.readlink("/proc/self/ns/pid")


def valid_proc_start(value):
    if not isinstance(value, str) or not value.isascii():
        return False
    if sys.platform != "darwin":
        return value.isdecimal()
    # Pinned Darwin ps lstart, C locale/UTC; preserve the native string token.
    return (
        re.fullmatch(
            r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
            r" (?: [1-9]|[12][0-9]|3[01]) [0-2][0-9]:[0-5][0-9]:[0-6][0-9] [0-9]{4}",
            value,
        )
        is not None
    )


@dataclass(frozen=True)
class Observation:
    pid: int
    proc_start: str
    pid_domain: str
    executable_sha256: str
    cwd: Path
    session_id: str
    status: str
    client_version: str | None = None


def _process(pid, deadline):
    if sys.platform == "darwin":
        return _darwin_process(pid, deadline)
    path = Path("/proc") / str(pid)
    fields = (path / "stat").read_text().rsplit(")", 1)[1].split()
    if fields[0] in {"Z", "X", "x"} or not re.fullmatch(r"[0-9]+", fields[19]):
        raise _unknown()
    namespace = os.readlink(path / "ns/pid")
    if namespace != os.readlink("/proc/self/ns/pid"):
        raise _unknown()
    digest = hashlib.sha256()
    with (path / "exe").open("rb") as stream:
        while chunk := stream.read(1024**2):
            _budget(deadline)
            digest.update(chunk)
    checksum = digest.hexdigest()
    cwd = Path(os.readlink(path / "cwd"))
    if not cwd.is_absolute() or not cwd.is_dir():
        raise _unknown()
    try:
        _entry(psutil.Process(pid), path / "exe", cwd)
    except psutil.Error as error:
        raise _unknown() from error
    return fields[19], "linux::" + namespace, checksum, cwd


def _darwin_process(pid, deadline):
    """One known PID; pinned native lstart token, not activation authority."""
    _budget(deadline)
    try:
        process = psutil.Process(pid)
        identity = ProcessIdentity(pid, process.create_time())
        if process_alive(identity) is not True:
            raise _unknown()
        executable = Path(process.exe())
        cwd = Path(process.cwd())
        digest = hashlib.sha256()
        with executable.open("rb") as stream:
            while chunk := stream.read(1024**2):
                _budget(deadline)
                digest.update(chunk)
        checksum = digest.hexdigest()
        if not cwd.is_absolute() or not cwd.is_dir():
            raise _unknown()
        _budget(deadline)
        _entry(process, executable, cwd)
        # Native ps lstart is C/UTC strftime %c of kernel birth tv_sec.
        # Keep the already captured full-precision identity for both live checks.
        value = datetime.datetime.fromtimestamp(int(identity.created_at), datetime.UTC)
        weekday = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[value.weekday()]
        months = (
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        )
        start = (
            f"{weekday} {months[value.month - 1]} {value.day:2d} "
            f"{value.hour:02d}:{value.minute:02d}:{value.second:02d} {value.year:04d}"
        )
        if not valid_proc_start(start) or process_alive(identity) is not True:
            raise _unknown()
        _budget(deadline)
        return start, "darwin", checksum, cwd, identity.created_at
    except (OSError, ValueError, OverflowError, psutil.Error) as error:
        raise _unknown() from error


def _directory(path, *, parent=None):
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    info = os.fstat(descriptor)
    if info.st_uid != os.geteuid() or info.st_mode & 0o022:
        os.close(descriptor)
        raise _unknown()
    return descriptor


def _read(directory, name):
    return _read_snapshot(directory, name)[0]


def _read_snapshot(directory, name):
    descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    try:
        before = os.fstat(descriptor)
        if (
            not stat.S_ISREG(before.st_mode)
            or before.st_uid != os.geteuid()
            or before.st_size <= 0
            or before.st_size > _LIMIT
        ):
            raise _unknown()
        raw = os.read(descriptor, _LIMIT + 1)
        after = os.fstat(descriptor)
        current = os.stat(name, dir_fd=directory, follow_symlinks=False)

        def identity(value):
            return (
                value.st_dev,
                value.st_ino,
                value.st_size,
                value.st_mtime_ns,
                value.st_ctime_ns,
            )

        if (
            len(raw) != before.st_size
            or identity(before) != identity(after)
            or identity(after) != identity(current)
        ):
            raise _unknown()
        return raw, identity(after)
    finally:
        os.close(descriptor)


def _matches_start(record, process, stamp=None):
    """Owner-approved Darwin missing-token generation check; not exact birth binding.

    Clock rollback plus PID reuse may make a stale record satisfy this ordering.
    Present tokens never fall back, and Linux keeps its published-token equality.
    """
    if sys.platform != "darwin" or "procStart" in record:
        return record.get("procStart") == process[0]
    generation = record.get("startedAt")
    if (
        type(generation) is not int
        or generation <= 0
        or len(process) != 5
        or stamp is None
        or type(process[4]) not in {int, float}
        or not math.isfinite(process[4])
        or process[4] <= 0
    ):
        return False
    numerator, denominator = process[4].as_integer_ratio()
    generated_ns = generation * 1_000_000
    # Preserve every bit of OS birth; equal floating millisecond boundaries
    # are ambiguous, not positive generation-after-birth evidence.
    return (
        numerator * 1_000_000_000 < generated_ns * denominator
        and generated_ns <= min(stamp[-2:])
        and process[4] != generation / 1000
    )


def observe(home: Path, pid: int, native_id: str, cwd: Path, timeout: float = 5) -> Observation:
    """Read one native-published PID file; absent/stale/foreign means unknown.

    Native procStart binds OS process birth only. Native clear/resume can retain
    that process and return to the same UUID. Never use this as old-hook authority
    or infer safe terminal delivery from status=idle.
    """
    if (
        not (sys.platform.startswith("linux") or sys.platform == "darwin")
        or type(pid) is not int
        or pid <= 0
        or type(timeout) not in {int, float}
        or not math.isfinite(timeout)
        or timeout <= 0
        or not home.is_absolute()
        or not cwd.is_absolute()
        or home.resolve() != home
    ):
        raise _unknown()
    deadline = time.monotonic() + timeout
    try:
        session_id(native_id)
        home_fd = _directory(home)
        try:
            sessions_fd = _directory("sessions", parent=home_fd)
            try:
                name = f"{pid}.json"
                if sys.platform == "darwin":
                    raw, stamp = _read_snapshot(sessions_fd, name)
                else:
                    raw, stamp = _read(sessions_fd, name), None
                record = _json(raw)
                process = _process(pid, deadline)
                if (
                    not isinstance(record, dict)
                    or type(record.get("pid")) is not int
                    or record["pid"] != pid
                    or record.get("kind") != "interactive"
                    or record.get("entrypoint") != "cli"
                    or record.get("sessionId") != native_id
                    or not _matches_start(record, process, stamp)
                    or record.get("pidDomain") != process[1]
                    or not isinstance(record.get("cwd"), str)
                    or record["cwd"] != str(process[3])
                    or process[3].resolve() != cwd.resolve()
                    or record.get("status") not in {"idle", "busy"}
                ):
                    raise _unknown()
                if sys.platform == "darwin":
                    current_raw, current_stamp = _read_snapshot(sessions_fd, name)
                    if current_raw != raw or current_stamp != stamp:
                        raise _unknown()
                elif _read(sessions_fd, name) != raw:
                    raise _unknown()
                if _process(pid, deadline) != process:
                    raise _unknown()
                current_home = home.lstat()
                current_sessions = os.stat("sessions", dir_fd=home_fd, follow_symlinks=False)
                opened_home, opened_sessions = os.fstat(home_fd), os.fstat(sessions_fd)
                if (
                    home.resolve() != home
                    or (current_home.st_dev, current_home.st_ino)
                    != (opened_home.st_dev, opened_home.st_ino)
                    or (current_sessions.st_dev, current_sessions.st_ino)
                    != (opened_sessions.st_dev, opened_sessions.st_ino)
                    or current_home.st_mode & 0o022
                    or current_sessions.st_mode & 0o022
                ):
                    raise _unknown()
                _budget(deadline)
                return Observation(
                    pid,
                    *process[:3],
                    process[3],
                    native_id,
                    record["status"],
                    release(record.get("version")),
                )
            finally:
                os.close(sessions_fd)
        finally:
            os.close(home_fd)
    except (OSError, ValueError, IndexError, TypeError, RecursionError) as error:
        raise _unknown() from error
    except GitHarnessError as error:
        raise _unknown() from error
