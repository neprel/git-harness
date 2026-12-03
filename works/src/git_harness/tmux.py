"""Shared, fail-closed tmux transport. No native harness parsing or shell input."""

import os
import re
import stat
import subprocess
import sys
import uuid
from collections.abc import Callable, Mapping
from contextlib import suppress
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import psutil

from .delivery import DeliveryResult, DeliveryStatus
from .errors import GitHarnessError
from .session import NativeSession, process_alive

if TYPE_CHECKING:
    pass

if TYPE_CHECKING:
    from .harnesses.base import ProbeResult

_FORMAT = "\t".join(
    f"#{{{name}}}"
    for name in (
        "pane_id",
        "pane_pid",
        "pane_dead",
        "pane_in_mode",
        "pane_input_off",
        "pane_tty",
        "socket_path",
    )
)


def _linux_tty(pid: int) -> tuple[int, int, int, int, int] | None:
    """Known-PID kernel terminal state; never enumerate processes or infer idle."""
    try:
        with (Path("/proc") / str(pid) / "stat").open("rb") as stream:
            raw = stream.read(4097)
        if len(raw) > 4096 or raw.partition(b" (")[0] != str(pid).encode():
            return None
        _, separator, tail = raw.rpartition(b") ")
        fields = tail.split()
        if (
            not separator
            or len(fields) < 20
            or fields[0] not in {b"R", b"S", b"D", b"T", b"t", b"W", b"K", b"P", b"I"}
        ):
            return None
        group, session, device, foreground, birth = (int(fields[i]) for i in (2, 3, 4, 5, 19))
        if (
            min(group, session, foreground, birth) <= 0
            or device == 0
            or not -(2**31) <= device < 2**31
        ):
            return None
        return birth, group, session, device & 0xFFFFFFFF, foreground
    except (OSError, ValueError):
        return None


def _darwin_tty(pid: int) -> tuple[int, int, int, int, int] | None:
    """Public known-PID BSD terminal facts; no input or native idle authority."""
    import ctypes

    class BSDInfo(ctypes.Structure):
        _fields_ = [
            (name, ctypes.c_uint32)
            for name in (
                "flags",
                "status",
                "xstatus",
                "pid",
                "ppid",
                "uid",
                "gid",
                "ruid",
                "rgid",
                "svuid",
                "svgid",
                "reserved",
            )
        ] + [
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

    try:
        query = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True).proc_pidinfo
        query.argtypes = [
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint64,
            ctypes.c_void_p,
            ctypes.c_int,
        ]
        query.restype = ctypes.c_int
        value = BSDInfo()
        # Public PROC_PIDTBSDINFO=3. Read only this captured PID, one fixed record.
        if (
            query(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value)) != ctypes.sizeof(value)
            or value.pid != pid
            or value.status not in {1, 2, 3, 4}  # Known live BSD states; never SZOMB/unknown.
        ):
            return None
        birth = value.birth_seconds * 1_000_000 + value.birth_microseconds
        session = os.getsid(pid)
        if min(birth, value.pgid, session, value.foreground) <= 0 or value.device == 0:
            return None
        return birth, value.pgid, session, value.device, value.foreground
    except (OSError, ValueError):
        return None


class TmuxTransport:
    def _run(
        self,
        socket: str | None,
        arguments: list[str],
        timeout: float,
        data: str | None = None,
        environment: Mapping[str, str] | None = None,
    ) -> str:
        prefix = ["tmux", "-N", "-S", socket] if socket else ["tmux", "-N"]
        result = subprocess.run(
            [*prefix, *arguments],
            input=data,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=timeout,
            check=True,
            env=environment,
        )
        return result.stdout

    def discover(self, environment: Mapping[str, str], timeout: float) -> dict[str, str]:
        """Read actual server socket; this alone never establishes native ownership."""
        pane = environment.get("TMUX_PANE", "")
        if not re.fullmatch(r"%\d+", pane):
            return {}
        socket = self._run(
            None,
            ["display-message", "-p", "-t", pane, "#{socket_path}"],
            timeout,
            environment=environment,
        ).strip()
        if not Path(socket).is_absolute():
            return {}
        return {"tmux_pane_id": pane, "tmux_socket": str(Path(socket).resolve())}

    def discover_current(
        self, native: NativeSession, environment: Mapping[str, str], timeout: float
    ) -> dict[str, str]:
        """Automatic registration requires a verified current native process."""
        if native.owner is None:
            return {}
        try:
            endpoints = self.discover(environment, timeout)
            candidate = replace(native, endpoints={**native.endpoints, **endpoints})
            return endpoints if endpoints and self._pane(candidate, timeout) else {}
        except (OSError, subprocess.SubprocessError):
            return {}

    def _foreground(self, native: NativeSession, pane_pid: int, tty: str) -> bool:
        """Require owner ancestry, process creation proof and foreground TTY group."""
        if native.owner is None or process_alive(native.owner.process) is not True:
            return False
        try:
            process = psutil.Process(native.owner.process.pid)
            if process.create_time() != native.owner.process.created_at:
                return False
            ancestors = {p.pid for p in process.parents()}
            if pane_pid != process.pid and pane_pid not in ancestors:
                return False
            if process.terminal() != tty or not tty.startswith("/dev/") or os.name == "nt":
                return False
            descriptor = os.open(tty, os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
            try:
                if sys.platform in {"linux", "darwin"}:
                    # tcgetpgrp requires the caller's controlling terminal. A
                    # message sender is outside the recipient's session. Bind
                    # that known PID's kernel foreground group to the actual TTY.
                    device = os.fstat(descriptor)
                    reader = _linux_tty if sys.platform == "linux" else _darwin_tty
                    before = reader(process.pid)
                    if (
                        before is None
                        or not stat.S_ISCHR(device.st_mode)
                        or before[3] != device.st_rdev
                        or before[1] != before[4]
                        or os.getpgid(process.pid) != before[1]
                    ):
                        return False
                    current = os.stat(tty)
                    return (
                        reader(process.pid) == before
                        and (current.st_dev, current.st_ino, current.st_rdev)
                        == (device.st_dev, device.st_ino, device.st_rdev)
                        and (
                            pane_pid == process.pid
                            or any(p.pid == pane_pid for p in process.parents())
                        )
                        and process.terminal() == tty
                        and process.create_time() == native.owner.process.created_at
                        and process_alive(native.owner.process) is True
                    )
                return os.tcgetpgrp(descriptor) == os.getpgid(process.pid)
            finally:
                os.close(descriptor)
        except (OSError, psutil.Error):
            return False

    def _pane(self, native: NativeSession, timeout: float) -> tuple[str, str] | None:
        pane = native.endpoints.get("tmux_pane_id", "")
        socket = native.endpoints.get("tmux_socket", "")
        if not re.fullmatch(r"%\d+", pane) or not Path(socket).is_absolute():
            return None
        fields = (
            self._run(socket, ["display-message", "-p", "-t", pane, _FORMAT], timeout)
            .strip()
            .split("\t")
        )
        if len(fields) != 7:
            return None
        actual, pid, dead, mode, disabled, tty, actual_socket = fields
        if (
            actual != pane
            or dead != "0"
            or mode != "0"
            or disabled != "0"
            or Path(actual_socket).resolve() != Path(socket).resolve()
            or not pid.isdecimal()
            or not self._foreground(native, int(pid), tty)
        ):
            return None
        return pane, socket

    def send(
        self,
        native: NativeSession,
        message: str,
        timeout: float,
        verify: Callable[[str | None], "ProbeResult | None"],
    ) -> DeliveryResult:
        from .harnesses.base import Activity

        def safe(expected_input: str | None = None):
            state = verify(expected_input)
            return (
                state is not None
                and state.available is True
                and state.status == Activity.IDLE
                and state.safe_terminal
                and self._pane(native, timeout) is not None
            )

        # Bracketed paste terminators and other terminal controls cannot be text
        # on this transport. Native delivery still accepts their original bytes.
        if any((ord(c) < 32 and c not in "\n\t") or ord(c) == 127 for c in message):
            return DeliveryResult(
                DeliveryStatus.DEFERRED, "text contains terminal controls", "tmux"
            )
        buffer = f"git-harness-{uuid.uuid4().hex}"
        attempted = False
        loaded = False
        socket = native.endpoints.get("tmux_socket")
        pane = native.endpoints.get("tmux_pane_id", "")
        try:
            if not safe():
                return DeliveryResult(
                    DeliveryStatus.DEFERRED, "safe foreground pane is unverified", "tmux"
                )
            syntax = self._run(socket, ["list-commands", "paste-buffer"], timeout)
            command = re.fullmatch(
                r"paste-buffer \(pasteb\) \[-([A-Za-z]+)\](?: \[[^\]\r\n]+\])*\n?", syntax
            )
            if command is None or "r" not in command[1]:
                return DeliveryResult(DeliveryStatus.UNAVAILABLE, "tmux operation failed", "tmux")
            # Newer tmux sanitizes ESC in buffer data unless -S is given.
            # Older tmux passes it through and does not accept that flag.
            paste_flags = ["-r", "-S"] if "S" in command[1] else ["-r"]
            loaded = True
            # tmux's -p inserts delimiters only when its internal screen mode
            # requests them; older tmux has no bracket_paste_flag format to query.
            # Frame once explicitly, preserving the original text for the
            # adapter's exact-input check before the separate Enter operation.
            framed = "\x1b[200~" + message + "\x1b[201~"
            self._run(socket, ["load-buffer", "-b", buffer, "-"], timeout, framed)
            if not safe():
                return DeliveryResult(
                    DeliveryStatus.DEFERRED, "pane or input state changed", "tmux"
                )
            attempted = True
            self._run(socket, ["paste-buffer", *paste_flags, "-b", buffer, "-t", pane], timeout)
            if not safe(message):
                return DeliveryResult(
                    DeliveryStatus.UNCERTAIN, "text pasted; submission unverified", "tmux"
                )
            self._run(socket, ["send-keys", "-t", pane, "Enter"], timeout)
            return DeliveryResult(
                DeliveryStatus.ACCEPTED, "terminal input submitted; processing unverified", "tmux"
            )
        except GitHarnessError:
            if not attempted:
                raise
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN,
                "text may be pasted; ownership verification failed",
                "tmux",
            )
        except (OSError, subprocess.SubprocessError):
            status = DeliveryStatus.UNCERTAIN if attempted else DeliveryStatus.UNAVAILABLE
            return DeliveryResult(status, "tmux operation failed", "tmux")
        finally:
            if loaded:
                with suppress(OSError, subprocess.SubprocessError):
                    self._run(socket, ["delete-buffer", "-b", buffer], timeout)
