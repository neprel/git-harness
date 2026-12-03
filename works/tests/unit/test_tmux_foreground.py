"""Known-PID kernel foreground state; no process census, pane or harness is contacted."""

import io
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness import tmux as module
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

pytestmark = pytest.mark.unit


def proc_stat(**changes):
    fields = [b"S", b"123", b"7", b"7", b"34816", b"7", *([b"0"] * 14)]
    fields[19] = b"1000"
    for index, value in changes.items():
        fields[int(index)] = str(value).encode()
    return b"77 (name ) with spaces) " + b" ".join(fields) + b"\n"


def read_stat(monkeypatch, raw=None, error=None):
    original = Path.open

    def opened(path, *args, **kwargs):
        if str(path).startswith("/proc/") and str(path).endswith("/stat"):
            if error:
                raise error
            return io.BytesIO(raw)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", opened)


def test_known_pid_proc_parser_handles_parentheses_and_required_kernel_fields(monkeypatch):
    read_stat(monkeypatch, proc_stat())
    assert module._linux_tty(77) == (1000, 7, 7, 34816, 7)
    assert module._linux_tty(88) is None


@pytest.mark.parametrize(
    "change",
    [
        {"0": "Z"},
        {"0": "?"},
        {"2": 0},
        {"3": 0},
        {"4": 0},
        {"4": 2**40},
        {"5": -1},
        {"19": 0},
        {"2": "bad"},
    ],
)
def test_unknown_dead_background_or_malformed_kernel_values_refuse(monkeypatch, change):
    read_stat(monkeypatch, proc_stat(**change))
    assert module._linux_tty(77) is None


@pytest.mark.parametrize("raw", [b"77 (short) S 1", b"76 (other) S 1", b"x" * 4097])
def test_incomplete_mismatched_or_oversized_proc_observation_refuses(monkeypatch, raw):
    read_stat(monkeypatch, raw)
    assert module._linux_tty(77) is None


def test_unreadable_proc_observation_is_unknown_not_foreground(monkeypatch):
    read_stat(monkeypatch, error=PermissionError("fixture"))
    assert module._linux_tty(77) is None


@pytest.fixture(params=["linux", "darwin"])
def foreground(workspace, monkeypatch, request):
    monkeypatch.setattr(module.sys, "platform", request.param)
    reader = "_linux_tty" if request.param == "linux" else "_darwin_tty"
    native = NativeSession(
        "fixture",
        "A",
        workspace.work,
        owner=RuntimeOwner("owned", ProcessIdentity(77, 100), "scope"),
    )
    process = SimpleNamespace(
        pid=77,
        create_time=lambda: 100,
        terminal=lambda: "/dev/tty-test",
        parents=lambda: [SimpleNamespace(pid=123)],
    )
    monkeypatch.setattr(module.psutil, "Process", lambda pid: process)
    monkeypatch.setattr(module, "process_alive", lambda identity: True)
    state = (1000, 7, 7, 34816, 7)
    monkeypatch.setattr(module, reader, lambda pid: state)
    original_open, original_close = module.os.open, module.os.close
    original_fstat, original_stat = module.os.fstat, module.os.stat
    closed = []
    device = SimpleNamespace(st_mode=stat.S_IFCHR | 0o620, st_rdev=34816, st_dev=1, st_ino=2)
    monkeypatch.setattr(
        module.os,
        "open",
        lambda path, *args, **kwargs: (
            42 if path == "/dev/tty-test" else original_open(path, *args, **kwargs)
        ),
    )
    monkeypatch.setattr(
        module.os, "close", lambda fd: closed.append(fd) if fd == 42 else original_close(fd)
    )
    monkeypatch.setattr(module.os, "fstat", lambda fd: device if fd == 42 else original_fstat(fd))
    monkeypatch.setattr(
        module.os,
        "stat",
        lambda path, *args, **kwargs: (
            device if str(path) == "/dev/tty-test" else original_stat(path, *args, **kwargs)
        ),
    )
    monkeypatch.setattr(module.os, "getpgid", lambda pid: 7)

    def forbidden(fd):
        raise AssertionError("outside observer ioctl must not be called")

    monkeypatch.setattr(module.os, "tcgetpgrp", forbidden)
    return SimpleNamespace(
        native=native,
        process=process,
        state=state,
        reader=reader,
        device=device,
        closed=closed,
        check=lambda: module.TmuxTransport()._foreground(native, 123, "/dev/tty-test"),
    )


def test_outside_observer_uses_recipient_kernel_group_and_device(foreground):
    assert foreground.check() and foreground.closed == [42]


@pytest.mark.parametrize(
    "change",
    [
        "unknown",
        "background",
        "wrong-device",
        "not-character",
        "changed-device",
        "changed-stat",
        "changed-group",
        "changed-birth",
        "changed-terminal",
        "changed-ancestry",
        "owner-unknown",
    ],
)
def test_foreground_requires_stable_device_group_birth_terminal_and_ancestry(
    foreground, monkeypatch, change
):
    context = foreground
    if change == "unknown":
        monkeypatch.setattr(module, context.reader, lambda pid: None)
    elif change == "background":
        monkeypatch.setattr(module, context.reader, lambda pid: (1000, 7, 7, 34816, 8))
    elif change == "wrong-device":
        context.device.st_rdev = 34817
    elif change == "not-character":
        context.device.st_mode = stat.S_IFREG | 0o600
    elif change == "changed-device":
        original = module.os.stat
        monkeypatch.setattr(
            module.os,
            "stat",
            lambda path, *args, **kwargs: (
                SimpleNamespace(st_dev=1, st_ino=3, st_rdev=34816)
                if str(path) == "/dev/tty-test"
                else original(path, *args, **kwargs)
            ),
        )
    elif change == "changed-stat":
        values = iter([context.state, (1001, 7, 7, 34816, 7)])
        monkeypatch.setattr(module, context.reader, lambda pid: next(values))
    elif change == "changed-group":
        monkeypatch.setattr(module.os, "getpgid", lambda pid: 8)
    elif change == "changed-birth":
        values = iter([100, 200])
        context.process.create_time = lambda: next(values)
    elif change == "changed-terminal":
        values = iter(["/dev/tty-test", "/dev/other"])
        context.process.terminal = lambda: next(values)
    elif change == "changed-ancestry":
        values = iter([[SimpleNamespace(pid=123)], []])
        context.process.parents = lambda: next(values)
    else:
        monkeypatch.setattr(module, "process_alive", lambda identity: None)
    assert not context.check()
    assert context.closed == ([] if change == "owner-unknown" else [42])
