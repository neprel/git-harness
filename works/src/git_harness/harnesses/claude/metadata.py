"""Read-only native session metadata and actual executable observations.

This private reader never starts Claude, reads credential keys or contacts its
messaging socket. An observation is not an activation generation, hook cleanup
permission, terminal prompt proof or a guarantee that a missing session is dead.
Executable identity and required native fields are verified; acceptance is separate.
"""

from __future__ import annotations

import math
import os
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


def failure_details(error):
    """Closed facts from this actual failed observation, never a later reread."""
    site = None
    cause = error.__cause__
    for exception in (error, cause):
        trace = exception.__traceback__ if exception is not None else None
        while trace is not None:
            if trace.tb_frame.f_globals.get("__name__") == __name__:
                function = trace.tb_frame.f_code.co_name
                if function in {
                    "observe",
                    "_budget",
                    "_process",
                    "_entry",
                    "_directory",
                    "_read_snapshot",
                }:
                    site = function, min(trace.tb_lineno, 1_000_000)
            trace = trace.tb_next
    if site is None:
        return ""
    fields = []
    allowed = {
        "pid",
        "kind",
        "entrypoint",
        "session_id",
        "start",
        "pid_domain",
        "cwd_native",
        "cwd_target",
        "status",
    }
    for note in getattr(error, "__notes__", ()):
        if type(note) is str and note.startswith("metadata_fields="):
            values = note.removeprefix("metadata_fields=").split(",")
            if values and all(value in allowed for value in values):
                fields = sorted(set(values))
    name = type(cause).__name__ if cause is not None else "none"
    if name not in {
        "none",
        "OSError",
        "FileNotFoundError",
        "PermissionError",
        "NotADirectoryError",
        "ValueError",
        "JSONDecodeError",
        "TypeError",
        "IndexError",
        "RecursionError",
        "OverflowError",
        "GitHarnessError",
        "AccessDenied",
        "NoSuchProcess",
        "ZombieProcess",
    }:
        name = "unknown"
    number = getattr(cause, "errno", None)
    number = number if type(number) is int and -4096 <= number <= 4096 else "unknown"
    entry = "unknown"
    for exception in (error, cause):
        for note in getattr(exception, "__notes__", ()):
            if type(note) is str and note in {
                "metadata_entry=owner-publication",
                "metadata_entry=owner-recheck",
            }:
                entry = note.removeprefix("metadata_entry=")
    return (
        f" (metadata_site={site[0]}:{site[1]}, metadata_fields={','.join(fields) or 'unknown'}, "
        f"metadata_cause={name}, metadata_errno={number}, metadata_entry={entry})"
    )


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


@dataclass(frozen=True)
class Observation:
    pid: int
    created_at: float
    pid_domain: str
    executable_identity: tuple[int, int, int, int, int]
    cwd: Path
    session_id: str
    status: str
    client_version: str | None = None
    messaging_socket: str | None = None


def _executable_identity(path):
    """Observe ordinary file replacement/change, without reading binary contents."""
    info = path.stat()
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _process(pid, deadline):
    """One consistent OS creation time; no native/kernel birth token parser."""
    _budget(deadline)
    try:
        process = psutil.Process(pid)
        identity = ProcessIdentity(pid, process.create_time())
        if (
            type(identity.created_at) not in {int, float}
            or not math.isfinite(identity.created_at)
            or identity.created_at <= 0
        ):
            raise _unknown()
        if process_alive(identity) is not True:
            raise _unknown()
        domain = pid_domain()
        executable = Path(process.exe())
        if sys.platform != "darwin":
            namespace = os.readlink(Path("/proc") / str(pid) / "ns/pid")
            if "linux::" + namespace != domain:
                raise _unknown()
            executable = Path("/proc") / str(pid) / "exe"
        cwd = Path(process.cwd())
        if not cwd.is_absolute() or not cwd.is_dir():
            raise _unknown()
        captured = _executable_identity(executable)
        _entry(process, executable, cwd)
        if process_alive(identity) is not True:
            raise _unknown()
        _budget(deadline)
        return identity.created_at, domain, captured, cwd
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


def _read_snapshot(directory, name, *, role=None):
    try:
        descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    except OSError as error:
        if type(role) is str and role in {"owner-publication", "owner-recheck"}:
            error.add_note("metadata_entry=" + role)
        raise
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
    """Associate a native PID publication with the ordinary OS process birth.

    Optional native procStart syntax is not an ownership protocol. A native
    startedAt value, or the existing publication timestamps when omitted, keeps
    stale PID files from establishing a new live process. Writable local files
    are not an authentication boundary; clock rollback/PID reuse remains bounded.
    """
    birth = process[0]
    if type(birth) not in {int, float} or not math.isfinite(birth) or birth <= 0 or stamp is None:
        return False
    numerator, denominator = birth.as_integer_ratio()
    published = record.get("startedAt")
    if "startedAt" in record:
        if type(published) is not int or published <= 0 or birth * 1000 >= published:
            return False
        generated = published * 1_000_000
        return numerator * 1_000_000_000 < generated * denominator and generated <= min(stamp[-2:])
    return numerator * 1_000_000_000 < min(stamp[-2:]) * denominator


def observe(home: Path, pid: int, native_id: str, cwd: Path, timeout: float = 5) -> Observation:
    """Read one native-published PID file; absent/stale/foreign means unknown.

    OS create_time binds the observed process. Native clear/resume can retain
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
                raw, stamp = _read_snapshot(sessions_fd, name, role="owner-publication")
                record = _json(raw)
                process = _process(pid, deadline)
                if not isinstance(record, dict):
                    raise _unknown()
                checks = {
                    "pid": type(record.get("pid")) is int and record["pid"] == pid,
                    "kind": record.get("kind") == "interactive",
                    "entrypoint": record.get("entrypoint") == "cli",
                    "session_id": record.get("sessionId") == native_id,
                    "start": _matches_start(record, process, stamp),
                    "pid_domain": record.get("pidDomain") == process[1],
                    "cwd_native": isinstance(record.get("cwd"), str)
                    and record["cwd"] == str(process[3]),
                    "cwd_target": process[3].resolve() == cwd.resolve(),
                    "status": isinstance(record.get("status"), str)
                    and record["status"] in {"idle", "busy"},
                }
                if failed := [name for name, matches in checks.items() if not matches]:
                    error = _unknown()
                    error.add_note("metadata_fields=" + ",".join(failed))
                    raise error
                current_raw, current_stamp = _read_snapshot(sessions_fd, name, role="owner-recheck")
                if current_raw != raw or current_stamp != stamp:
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
                    record["messagingSocketPath"]
                    if isinstance(record.get("messagingSocketPath"), str)
                    and record["messagingSocketPath"]
                    and "\0" not in record["messagingSocketPath"]
                    else None,
                )
            finally:
                os.close(sessions_fd)
        finally:
            os.close(home_fd)
    except (OSError, ValueError, IndexError, TypeError, RecursionError) as error:
        raise _unknown() from error
    except GitHarnessError as error:
        raise _unknown() from error
