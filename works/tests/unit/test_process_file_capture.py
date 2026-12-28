"""File-backed test-process capture; ordinary Python only, no native harness."""

import io
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from tests.support import workspace as module

UV_EXECUTABLE = shutil.which("uv")
SANDBOX_EXECUTABLE = shutil.which("sandbox-exec")


@pytest.mark.darwin_kernel
def test_detached_stdio_holder_does_not_delay_completed_root_capture():
    product = Path(__file__).resolve().parents[2]
    probe = product.parent / "probes/TASK-028/check_macos_descendant_stdio.py"
    result = subprocess.run(
        [sys.executable, "-I", str(probe)],
        cwd=product,
        capture_output=True,
        text=True,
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
    stages = []
    result = owned.capture(
        [sys.executable, "-I", "-c", program], progress=lambda stage, *_: stages.append(stage)
    )
    assert result.returncode == code
    assert result.stdout == b"\xffout\x00" and result.stderr == b"\xfeerr\x00"
    assert len(owned.children) == 1 and owned.children[0].poll() == code
    assert stages == ["root-started", "root-exited", "cleanup-started", "cleanup-complete"]


def test_real_timeout_keeps_exact_budget_partial_bytes_and_reaps_root(workspace, monkeypatch):
    owned = module.Processes(workspace)
    ready = workspace.work / "ready"
    program = (
        "import sys,time;from pathlib import Path;"
        "sys.stdout.buffer.write(b'partial-out');sys.stdout.flush();"
        "sys.stderr.buffer.write(b'partial-err');sys.stderr.flush();"
        "Path(sys.argv[1]).touch();import threading;threading.Event().wait()"
    )
    original = owned.spawn

    def spawn(argv, **kwargs):
        process = original(argv, **kwargs)
        while not ready.exists():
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


@pytest.mark.darwin_kernel
@pytest.mark.parametrize("route", ["shell-sigint", "python-sigterm"])
def test_real_shell_uv_capture_signal_route_preserves_only_observed_boundaries(
    workspace, processes, route
):
    assert UV_EXECUTABLE and SANDBOX_EXECUTABLE, "existing uv/seatbelt tools required"
    product = Path(__file__).resolve().parents[2]
    report = workspace.root / "observed.json"
    inner = workspace.root / "inner.py"
    inner.write_text(rf"""
import os,sys
sys.path.insert(0,{str(product)!r})
import pytest
from scripts import run_native
def controlled(arguments):
 print('controlled-inner-output',flush=True)
 os.write(int(sys.argv[1]),b'R\n');os.close(int(sys.argv[1]))
 assert sys.stdin.readline()=='release\n'
 raise KeyboardInterrupt('controlled fake inner exit')
pytest.main=controlled
raise SystemExit(run_native.main(['--inside','--client','codex','--suite','acceptance',
 '--manifest',{str(workspace.root / "unused-manifest")!r},'--report',{str(report)!r}]))
""")
    outer = workspace.root / "outer.py"
    outer.write_text(rf"""
import json,os,sys,psutil
sys.path.insert(0,{str(product)!r})
from scripts import run_native
original=run_native.Processes
confined=run_native.confinement_command
reader,writer=os.pipe()
instances=[]
class Observed(original):
 def __init__(self,workspace):
  super().__init__(workspace);instances.append(self)
 def spawn(self,argv,**kwargs):
  child=super().spawn(argv,pass_fds=(writer,),**kwargs)
  birth=psutil.Process(child.pid).create_time()
  print(json.dumps(dict(event='spawn-returned',pid=child.pid,birth=birth,
   outer_pid=os.getpid(),outer_parent=os.getppid(),pgid=os.getpgid(child.pid))),flush=True)
  os.close(writer)
  with os.fdopen(reader,'rb') as ready:
   assert ready.readline()==b'R\n'
  print(json.dumps(dict(event='inner-entered-confinement-verified')),flush=True)
  return child
run_native.Processes=Observed
run_native.confinement_command=lambda *a,**k:confined('darwin',
 [sys.executable,'-I',{str(inner)!r},str(writer)],{{'sandbox-exec':{SANDBOX_EXECUTABLE!r}}})
try:
 result=run_native.main(['--client','codex','--suite','acceptance','--manifest',
 {str(workspace.root / "unused-manifest")!r},'--report',{str(report)!r}])
finally:
 for owned in instances:owned.close()
raise SystemExit(result)
""")
    command = shlex.join(
        [UV_EXECUTABLE, "run", "--locked", "--offline", "--no-sync", "python", "-I", str(outer)]
    )
    shell = "if " + command + '; then exit 0; else exit "$?"; fi'
    workspace.work = product
    child = processes.spawn(["/bin/bash", "-c", shell], stdin=subprocess.PIPE)
    observed = None
    try:
        first = child.stdout.readline()
        assert first, child.stderr.read().decode(errors="replace")
        observed = json.loads(first)
        assert observed["event"] == "spawn-returned"
        assert observed["pgid"] == observed["pid"]
        entered = json.loads(child.stdout.readline())
        assert entered["event"] == "inner-entered-confinement-verified"
        print(json.dumps({"route": route, "observed": "inner-ready", **observed}), flush=True)
        before = json.loads(report.read_text())
        assert before["case"] == "inner-runner" and before["phase"] == "before-pytest"
        if route == "shell-sigint":
            os.kill(child.pid, signal.SIGINT)
            child.stdin.write(b"release\n")
            child.stdin.flush()
        else:
            os.kill(observed["outer_pid"], signal.SIGTERM)
        out, err = child.communicate()
        facts = json.loads(report.read_text())
        if route == "shell-sigint":
            assert facts["result"] == "incomplete" and facts["phase"] == "before-pytest"
            assert facts["case"] == "inner-runner"
            assert "interrupted_signal" not in facts
            assert b"controlled-inner-output" in out
        else:
            assert facts["error_type"] == "NativeInterrupted"
            assert facts["interrupted_signal"] == signal.SIGTERM
            assert facts["exit"] == 143
            assert facts["client"] == "codex" and facts["suite"] == "acceptance"
            if "inner_progress" in facts:
                assert facts["inner_progress"]["phase"] == "before-pytest"
                assert facts["inner_progress"]["case"] == "inner-runner"
            else:
                assert facts["error_scope"] == "inner_entrypoint"
                assert facts["phase"] == "before-pytest"
                outer = facts["outer_interruption"]
                assert outer["error_type"] == "NativeInterrupted"
                assert outer["error_scope"] == "outer_runner"
                assert outer["interrupted_signal"] == signal.SIGTERM and outer["exit"] == 143
                assert outer["client"] == "codex" and outer["suite"] == "acceptance"
            assert b"native_interrupted" in err
        try:
            process = psutil.Process(observed["pid"])
            assert process.create_time() != observed["birth"]
        except psutil.NoSuchProcess:
            pass
    finally:
        if observed is not None:
            try:
                process = psutil.Process(observed["pid"])
                if process.create_time() == observed["birth"]:
                    process.terminate()
                    process.wait()
            except psutil.NoSuchProcess:
                pass


def test_main_return_marker_is_not_root_exit_and_capture_reports_actual_cleanup(workspace):
    """Real Python shutdown can follow a controller marker; no native client."""
    import socket
    from concurrent.futures import ThreadPoolExecutor

    from scripts.run_native import write_incomplete_report

    marker = workspace.work / "controller.json"
    public = workspace.work / "progress.json"
    owned = module.Processes(workspace)
    observed = []

    def progress(stage, pid, code):
        facts = {"root_pid": pid, "root_exit": code}
        if marker.exists():
            facts.update(json.loads(marker.read_text()))
        write_incomplete_report(
            public, "antigravity-checkpoint", "capture-" + stage, controller=facts
        )
        observed.append((stage, code))

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        program = (
            "import json,socket,sys,threading;from pathlib import Path;"
            "s=socket.create_connection(('127.0.0.1',int(sys.argv[1])));"
            "Path(sys.argv[2]).write_text(json.dumps({'result':'failed'}));"
            "t=threading.Thread(target=lambda:(s.sendall(b'ready'),s.recv(1)));"
            "t.start();raise SystemExit(7)"
        )
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(
                owned.capture,
                [sys.executable, "-I", "-c", program, str(listener.getsockname()[1]), str(marker)],
                progress=progress,
            )
            connection, _ = listener.accept()
            with connection:
                try:
                    assert connection.recv(5) == b"ready"
                    assert json.loads(marker.read_text()) == {"result": "failed"}
                    assert owned.children[0].poll() is None and not future.done()
                finally:
                    connection.sendall(b"x")
            result = future.result()
    assert result.returncode == 7
    assert observed == [
        ("root-started", None),
        ("root-exited", 7),
        ("cleanup-started", 7),
        ("cleanup-complete", 7),
    ]
    report = json.loads(public.read_text())
    assert report["result"] == "incomplete" and report["phase"] == "capture-cleanup-complete"
    assert report["controller"] == {
        "result": "failed",
        "root_pid": owned.children[0].pid,
        "root_exit": 7,
    }


def test_optional_capture_observation_error_preserves_real_result(workspace):
    owned = module.Processes(workspace)

    def unavailable(*_):
        raise OSError("unavailable optional report")

    result = owned.capture(
        [sys.executable, "-I", "-c", "raise SystemExit(9)"], progress=unavailable
    )
    assert result.returncode == 9 and owned.children[0].poll() == 9


@pytest.mark.parametrize(
    "stage,active_primary",
    [
        ("root-started", False),
        ("root-exited", False),
        ("cleanup-started", False),
        ("cleanup-complete", False),
        ("cleanup-started", True),
        ("cleanup-complete", True),
        ("cleanup-started", "base"),
        ("cleanup-complete", "base"),
    ],
)
def test_progress_baseexception_preserves_primary_and_finishes_real_owned_cleanup(
    workspace, monkeypatch, stage, active_primary
):
    owned = module.Processes(workspace)
    observer = KeyboardInterrupt("PRIVATE_OBSERVER")
    original = (
        KeyboardInterrupt("PRIVATE_ORIGINAL_INTERRUPT")
        if active_primary == "base"
        else subprocess.TimeoutExpired("owned wait", 15)
    )
    cause = ValueError("PRIVATE_ORIGINAL_CAUSE")
    original.__cause__ = cause
    observer.__cause__ = cause
    spawn = owned.spawn
    close = owned.close
    closes, observed = [], []

    def capture_spawn(argv, **kwargs):
        child = spawn(argv, **kwargs)
        actual_wait = child.wait
        first = True

        def wait(*args, **kwargs):
            nonlocal first
            if active_primary and first:
                first = False
                raise original
            return actual_wait(*args, **kwargs)

        child.wait = wait
        return child

    def closed():
        close()
        closes.append(True)

    def progress(current, *_):
        observed.append(current)
        if current == stage:
            raise observer

    monkeypatch.setattr(owned, "spawn", capture_spawn)
    monkeypatch.setattr(owned, "close", closed)
    program = "import sys;sys.stdin.read(1)" if active_primary else "print('root complete')"
    try:
        with pytest.raises(type(original) if active_primary else KeyboardInterrupt) as caught:
            owned.capture([sys.executable, "-I", "-c", program], timeout=15, progress=progress)
        assert caught.value is (original if active_primary else observer)
        assert caught.value.__cause__ is cause
        assert stage in observed and closes == [True]
        assert len(owned.children) == 1 and owned.children[0].poll() is not None
    finally:
        close()
