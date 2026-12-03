"""Ordinary owned PTY: outside-session tcgetpgrp and known-PID BSD metadata."""

import ctypes
import errno
import json
import os
import pty
import select
import signal
from contextlib import suppress

import psutil


class BSDInfo(ctypes.Structure):
    _fields_ = [
        ("prefix", ctypes.c_uint32 * 12),
        ("comm", ctypes.c_char * 16),
        ("name", ctypes.c_char * 32),
        ("nfiles", ctypes.c_uint32),
        ("pgid", ctypes.c_uint32),
        ("jobc", ctypes.c_uint32),
        ("device", ctypes.c_uint32),
        ("foreground", ctypes.c_uint32),
        ("nice", ctypes.c_int32),
        ("birth_seconds", ctypes.c_uint64),
        ("birth_microseconds", ctypes.c_uint64),
    ]


assert ctypes.sizeof(BSDInfo) == 136
query = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True).proc_pidinfo
query.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
query.restype = ctypes.c_int
pid, master = pty.fork()
if pid == 0:
    print(os.ttyname(0), flush=True)
    os.read(0, 1024)
    os._exit(0)
ended = False
try:
    assert select.select([master], [], [], 2)[0]
    tty = os.read(master, 1024).decode().strip()
    assert os.getsid(0) != os.getsid(pid)
    descriptor = os.open(tty, os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        try:
            os.tcgetpgrp(descriptor)
        except OSError as error:
            assert error.errno == errno.ENOTTY
        else:
            raise AssertionError("expected outside-session tcgetpgrp refusal")
        values = []
        for _ in range(2):
            info = BSDInfo()
            assert query(pid, 3, 0, ctypes.byref(info), ctypes.sizeof(info)) == ctypes.sizeof(info)
            assert info.prefix[3] == pid
            assert info.pgid == info.foreground == os.getpgid(pid)
            assert info.device == os.fstat(descriptor).st_rdev
            assert (
                info.birth_seconds + info.birth_microseconds / 1_000_000
                == psutil.Process(pid).create_time()
            )
            values.append(
                (
                    info.birth_seconds,
                    info.birth_microseconds,
                    info.pgid,
                    os.getsid(pid),
                    info.device,
                    info.foreground,
                )
            )
        assert values[0] == values[1]
    finally:
        os.close(descriptor)
    os.write(master, b"done\n")
    waited, status = os.waitpid(pid, 0)
    ended = True
    assert waited == pid and os.waitstatus_to_exitcode(status) == 0
finally:
    if not ended:
        with suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)
    os.close(master)
print(
    json.dumps(
        {
            "platform": os.uname().sysname,
            "architecture": os.uname().machine,
            "ordinary_owned_pty": True,
            "observer_outside_child_session": True,
            "existing_tcgetpgrp_returns_ENOTTY": True,
            "known_pid_bsdinfo_bytes": 136,
            "kernel_pgid_equals_foreground_and_actual_group": True,
            "kernel_controlling_device_matches_opened_TTY": True,
            "kernel_birth_matches_psutil": True,
            "relevant_identity_snapshot_stable": True,
            "normal_child_exit_zero": True,
            "native_client_invocations": 0,
            "scope": "OS foreground primitive only; no Native input authority claim",
        },
        indent=2,
    )
)
