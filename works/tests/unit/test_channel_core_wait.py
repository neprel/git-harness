"""The actual Channels Core wrapper waits once for state/root exit and pumps PTY."""

import os
import pty
import subprocess
import sys
import termios
import tty
from types import SimpleNamespace
from unittest.mock import Mock

import psutil
import pytest

from tests.native.claude import channel_controller as module

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "command,expected,exit_code",
    [
        ("check", 0, 0),
        ("message", 5, 5),
        ("message", 3, 3),
        ("sync", None, 7),
        ("message", 0, 7),
    ],
)
def test_actual_core_pumps_owned_pty_and_returns_root_without_descendant_eof(
    tmp_path, monkeypatch, command, expected, exit_code
):
    master, slave = pty.openpty()
    original_attributes = termios.tcgetattr(slave)
    tty.setraw(slave)
    release, child_pid = tmp_path / "release", tmp_path / "child"
    code = """import os,subprocess,sys
from pathlib import Path
# Completion depends on the PTY event, with no fixture step expiry.
fd=os.open(sys.argv[1],os.O_RDWR|os.O_NOCTTY)
assert os.read(fd,1)==b'x'
os.close(fd)
child=subprocess.Popen([sys.executable,'-I','-c',
    'from pathlib import Path; import sys,time; p=Path(sys.argv[1]); '
    'exec("while not p.exists(): time.sleep(0.01)")',sys.argv[2]])
Path(sys.argv[3]).write_text(str(child.pid))
print('ROOT 世界',flush=True)
print('ROOT ERROR',file=sys.stderr,flush=True)
sys.exit(int(sys.argv[4]))
"""
    original_run, calls, pumped = subprocess.run, [], []
    child = None

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        assert argv == [
            sys.executable,
            "-I",
            "-B",
            "-m",
            "git_harness",
            command,
            "--target",
            str(tmp_path / "target"),
            "--timeout",
            "15s",
        ]
        assert "timeout" not in kwargs and "capture_output" not in kwargs
        assert kwargs["stdin"] is subprocess.DEVNULL
        assert kwargs["cwd"] == tmp_path and kwargs["env"] == dict(os.environ)
        assert "start_new_session" not in kwargs
        return original_run(
            [
                sys.executable,
                "-I",
                "-c",
                code,
                os.ttyname(slave),
                str(release),
                str(child_pid),
                str(exit_code),
            ],
            **kwargs,
        )

    def pump():
        if not pumped:
            os.write(master, b"x")
            pumped.append(True)

    monkeypatch.setattr(module.subprocess, "run", run)
    monkeypatch.setattr(module, "TARGET", tmp_path / "target")
    case = module.Scenario.__new__(module.Scenario)
    case.target = SimpleNamespace(launch_directory=tmp_path)
    case.view = SimpleNamespace(pump=pump, status=None, master=master)
    case.report, case.save = {"cli": []}, Mock()
    try:
        if expected is not None and expected != exit_code:
            with pytest.raises(AssertionError, match="Core result"):
                case.core(command, expected=expected)
        else:
            result = case.core(command, expected=expected)
            assert result.returncode == exit_code
            assert result.stdout == "ROOT 世界\n" and result.stderr == "ROOT ERROR\n"
        assert len(calls) == 1 and pumped == [True]
        # A PIPE-based communicate would still be waiting for this live child.
        child = psutil.Process(int(child_pid.read_text()))
        assert child.is_running()
        assert case.report["cli"][0]["exit"] == exit_code
        case.save.assert_called_once_with()
    finally:
        release.touch()
        if child is not None:
            child.wait()
        termios.tcsetattr(slave, termios.TCSANOW, original_attributes)
        os.close(master)
        os.close(slave)
