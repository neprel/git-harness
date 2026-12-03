"""File-backed test-process capture; ordinary Python only, no native harness."""

import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.support import workspace as module


@pytest.mark.skipif(
    sys.platform != "darwin", reason="actual Mac capture and known-holder exit status"
)
def test_detached_stdio_holder_does_not_delay_completed_root_capture():
    product = Path(__file__).resolve().parents[2]
    probe = product.parent / "probes/TASK-028/check_macos_descendant_stdio.py"
    result = subprocess.run(
        [sys.executable, "-I", str(probe)],
        cwd=product,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    facts = json.loads(result.stdout)
    assert facts["root_exit_before_cleanup"] == facts["root_exit_after_cleanup"] == 0
    assert facts["holder_alive_after_root_cleanup"] and facts["holder_separate_group"]
    assert facts["capture_returned_root_result"] and facts["root_complete_output_captured"]
    assert facts["surfaced_timeout_seconds"] is None
    assert facts["controlled_holder_released_exit_zero"] and facts["native_client_invocations"] == 0


@pytest.mark.parametrize("code", [0, 7])
def test_real_output_bytes_and_nonzero_root_result_are_preserved(workspace, monkeypatch, code):
    owned = module.Processes(workspace)
    original = owned.spawn

    def spawn(argv, **kwargs):
        for key in ("stdout", "stderr"):
            info = os.fstat(kwargs[key].fileno())
            assert info.st_uid == os.getuid() and info.st_mode & 0o077 == 0
        return original(argv, **kwargs)

    monkeypatch.setattr(owned, "spawn", spawn)
    program = (
        "import sys;sys.stdout.buffer.write(b'\\xffout\\x00');"
        "sys.stderr.buffer.write(b'\\xfeerr\\x00');sys.exit(" + str(code) + ")"
    )
    result = owned.capture([sys.executable, "-I", "-c", program], timeout=2)
    assert result.returncode == code
    assert result.stdout == b"\xffout\x00" and result.stderr == b"\xfeerr\x00"
    assert len(owned.children) == 1 and owned.children[0].poll() == code


def test_real_timeout_keeps_exact_budget_partial_bytes_and_reaps_root(workspace, monkeypatch):
    owned = module.Processes(workspace)
    ready = workspace.work / "ready"
    program = (
        "import sys,time;from pathlib import Path;"
        "sys.stdout.buffer.write(b'partial-out');sys.stdout.flush();"
        "sys.stderr.buffer.write(b'partial-err');sys.stderr.flush();"
        "Path(sys.argv[1]).touch();time.sleep(30)"
    )
    original = owned.spawn

    def spawn(argv, **kwargs):
        process = original(argv, **kwargs)
        until = time.monotonic() + 2
        while not ready.exists() and time.monotonic() < until:
            time.sleep(0.01)
        assert ready.exists()
        return process

    monkeypatch.setattr(owned, "spawn", spawn)
    with pytest.raises(subprocess.TimeoutExpired) as error:
        owned.capture([sys.executable, "-I", "-c", program, str(ready)], timeout=0.05)
    assert error.value.timeout == 0.05
    assert error.value.output == b"partial-out" and error.value.stderr == b"partial-err"
    assert len(owned.children) == 1 and owned.children[0].poll() is not None


@pytest.mark.parametrize(
    "failure",
    [subprocess.TimeoutExpired(["root"], 0.75), RuntimeError("root"), KeyboardInterrupt()],
)
@pytest.mark.parametrize("optional_failure", ["cleanup", "read", "close"])
def test_optional_cleanup_or_capture_failure_never_replaces_original(
    workspace, monkeypatch, failure, optional_failure
):
    owned = module.Processes(workspace)
    waits, closes = [], []

    def wait(*, timeout):
        waits.append(timeout)
        raise failure

    monkeypatch.setattr(owned, "spawn", lambda *args, **kwargs: SimpleNamespace(wait=wait))

    def close():
        closes.append(True)
        if optional_failure == "cleanup":
            raise OSError("optional owned cleanup failure")

    monkeypatch.setattr(owned, "close", close)

    class Stream(io.BytesIO):
        def seek(self, *args):
            if optional_failure == "read":
                raise OSError("optional capture read failure")
            return super().seek(*args)

        def fileno(self):
            return 1234

        def __exit__(self, *args):
            if optional_failure == "close":
                raise OSError("optional stream close failure")
            return super().__exit__(*args)

    monkeypatch.setattr(module.tempfile, "TemporaryFile", lambda **kwargs: Stream())
    monkeypatch.setattr(module.os, "fstat", lambda fd: SimpleNamespace(st_size=0))

    def pread(fd, size, offset):
        if optional_failure == "read":
            raise OSError("optional capture read failure")
        return b""

    monkeypatch.setattr(module.os, "pread", pread)
    with pytest.raises(type(failure)) as observed:
        owned.capture(["never-executed"], timeout=0.75)
    assert observed.value is failure
    assert waits == [0.75] and closes == [True]


def test_cleanup_failure_after_success_is_not_a_successful_capture(workspace, monkeypatch):
    owned = module.Processes(workspace)
    failure = RuntimeError("cleanup")
    monkeypatch.setattr(owned, "spawn", lambda *a, **k: SimpleNamespace(wait=lambda **kw: 0))

    def close():
        raise failure

    monkeypatch.setattr(owned, "close", close)
    with pytest.raises(RuntimeError) as observed:
        owned.capture(["never-executed"], timeout=1)
    assert observed.value is failure


def test_original_exception_cause_is_preserved(workspace, monkeypatch):
    owned = module.Processes(workspace)
    cause = ValueError("original cause")
    failure = RuntimeError("root failure")
    failure.__cause__ = cause

    def wait(**kwargs):
        raise failure

    def close():
        raise OSError("optional cleanup")

    monkeypatch.setattr(owned, "spawn", lambda *args, **kwargs: SimpleNamespace(wait=wait))
    monkeypatch.setattr(owned, "close", close)
    with pytest.raises(RuntimeError) as observed:
        owned.capture(["never-executed"], timeout=1)
    assert observed.value is failure and observed.value.__cause__ is cause


def test_collection_reads_fixed_file_size_not_future_descendant_output(workspace, monkeypatch):
    owned = module.Processes(workspace)
    original = module.os.pread
    sizes = []

    def pread(fd, size, offset):
        sizes.append(size)
        assert offset == 0 and os.lseek(fd, 0, os.SEEK_CUR) == 8
        os.write(fd, b"later-descendant-bytes")
        position = os.lseek(fd, 0, os.SEEK_CUR)
        result = original(fd, size, offset)
        assert os.lseek(fd, 0, os.SEEK_CUR) == position
        return result

    monkeypatch.setattr(module.os, "pread", pread)

    def spawn(argv, *, stdout, stderr):
        stdout.write(b"root-out")
        stderr.write(b"root-err")
        stdout.flush()
        stderr.flush()
        return SimpleNamespace(wait=lambda **kw: 0, returncode=0)

    monkeypatch.setattr(owned, "spawn", spawn)
    monkeypatch.setattr(owned, "close", lambda: None)
    result = owned.capture(["never-executed"], timeout=1)
    assert result.returncode == 0 and (result.stdout, result.stderr) == (b"root-out", b"root-err")
    assert sizes == [8, 8]
