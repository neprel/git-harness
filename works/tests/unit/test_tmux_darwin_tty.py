"""Known-PID Darwin foreground reader and a real ordinary private PTY."""

import ctypes
import errno
import os
import pty
import select
import signal
import sys
from contextlib import suppress
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import tmux as module
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner


@pytest.fixture
def metadata(monkeypatch):
    state = SimpleNamespace(
        size=136,
        pid=77,
        status=3,
        pgid=7,
        foreground=7,
        device=34816,
        birth_seconds=1,
        birth_microseconds=100,
        session=7,
        calls=[],
    )

    def query(pid, flavor, argument, pointer, size):
        assert (pid, flavor, argument, size) == (77, 3, 0, 136)
        value = pointer._obj
        for field in (
            "pid",
            "status",
            "pgid",
            "foreground",
            "device",
            "birth_seconds",
            "birth_microseconds",
        ):
            setattr(value, field, getattr(state, field))
        state.calls.append(pid)
        ctypes.set_errno(errno.EACCES)
        return state.size

    def library(path, *, use_errno):
        assert path == "/usr/lib/libproc.dylib" and use_errno
        return SimpleNamespace(proc_pidinfo=query)

    def session(pid):
        assert pid == 77
        return state.session

    monkeypatch.setattr(ctypes, "CDLL", library)
    monkeypatch.setattr(module.os, "getsid", session)
    return state


def test_only_known_pid_public_fixed_size_metadata_is_used(metadata):
    assert module._darwin_tty(77) == (1_000_100, 7, 7, 34816, 7)
    assert metadata.calls == [77]


@pytest.mark.parametrize(
    "field,value",
    [
        ("size", 0),
        ("size", 135),
        ("pid", 78),
        ("status", 5),
        ("status", 0),
        ("status", 6),
        ("pgid", 0),
        ("foreground", 0),
        ("device", 0),
        ("birth_seconds", 0),
        ("session", 0),
    ],
)
def test_unreadable_partial_foreign_dead_or_unverified_state_refuses(metadata, field, value):
    setattr(metadata, field, value)
    if field == "birth_seconds":
        metadata.birth_microseconds = 0
    assert module._darwin_tty(77) is None


def test_unavailable_known_session_refuses(metadata, monkeypatch):
    def unavailable(pid):
        raise ProcessLookupError

    monkeypatch.setattr(module.os, "getsid", unavailable)
    assert module._darwin_tty(77) is None


@pytest.mark.skipif(
    sys.platform != "darwin", reason="actual Darwin BSDINFO and outside-session PTY"
)
def test_real_outside_observer_verifies_ordinary_pty_without_ioctl(tmp_path):
    pid, master = pty.fork()
    if pid == 0:
        os.write(1, (os.ttyname(0) + "\n").encode())
        os.read(0, 1024)
        os._exit(0)
    ended = False
    try:
        assert select.select([master], [], [], 2)[0]
        tty = os.read(master, 1024).decode().strip()
        assert os.getsid(0) != os.getsid(pid)
        identity = ProcessIdentity(pid, psutil.Process(pid).create_time())
        session = NativeSession(
            "fixture", "ordinary", Path(tmp_path), owner=RuntimeOwner("owned", identity, "scope")
        )
        descriptor = os.open(tty, os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            with pytest.raises(OSError) as error:
                os.tcgetpgrp(descriptor)
            assert error.value.errno == errno.ENOTTY
        finally:
            os.close(descriptor)
        assert module.TmuxTransport()._foreground(session, pid, tty)
        assert not module.TmuxTransport()._foreground(session, pid + 1_000_000, tty)
        os.write(master, b"done\n")
        waited, status = os.waitpid(pid, 0)
        ended = True
        assert waited == pid and os.waitstatus_to_exitcode(status) == 0
        assert not module.TmuxTransport()._foreground(session, pid, tty)
    finally:
        if not ended:
            with suppress(ProcessLookupError):
                os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
        os.close(master)
