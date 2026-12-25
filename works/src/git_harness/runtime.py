"""Ordinary operation budgets, local JSON and process snapshot utilities."""

import ctypes
import json
import math
import os
import socket
import stat
import struct
import sys
import time
from pathlib import Path

from .errors import ExitCode, GitHarnessError

MAX_FILE = 1024 * 1024


def peer_identity(connection):
    if sys.platform == "darwin":
        # Darwin's public getpeereid and SOL_LOCAL/LOCAL_PEERPID APIs.
        query = ctypes.CDLL(None, use_errno=True).getpeereid
        query.argtypes = [
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_uint),
            ctypes.POINTER(ctypes.c_uint),
        ]
        query.restype = ctypes.c_int
        uid, gid = ctypes.c_uint(), ctypes.c_uint()
        if query(connection.fileno(), ctypes.byref(uid), ctypes.byref(gid)) != 0:
            code = ctypes.get_errno()
            raise OSError(code, os.strerror(code))
        pid = connection.getsockopt(0, 2)
        return pid, uid.value
    if not hasattr(socket, "SO_PEERCRED"):
        raise OSError("Unix peer credentials are unavailable")
    pid, uid, _ = struct.unpack(
        "3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
    )
    return pid, uid


def child_sockets(child, budget, *, directory_prefix, filename):
    """Existing Unix listeners in this captured launch tree; no filesystem search."""
    import psutil

    from .processes import ProcessIdentity
    from .session import process_alive

    budget.remaining()
    if process_alive(child) is not True:
        raise uncertain("launched process is unavailable")
    parent = psutil.Process(child.pid)
    if parent.uids().real != os.geteuid() or parent.create_time() != child.created_at:
        raise uncertain("launched process changed")
    result = {}
    for process in (parent, *parent.children(recursive=True)):
        budget.remaining()
        try:
            if process.uids().real != os.geteuid():
                continue
            identity = ProcessIdentity(process.pid, process.create_time())
            for connection in process.net_connections(kind="unix"):
                address = connection.laddr
                if connection.type != socket.SOCK_STREAM or not isinstance(address, str):
                    continue
                path = Path(address)
                if (
                    path.is_absolute() and path.name == filename
                    and path.parent.name.startswith(directory_prefix)
                ):
                    if process_alive(identity) is not True:
                        raise uncertain("launched listener process changed")
                    result[(identity.pid, identity.created_at, str(path))] = (identity, path)
        except (psutil.NoSuchProcess, psutil.ZombieProcess):
            continue
    budget.remaining()
    if process_alive(child) is not True:
        raise uncertain("launched process ended during discovery")
    return tuple(result.values())


class Budget:
    def __init__(self, timeout: float):
        if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout < 0:
            raise uncertain("invalid operation time budget")
        self.deadline = time.monotonic() + timeout

    def remaining(self) -> float:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise uncertain("operation exceeded its time budget")
        return remaining


def uncertain(message):
    return GitHarnessError("uncertain_owner", message, ExitCode.UNCERTAIN)


def conflict(message):
    return GitHarnessError("owner_changed", message, ExitCode.CONFLICT)


def namespace():
    if sys.platform.startswith("linux"):
        return f"pid-namespace-v1:{os.stat('/proc/self/ns/pid').st_ino}"
    if sys.platform == "darwin":
        return "host-process-namespace-v1"
    raise uncertain("local process namespace is unsupported")


def private_runtime(target) -> None:
    """Refuse unsafe existing runtime paths; never chmod user configuration."""
    path = target.runtime_directory
    if not path.exists() and not path.is_symlink():
        return
    try:
        info = path.lstat()
        if (
            not stat.S_ISDIR(info.st_mode)
            or path.is_symlink()
            or (
                os.name != "nt"
                and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077)
            )
        ):
            raise ValueError
    except (OSError, ValueError) as error:
        raise uncertain("local runtime directory is not private and owned") from error


def _private_read(path: Path, *, private: bool | None = True) -> dict:
    """Bound one regular-file descriptor before parsing.

    None preserves legacy plain-map permissions while enforcing privacy for a
    versioned local record. Nonblocking open rejects FIFOs without waiting
    for a writer; fstat validates the opened object, not a racy path precheck.
    """
    from .session import _object

    descriptor = os.open(
        path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    )
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE:
            raise ValueError("local data must be a bounded regular file")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read(MAX_FILE + 1)
        if len(raw) > MAX_FILE:
            raise ValueError("local file exceeded its size limit")
        try:
            value = json.loads(
                raw.decode("utf-8"),
                object_pairs_hook=_object,
                parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")),
            )
        except RecursionError as error:
            raise ValueError("local JSON nesting exceeds parser limits") from error
        if not isinstance(value, dict):
            raise ValueError("local file must be an object")
        needs_private = private is True or (
            private is None and ("version" in value or "entries" in value)
        )
        if (
            needs_private
            and os.name != "nt"
            and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077)
        ):
            raise ValueError("local data must be private and owned")
        return value
    finally:
        os.close(descriptor)


def read_pair(target):
    from .session import _digest, _proofs, read_registration

    data = read_registration(target) if target.path.exists() else None
    return data, _proofs(target).get(_digest(data)) if data is not None else None


def _pair_equal(left, right):
    from .session import same_registration

    return same_registration(left[0], right[0]) and left[1] == right[1]
