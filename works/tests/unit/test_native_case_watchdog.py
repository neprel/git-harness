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
    captured = capsys.readouterr()
    assert captured.err.splitlines().count("native_watchdog_prior: accepted") == 1
    if interruption == "timeout":
        assert "owned partial output" in captured.out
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


@pytest.mark.parametrize(
    ("mode", "outcome"),
    [
        ("absent", "absent"),
        ("permission", "read-error"),
        ("malformed", "JSON-invalid"),
        ("invalid-type", "JSON-invalid"),
        ("overbound", "overbound"),
        ("foreign-client", "scope-rejected"),
        ("foreign-suite", "scope-rejected"),
        ("accepted", "accepted"),
        ("stderr-error", "accepted"),
    ],
)
def test_watchdog_prior_observation_is_closed_once_and_preserves_report_and_primary(
    tmp_path, monkeypatch, capsys, mode, outcome
):
    report = tmp_path / "PRIVATE-report.json"
    prior = {"exit": 1, "failures": 1, "private": "PRIVATE_VALUE"}
    contents = {
        "malformed": "PRIVATE_INVALID_JSON",
        "invalid-type": '["PRIVATE_VALUE"]',
        "foreign-client": '{"client":"PRIVATE_CLIENT"}',
        "foreign-suite": '{"suite":"PRIVATE_SUITE"}',
        "overbound": " " * (run_native.COMPLETED_REPORT_LIMIT + 1),
    }.get(mode, json.dumps(prior))
    if mode != "absent":
        report.write_text(contents)
    reads, stats = [], []
    original_read, original_stat, original_open = Path.read_text, Path.stat, Path.open

    class Reader:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.stream.close()

        def read(self, size):
            reads.append(size)
            if mode == "permission":
                raise PermissionError("PRIVATE_ERROR")
            return self.stream.read(size)

    def opened(path, *args, **kwargs):
        stream = original_open(path, *args, **kwargs)
        return Reader(stream) if path == report and args == ("rb",) else stream

    def stat(path, *args, **kwargs):
        if path == report:
            stats.append(path)
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", opened)
    monkeypatch.setattr(Path, "stat", stat)

    def capture(*args, **kwargs):
        raise subprocess.TimeoutExpired(["PRIVATE_COMMAND"], 900)

    monkeypatch.setattr(run_native.Processes, "capture", capture)
    stderr = sys.stderr
    writes = []
    if mode == "stderr-error":

        class FailedObservation:
            def write(self, value):
                if value.startswith("native_watchdog_prior:"):
                    writes.append(value)
                    raise OSError("PRIVATE_OBSERVER_ERROR")
                return stderr.write(value)

            def flush(self):
                stderr.flush()

        monkeypatch.setattr(sys, "stderr", FailedObservation())
    args = SimpleNamespace(
        suite="cycle",
        client="codex",
        manifest=None,
        report=report,
        case_timeout=900,
        inside=False,
        isolation_only=False,
        linux_sudo=False,
        task059_comparison=False,
    )
    assert run_native.bounded_case(args) == 124
    assert len(stats) == 1
    assert reads == (
        [] if mode in {"absent", "overbound"} else [run_native.COMPLETED_REPORT_LIMIT + 1]
    )
    value = json.loads(original_read(report))
    expected = (
        prior
        if outcome == "accepted"
        else {"result": "incomplete", "client": "codex", "suite": "cycle"}
    )
    assert value == {
        **expected,
        "case_watchdog": {
            "exit": 124,
            "error_type": "TimeoutExpired",
            "captured_cleanup_complete": True,
            "timeout_seconds": 900,
        },
    }
    captured = capsys.readouterr()
    observations = [
        line for line in captured.err.splitlines() if line.startswith("native_watchdog_prior:")
    ]
    if mode == "stderr-error":
        assert writes == ["native_watchdog_prior: accepted"] and observations == []
    else:
        assert observations == ["native_watchdog_prior: " + outcome]
    assert "PRIVATE" not in captured.out + captured.err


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


@pytest.mark.darwin_kernel
@pytest.mark.parametrize("mode", ["valid", "writer_error", "invalid_prior"])
def test_actual_darwin_watchdog_outer_inner_share_ci_relative_report(
    tmp_path, monkeypatch, capsys, mode
):
    """Real helper processes/policy; hold before isolation, never invoke a Native client."""
    import shutil
    import tempfile
    import textwrap
    import time

    assert sys.platform == "darwin"
    assert shutil.which("sandbox-exec", path="/usr/bin:/bin")
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setenv("PATH", str(Path(sys.executable).parent) + ":/usr/bin:/bin")
    reports = run_native.ROOT / "reports"
    reports.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="gh108-report-path-", dir=reports) as directory:
        absolute = Path(directory).resolve() / "cycle.json"
        relative = absolute.relative_to(run_native.ROOT)
        ready = absolute.with_suffix(".pid")
        driver = tmp_path / "controlled-runner.py"
        driver.write_text(
            textwrap.dedent("""
                import json,os,signal,sys
                from pathlib import Path
                sys.path.insert(0,SOURCE)
                from scripts import run_native as runner
                from git_harness import session
                runner.__file__=__file__
                report=Path(sys.argv[sys.argv.index('--report')+1]).resolve()
                write=runner.write_incomplete_report
                if MODE=='writer_error':
                    actual_text=Path.write_text
                    def text(path,*args,**kwargs):
                        if path.resolve()==report.with_name(report.name+'.incomplete.tmp'):
                            raise PermissionError('controlled progress write failure')
                        return actual_text(path,*args,**kwargs)
                    Path.write_text=text
                    actual_atomic=session.atomic_json
                    def atomic(path,*args,**kwargs):
                        if Path(path).resolve()==report:
                            raise PermissionError('controlled interruption write failure')
                        return actual_atomic(path,*args,**kwargs)
                    session.atomic_json=atomic
                def observed(path,case,phase,**kwargs):
                    assert Path(path).resolve()==report
                    write(path,case,phase,**kwargs)
                    if '--inside' in sys.argv and phase=='before-isolation':
                        report.with_suffix('.pid').write_text(str(os.getpid()))
                        signal.pause()
                runner.write_incomplete_report=observed
                raise SystemExit(runner.main())
            """)
            .replace("SOURCE", repr(str(run_native.ROOT)))
            .replace("MODE", repr(mode))
        )
        monkeypatch.setattr(run_native, "__file__", str(driver))
        manifest = tmp_path / "manifest.json"
        manifest.write_text(json.dumps({"clients": {"codex": {}}, "node": {}}))
        initial, inner = [], []
        final_read = [False]
        original_read, original_open = Path.read_text, Path.open

        def opened(path, *args, **kwargs):
            if (
                final_read[0]
                and path.resolve() == absolute
                and mode == "invalid_prior"
                and args == ("rb",)
            ):
                import io

                return io.BytesIO(
                    json.dumps(
                        {"client": "claude", "suite": "cycle", "case": "inner-runner"}
                    ).encode()
                )
            return original_open(path, *args, **kwargs)

        monkeypatch.setattr(Path, "open", opened)

        class Ready(Processes):
            def spawn(self, arguments, **kwargs):
                assert arguments[arguments.index("--report") + 1] == str(relative)
                process = super().spawn(arguments, **kwargs)
                deadline = time.monotonic() + 10
                while not ready.exists():
                    assert process.poll() is None, process.stderr.read() if process.stderr else ""
                    assert time.monotonic() < deadline
                    time.sleep(0.01)
                inner.append(psutil.Process(int(original_read(ready))))
                assert inner[0].pid != process.pid
                if mode == "writer_error":
                    assert not absolute.exists()
                else:
                    value = json.loads(original_read(absolute))
                    assert value == {
                        "result": "incomplete",
                        "case": "inner-runner",
                        "phase": "before-isolation",
                        "client": "codex",
                        "suite": "cycle",
                    }
                    initial.append(value)
                os.kill(os.getpid(), signal.SIGTERM)
                return process

            def capture(self, *args, **kwargs):
                try:
                    return super().capture(*args, **kwargs)
                except run_native.NativeInterrupted:
                    final_read[0] = True
                    raise

        monkeypatch.setattr(run_native, "Processes", Ready)
        args = SimpleNamespace(
            suite="cycle",
            client="codex",
            manifest=manifest,
            report=relative,
            case_timeout=900,
            inside=False,
            isolation_only=False,
            linux_sudo=False,
            task059_comparison=False,
        )
        previous = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
        assert run_native.bounded_case(args) == 143
        value = json.loads(original_read(absolute))
        assert value["case_watchdog"]["exit"] == 143
        assert value["case_watchdog"]["captured_cleanup_complete"] is True
        if mode == "valid":
            assert initial and value["phase"] == "before-isolation"
        else:
            assert "case" not in value and "phase" not in value
        assert {s: signal.getsignal(s) for s in previous} == previous
        assert inner and not inner[0].is_running()
        outcome = {
            "valid": "accepted",
            "writer_error": "absent",
            "invalid_prior": "scope-rejected",
        }[mode]
        observations = [
            line
            for line in capsys.readouterr().err.splitlines()
            if line.startswith("native_watchdog_prior:")
        ]
        assert observations == ["native_watchdog_prior: " + outcome]


@pytest.mark.parametrize(
    "mode", ["progress", "completed-small", "completed-diagnostics", "completed-interruption"]
)
def test_actual_own_report_producer_meets_watchdog_with_legal_aggregate(
    tmp_path, monkeypatch, capsys, mode
):
    """Actual report/exporters/summarizer; only pytest and held cleanup are controlled."""
    import textwrap

    body = (
        textwrap.dedent("""
        import ast,signal,traceback
        import xml.etree.ElementTree as ET
        from types import SimpleNamespace
        sys.path.insert(0,SOURCE)
        import pytest
        from scripts import run_native as runner
        from git_harness.diagnostics import run_with_diagnostics,warn_exception
        from git_harness.session import Target
        from tests.native.cycle_controller import export_diagnostics
        from tests.support.native_isolation import record_failure
        manifest=Path(sys.argv[sys.argv.index('--manifest')+1])
        report=Path(sys.argv[sys.argv.index('--report')+1])
        ready_fd=json.loads(manifest.read_text())['ready_fd']
        runner.sys=SimpleNamespace(**vars(sys));runner.sys.platform='darwin'
        runner.enable_loopback=lambda:None
        runner.verify_isolation=lambda:{}
        runner.tempfile.tempdir=str(report.parent)
        def held(*args):
            os.write(ready_fd,b'ready')
            while True:
                try:
                    signal.pause()
                except runner.NativeInterrupted:
                    if MODE=='completed-interruption':
                        raise  # Return through the actual existing interruption writer.
                    # Model an uncompleted postwrite cleanup through the existing
                    # TERM/one-second/KILL route; no runtime handler/grace changes.
                    pass
        def exercise(arguments):
            directory=Path(arguments[arguments.index('--basetemp')+1])
            case_root=directory/'controlled-case';case_root.mkdir()
            junit=Path(arguments[arguments.index('--junitxml')+1])
            suite=ET.Element('testsuite')
            for name in ('first','second','third'):
                case=ET.SubElement(suite,'testcase',name=name)
                if name=='third':
                    ET.SubElement(case,'failure',type='AssertionError').text='PRIVATE_PRIMARY'
            ET.ElementTree(suite).write(junit,encoding='utf-8')
            try:
                raise AssertionError('PRIVATE_PRIMARY')
            except AssertionError as error:
                facts=record_failure(case_root/'control','mcp-owned-windows',{
                    'error':type(error).__name__,'traceback':traceback.format_exc()})
            if MODE=='progress':
                runner.write_incomplete_report(report,'mcp-owned-windows','oracles',controller=facts)
                held()
            # Reuse the actual existing observation producer. These are controlled
            # report inputs, never an assertion that a Native case executed here.
            source=ast.parse((Path(SOURCE)/'tests/native/test_mcp_switch.py').read_text())
            observation=next(node for node in ast.walk(source)
                if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call)
                and isinstance(node.value.func,ast.Attribute)
                and node.value.func.attr=='write_text'
                and 'native-observation.json' in ast.unparse(node.value.func.value))
            exec(compile(ast.Module(body=[observation],type_ignores=[]),'observation-producer','exec'),
                {'tmp_path':case_root,'json':json})
            target=Target(case_root/'target/.harness/agent.json',case_root)
            def warnings():
                count=100 if MODE in {'completed-diagnostics','completed-interruption'} else 0
                for unused in range(count):
                    try:
                        raise ValueError('PRIVATE_DETAIL')
                    except ValueError as error:
                        warn_exception('warning: managed history checkpoint failed',error)
            run_with_diagnostics(target,warnings)
            out=case_root/'cycle-evidence/observations';out.mkdir(parents=True)
            export_diagnostics(SimpleNamespace(target=target,env={},report={'result':'failed'}),out)
            return 1
        pytest.main=exercise
        runner.retain_private_evidence=held
        raise SystemExit(runner.main())
    """)
        .replace("SOURCE", repr(str(run_native.ROOT)))
        .replace("MODE", repr(mode))
    )
    args, reader = invocation(tmp_path, monkeypatch, body)
    driver = Path(run_native.__file__)
    qualified_driver = driver.with_name("owned_case.py")
    driver.rename(qualified_driver)
    monkeypatch.setattr(run_native, "__file__", str(qualified_driver))
    ready_fd = int(str(args.manifest))
    args.manifest = tmp_path / "manifest.json"
    args.manifest.write_text(
        json.dumps(
            {
                "clients": {
                    name: {"version": "controlled", "executable": sys.executable}
                    for name in ("claude", "codex", "opencode", "pi", "antigravity")
                },
                "node": {"version": "controlled", "sha256": "0" * 64, "archive_sha256": "0" * 64},
                "ready_fd": ready_fd,
            }
        )
    )
    args.inside, args.client, args.suite = True, "codex", "cycle"
    before, children = [], []
    ready_processes = run_native.Processes

    class Observed(ready_processes):
        def spawn(self, arguments, **kwargs):
            process = super().spawn(arguments, **kwargs)
            children.append(process)
            before.append(args.report.read_bytes())
            return process

    monkeypatch.setattr(run_native, "Processes", Observed)
    previous = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
    try:
        assert run_native.bounded_case(args) == 124
    finally:
        os.close(reader)
    assert len(before) == len(children) == 1
    assert children[0].returncode == (
        128 + signal.SIGTERM if mode == "completed-interruption" else -signal.SIGKILL
    )
    assert not psutil.pid_exists(children[0].pid)
    assert {s: signal.getsignal(s) for s in previous} == previous
    produced = json.loads(before[0])
    final = json.loads(args.report.read_bytes())
    facts = final.pop("case_watchdog")
    assert facts == {
        "exit": 124,
        "error_type": "TimeoutExpired",
        "captured_cleanup_complete": True,
        "timeout_seconds": args.case_timeout,
    }
    if mode == "progress":
        assert produced["case"] == "mcp-owned-windows"
        assert produced["controller"]["error_type"] == "AssertionError"
        assert produced["controller"]["error_file"] == "owned_case.py"
    else:
        assert {k: produced[k] for k in ("tests", "failures", "errors", "skipped", "exit")} == {
            "tests": 3,
            "failures": 1,
            "errors": 0,
            "skipped": 0,
            "exit": 1,
        }
        assert produced["failure_facts"][0]["error_type"] == "AssertionError"
        assert produced["observations"][0]["case"] == "native-mcp-tmux"
        assert produced["observations"][0]["real_tool_results"] == [True, True]
        assert produced["diagnostics"]["status"] == "incomplete"
        assert produced["diagnostics"]["text_bytes"] <= 2 * 1024**2
    captured = capsys.readouterr()
    if mode in {"completed-diagnostics", "completed-interruption"}:
        assert len(before[0]) > run_native.FAILURE_REPORT_LIMIT
    else:
        assert len(before[0]) <= run_native.FAILURE_REPORT_LIMIT
    if mode == "completed-interruption":
        interruption = final.pop("outer_interruption")
        assert interruption["error_type"] == "NativeInterrupted"
        assert interruption["exit"] == 128 + signal.SIGTERM
        assert interruption["interrupted_signal"] == signal.SIGTERM
        assert interruption["error_scope"] == "inner_entrypoint"
    assert final == produced  # Counts/status/closed primary/observations/diagnostics all survive.
    assert "native_watchdog_prior: accepted" in captured.err
    assert "PRIVATE" not in captured.out + captured.err
    print(
        {
            "mode": mode,
            "own_report_bytes": len(before[0]),
            "json_value_bytes": {
                key: len(json.dumps(produced[key], indent=2).encode())
                for key in ("failure_facts", "observations", "diagnostics")
                if key in produced
            },
        }
    )


def complete_report():
    return {
        "tests": 3,
        "failures": 1,
        "errors": 0,
        "skipped": 0,
        "exit": 1,
        "client": "codex",
        "suite": "cycle",
        "platform": "controlled",
        "architecture": "controlled",
        "os_release": "",
        "pin": {"version": "controlled"},
        "node": {"version": "controlled", "sha256": "0" * 64, "archive_sha256": "0" * 64},
        "clients": {"codex": {"version": "controlled"}},
        "failure_facts": [
            {"case": "mcp-owned-windows", "error_type": "AssertionError", "frames": []}
        ],
        "observations": [{"case": "native-mcp-tmux", "result": "passed"}],
        "diagnostics": {"status": "missing"},
    }


def diagnostic_value(text):
    import hashlib

    raw = text.encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    return {
        "status": "incomplete",
        "bytes": len(raw),
        "sha256": digest,
        "text": text,
        "text_bytes": len(raw),
        "text_sha256": digest,
        "redacted": False,
    }


def encoded_value(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def fill_member(value, key, limit, character="x"):
    value[key] = ""
    remaining = limit - len(encoded_value(value))
    cost = len(encoded_value(character)) - 2
    value[key] = character * (remaining // cost) + "x" * (remaining % cost)
    assert len(encoded_value(value)) == limit


def test_completed_report_maximum_components_utf8_escaping_and_framing(tmp_path):
    report = complete_report()
    metadata = {
        key: value
        for key, value in report.items()
        if key not in {"failure_facts", "observations", "diagnostics", "case_watchdog"}
    }
    fill_member(metadata, "os_release", 16 * 1024, "Ω")
    report.update(metadata)
    fact = {"case": "", "error_type": "AssertionError", "frames": []}
    fill_member(fact, "case", 16 * 1024)
    observation = {"case": "", "result": "passed"}
    fill_member(observation, "case", 2048)
    report["failure_facts"] = [fact] * 11
    report["observations"] = [observation] * 11
    report["diagnostics"] = diagnostic_value("\0" * (2 * 1024**2))
    report["case_watchdog"] = {
        "exit": 124,
        "error_type": "TimeoutExpired",
        "captured_cleanup_complete": True,
        "timeout_seconds": 900,
    }
    raw = run_native.completed_report_bytes(report, "codex", "cycle")
    assert run_native.COMPLETED_REPORT_LIMIT == 12_819_546
    assert len(raw) <= run_native.COMPLETED_REPORT_LIMIT
    assert b"\xce\xa9" in raw and b"\\u03a9" not in raw and b"\\u0000" in raw
    assert raw.count(b"\n") == 1 and raw.endswith(b"\n")
    assert json.loads(raw) == report
    names = ("failure_facts", "observations", "diagnostics", "case_watchdog")
    assert (
        len(raw)
        == len(encoded_value(metadata))
        + sum(len(encoded_value(name)) + 2 + len(encoded_value(report[name])) for name in names)
        + 1
    )
    path = tmp_path / "report.json"
    run_native.write_completed_report(path, report, "codex", "cycle")
    assert path.read_bytes() == raw and not path.with_name(path.name + ".incomplete.tmp").exists()


@pytest.mark.parametrize(
    "change",
    [
        "metadata",
        "fact",
        "observation",
        "fact-count",
        "observation-count",
        "diagnostic",
        "diagnostic-hash",
        "foreign-client",
        "foreign-suite",
        "unknown",
        "progress",
        "counts-bool",
        "item-type",
        "watchdog",
        "interruption-type",
        "interruption-scope",
        "interruption-exit",
        "interruption-metadata",
        "nan",
    ],
)
def test_completed_report_contract_refuses_invalid_publication_and_prior(
    tmp_path, monkeypatch, capsys, change
):
    report = complete_report()
    if change == "metadata":
        metadata = {
            key: value
            for key, value in report.items()
            if key not in {"failure_facts", "observations", "diagnostics"}
        }
        fill_member(metadata, "os_release", 16 * 1024, "Ω")
        metadata["os_release"] += "x"
        report.update(metadata)
    elif change in {"fact", "observation"}:
        key, limit = ("failure_facts", 16 * 1024) if change == "fact" else ("observations", 2048)
        item = {"case": ""}
        fill_member(item, "case", limit)
        item["case"] += "x"
        report[key] = [item]
    elif change.endswith("-count"):
        key = "failure_facts" if change == "fact-count" else "observations"
        report[key] = [{}] * 12
    elif change == "diagnostic":
        report["diagnostics"] = diagnostic_value("x" * (2 * 1024**2 + 1))
    elif change == "diagnostic-hash":
        report["diagnostics"] = diagnostic_value("PRIVATE_DIAGNOSTIC")
        report["diagnostics"]["text_sha256"] = "0" * 64
    elif change == "foreign-client":
        report["client"] = "claude"
    elif change == "foreign-suite":
        report["suite"] = "acceptance"
    elif change == "unknown":
        report["PRIVATE_UNKNOWN"] = "PRIVATE_VALUE"
    elif change == "progress":
        report.update(result="incomplete", case="mcp-owned-windows", phase="oracles")
    elif change == "counts-bool":
        report["tests"] = True
    elif change == "item-type":
        report["failure_facts"] = ["PRIVATE_ITEM"]
    elif change == "watchdog":
        report["case_watchdog"] = {"exit": 124, "error_type": "PRIVATE BODY"}
    elif change.startswith("interruption-"):
        interruption = {
            "client": "codex",
            "suite": "cycle",
            "exit": 143,
            "platform": "darwin",
            "architecture": "controlled",
            "error_scope": "inner_entrypoint",
            "error_type": "NativeInterrupted",
            "interrupted_signal": 15,
        }
        report["outer_interruption"] = interruption
        if change == "interruption-type":
            report["outer_interruption"] = "PRIVATE_INVALID"
        elif change == "interruption-scope":
            interruption["suite"] = "PRIVATE_FOREIGN"
        elif change == "interruption-exit":
            interruption["exit"] = 0
        else:
            interruption["phase"] = "x" * (16 * 1024)
    else:
        report["node"] = {"invalid": float("nan")}
    path = tmp_path / "report.json"
    path.write_text("KEEP_PREVIOUS")
    with pytest.raises(ValueError):
        run_native.write_completed_report(path, report, "codex", "cycle")
    assert path.read_text() == "KEEP_PREVIOUS"
    assert not path.with_name(path.name + ".incomplete.tmp").exists()
    path.write_text(json.dumps(report))
    monkeypatch.setattr(
        run_native.Processes,
        "capture",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            subprocess.TimeoutExpired(["PRIVATE_COMMAND"], 900)
        ),
    )
    args = SimpleNamespace(
        suite="cycle",
        client="codex",
        manifest=None,
        report=path,
        case_timeout=900,
        inside=False,
        isolation_only=False,
        linux_sudo=False,
        task059_comparison=False,
    )
    assert run_native.bounded_case(args) == 124
    final = json.loads(path.read_text())
    assert final["case_watchdog"] == {
        "exit": 124,
        "error_type": "TimeoutExpired",
        "captured_cleanup_complete": True,
        "timeout_seconds": 900,
    }
    assert {key: value for key, value in final.items() if key != "case_watchdog"} == {
        "result": "incomplete",
        "client": "codex",
        "suite": "cycle",
    }
    captured = capsys.readouterr()
    assert "PRIVATE" not in captured.out + captured.err + json.dumps(final)


@pytest.mark.parametrize(
    "error",
    [
        OSError("PRIVATE_IO"),
        ValueError("PRIVATE_ENCODING"),
        RuntimeError("PRIVATE_OBSERVER"),
        "replace-error",
    ],
)
def test_watchdog_completed_publication_error_preserves_original_primary(
    tmp_path, monkeypatch, capsys, error
):
    path = tmp_path / "report.json"
    report = complete_report()
    run_native.write_completed_report(path, report, "codex", "cycle")
    before = path.read_bytes()

    def failed(*args, **kwargs):
        if error == "replace-error":
            raise OSError("PRIVATE_REPLACE")
        raise error

    if error == "replace-error":
        monkeypatch.setattr(Path, "replace", failed)
    else:
        monkeypatch.setattr(run_native, "write_completed_report", failed)
    monkeypatch.setattr(
        run_native.Processes,
        "capture",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            subprocess.TimeoutExpired(["PRIVATE_COMMAND"], 900)
        ),
    )
    args = SimpleNamespace(
        suite="cycle",
        client="codex",
        manifest=None,
        report=path,
        case_timeout=900,
        inside=False,
        isolation_only=False,
        linux_sudo=False,
        task059_comparison=False,
    )
    assert run_native.bounded_case(args) == 124
    assert path.read_bytes() == before
    captured = capsys.readouterr()
    assert "native_runner_report_unavailable" in captured.err
    assert "PRIVATE" not in captured.out + captured.err


def test_watchdog_raw_read_bound_handles_growth_after_stat_and_oversized_progress(
    tmp_path, monkeypatch, capsys
):
    path = tmp_path / "report.json"
    path.write_text("{}")
    original_open = Path.open
    reads = []

    class Growing:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def read(self, size):
            reads.append(size)
            return b"x" * size

    def opened(target, *args, **kwargs):
        if target == path and args == ("rb",):
            return Growing()
        return original_open(target, *args, **kwargs)

    monkeypatch.setattr(Path, "open", opened)
    monkeypatch.setattr(
        run_native.Processes,
        "capture",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            subprocess.TimeoutExpired(["PRIVATE_COMMAND"], 900)
        ),
    )
    args = SimpleNamespace(
        suite="cycle",
        client="codex",
        manifest=None,
        report=path,
        case_timeout=900,
        inside=False,
        isolation_only=False,
        linux_sudo=False,
        task059_comparison=False,
    )
    assert run_native.bounded_case(args) == 124
    assert reads == [run_native.COMPLETED_REPORT_LIMIT + 1]
    assert "native_watchdog_prior: overbound" in capsys.readouterr().err
    monkeypatch.setattr(Path, "open", original_open)
    progress = {
        "result": "incomplete",
        "client": "codex",
        "suite": "cycle",
        "case": "mcp-owned-windows",
        "phase": "oracles",
        "padding": "x" * 17000,
    }
    path.write_text(json.dumps(progress))
    assert run_native.bounded_case(args) == 124
    final = json.loads(path.read_text())
    assert final["case_watchdog"]["exit"] == 124 and "padding" not in final
    assert "native_watchdog_prior: overbound" in capsys.readouterr().err
