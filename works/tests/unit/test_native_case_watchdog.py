"""Whole-invocation limits use real owned Python, never a native client."""

import json
import os
import signal
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from scripts import run_native
from tests.support.workspace import Processes


def invocation(tmp_path, monkeypatch, body, *, interrupt_on_wait=False):
    driver = tmp_path / "owned-case.py"
    driver.write_text("import os,sys,json,signal,subprocess\nfrom pathlib import Path\n" + body)
    monkeypatch.setattr(run_native, "__file__", str(driver))
    reader, writer = os.pipe()

    class Ready(Processes):
        def spawn(self, arguments, **kwargs):
            process = super().spawn(arguments, pass_fds=(writer,), **kwargs)
            os.close(writer)
            assert os.read(reader, 1024) == b"ready"
            if interrupt_on_wait:
                original_wait = process.wait
                interrupted = False

                def wait(*args, **kwargs):
                    nonlocal interrupted
                    if not interrupted:
                        interrupted = True
                        os.kill(os.getpid(), signal.SIGTERM)
                    return original_wait(*args, **kwargs)

                process.wait = wait
            return process

    monkeypatch.setattr(run_native, "Processes", Ready)
    return SimpleNamespace(
        suite="acceptance",
        client="antigravity",
        manifest=Path(str(writer)),
        report=tmp_path / "report.json",
        case_timeout=0.05,
        inside=False,
        isolation_only=False,
        linux_sudo=False,
        task059_comparison=False,
    ), reader


@pytest.mark.parametrize("completed_failure", [False, True])
@pytest.mark.parametrize("interruption", ["timeout", "sigterm", "sigterm-in-observer"])
def test_real_case_timeout_preserves_prior_result_output_and_reaps_detached_child(
    tmp_path, monkeypatch, capsys, completed_failure, interruption
):
    prior = (
        {"exit": 1, "failures": 1}
        if completed_failure
        else {"result": "incomplete", "case": "antigravity-delivery", "phase": "primary-exit"}
    )
    args, reader = invocation(
        tmp_path,
        monkeypatch,
        "\n".join(
            [
                "report=Path(sys.argv[sys.argv.index('--report')+1])",
                "child=subprocess.Popen([sys.executable,'-c',"
                "\"import signal; print('ready',flush=True); signal.pause()\"],"
                "start_new_session=True,stdout=subprocess.PIPE)",
                "assert child.stdout.readline()==b'ready\\n'",
                "report.with_suffix('.pid').write_text(str(child.pid))",
                f"report.write_text({json.dumps(json.dumps(prior))})",
                "print('owned partial output',flush=True)",
                "os.write(int(sys.argv[sys.argv.index('--manifest')+1]),b'ready')",
                "signal.pause()",
            ]
        ),
        interrupt_on_wait=interruption == "sigterm",
    )
    if interruption == "sigterm-in-observer":

        def capture(self, arguments, *, timeout, progress):
            def observed(stage, pid, returncode):
                progress(stage, pid, returncode)
                if stage == "root-started":
                    os.kill(os.getpid(), signal.SIGTERM)

            return Processes.capture(self, arguments, timeout=timeout, progress=observed)

        monkeypatch.setattr(run_native.Processes, "capture", capture)
    old_handlers = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
    code = 124 if interruption == "timeout" else 128 + signal.SIGTERM
    try:
        assert run_native.bounded_case(args) == code
    finally:
        os.close(reader)
    report = json.loads(args.report.read_text())
    assert {key: report[key] for key in prior} == prior
    expected = {
        "exit": code,
        "error_type": "TimeoutExpired" if interruption == "timeout" else "NativeInterrupted",
        "captured_cleanup_complete": True,
    }
    if interruption == "timeout":
        expected["timeout_seconds"] = 0.05
    assert report["case_watchdog"] == expected
    assert args.report.stat().st_mode & 0o777 == 0o644
    assert not psutil.pid_exists(int(args.report.with_suffix(".pid").read_text()))
    if interruption == "timeout":
        assert "owned partial output" in capsys.readouterr().out
    assert {s: signal.getsignal(s) for s in old_handlers} == old_handlers


@pytest.mark.parametrize("code", [0, 7])
def test_real_completed_case_keeps_functional_exit_and_report(tmp_path, monkeypatch, code):
    args, reader = invocation(
        tmp_path,
        monkeypatch,
        "\n".join(
            [
                "report=Path(sys.argv[sys.argv.index('--report')+1])",
                f"report.write_text('{{\"exit\":{code}}}')",
                "os.write(int(sys.argv[sys.argv.index('--manifest')+1]),b'ready')",
                f"raise SystemExit({code})",
            ]
        ),
    )
    args.case_timeout = 30
    try:
        assert run_native.bounded_case(args) == code
    finally:
        os.close(reader)
    assert json.loads(args.report.read_text()) == {"exit": code}


def test_capture_error_before_spawn_reports_closed_incomplete_without_masking_error(
    tmp_path, monkeypatch, capsys
):
    def unavailable(*args, **kwargs):
        raise OSError("PRIVATE_CAPTURE_DATA")

    monkeypatch.setattr(run_native.Processes, "capture", unavailable)
    args = SimpleNamespace(
        suite="acceptance",
        client="antigravity",
        manifest=tmp_path / "manifest",
        report=tmp_path / "new/report.json",
        case_timeout=900,
        inside=False,
        isolation_only=False,
        linux_sudo=False,
        task059_comparison=False,
    )
    assert run_native.bounded_case(args) == 4
    report = json.loads(args.report.read_text())
    assert report == {
        "result": "incomplete",
        "client": "antigravity",
        "suite": "acceptance",
        "case_watchdog": {"exit": 4, "error_type": "OSError", "captured_cleanup_complete": True},
    }
    assert "PRIVATE" not in json.dumps(report) + capsys.readouterr().err
    assert args.report.stat().st_mode & 0o777 == 0o644


def test_real_pytest_stack_dump_is_diagnostic_and_released_test_still_passes(tmp_path, processes):
    test = tmp_path / "test_diagnostic.py"
    test.write_text("import os\ndef test_wait():\n    assert os.read(0,1)==b'r'\n")
    processes.workspace.environment.update(
        PYTHONFAULTHANDLER="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
    )
    child = processes.spawn(
        [
            sys.executable,
            "-m",
            "pytest",
            "-s",
            "-q",
            "-c",
            os.devnull,
            "-o",
            "faulthandler_timeout=0.1",
            str(test),
        ],
        stdin=subprocess.PIPE,
    )
    trace = []
    while True:
        line = child.stderr.readline()
        assert line, b"".join(trace)
        trace.append(line)
        if b"test_wait" in line:
            break
    assert any(b"Timeout" in line for line in trace) and child.poll() is None
    child.stdin.write(b"r")
    child.stdin.flush()
    output, _ = child.communicate(timeout=10)
    assert child.returncode == 0 and b"1 passed" in output
