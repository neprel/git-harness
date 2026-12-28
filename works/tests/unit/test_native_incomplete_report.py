"""Recover only the last fixed observation, never a partial success."""

import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import report_ci, run_native


@pytest.mark.parametrize(
    "client,platform,suite,interrupted",
    [
        ("antigravity", "linux", "acceptance", True),
        ("antigravity", "darwin", "acceptance", False),
        ("antigravity", "darwin", "adapter", True),
        ("opencode", "linux", "acceptance", False),
        ("opencode", "darwin", "acceptance", True),
        ("codex", "linux", "cycle", True),
        ("codex", "darwin", "cycle", False),
    ],
)
def test_runner_seeds_before_pytest_and_final_report_replaces_stub(
    monkeypatch, tmp_path, capsys, client, platform, suite, interrupted
):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", platform)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(
        report_ci, "summarize", lambda path: dict(tests=2, failures=0, errors=0, skipped=0)
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "clients": {
                    client: {"version": "controlled", "executable": "/PRIVATE", "auth": "PRIVATE"}
                },
                "node": {
                    "version": "controlled",
                    "sha256": "controlled",
                    "archive_sha256": "controlled",
                },
            }
        )
    )
    path = tmp_path / "report.json"
    path.write_text('{"exit":0,"tests":999}')

    def exercise(arguments):
        initial = json.loads(path.read_text())
        assert initial == {
            "result": "incomplete",
            "case": "shared-cycle" if suite == "cycle" else client,
            "phase": "pytest",
        }
        index = arguments.index("--native-progress-report")
        assert Path(arguments[index + 1]) == path.resolve()
        run_native.write_incomplete_report(
            path,
            client + ("-checkpoint" if client == "antigravity" else "-family"),
            "seed-primary" if client == "antigravity" else "readiness",
        )
        if client == "opencode":
            run_native.write_incomplete_report(
                path,
                "opencode-family",
                "controller-return",
                controller={
                    "result": "passed",
                    "forced_tui": False,
                    "forced_server": False,
                    "tui_exit": 0,
                    "server_exit": 0,
                },
            )
        if client == "opencode":
            # The next case replaces even a passed family's final marker.
            run_native.write_incomplete_report(path, "opencode-send", "entry")
            assert json.loads(path.read_text())["case"] == "opencode-send"
        elif suite == "cycle":
            run_native.write_incomplete_report(
                path, "shared-cycle", "provider-close", counts={"phase_index": 1}
            )
            assert json.loads(path.read_text())["phase"] == "provider-close"
        if interrupted:
            raise KeyboardInterrupt("controlled interruption, no Native")
        return 0

    monkeypatch.setattr(pytest, "main", exercise)
    arguments = [
        "--inside",
        "--client",
        client,
        "--suite",
        suite,
        "--manifest",
        str(manifest),
        "--report",
        str(path),
    ]
    if interrupted:
        with pytest.raises(KeyboardInterrupt):
            run_native.main(arguments)
        assert json.loads(path.read_text())["result"] == "incomplete"
        assert (
            not {"tests", "exit", "failures", "errors", "skipped"}
            & json.loads(path.read_text()).keys()
        )
    else:
        assert run_native.main(arguments) == 0
        final = json.loads(path.read_text())
        assert final["tests"] == 2 and final["exit"] == 0
        assert not {"result", "phase", "case", "launch", "controller"} & final.keys()

    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    start = next(line["native_case_start"] for line in lines if "native_case_start" in line)
    assert start["client"] == client and start["suite"] == suite
    assert start["clients"][client] == {"version": "controlled"}
    assert start["node"]["version"] == "controlled"
    assert "PRIVATE" not in json.dumps(start)


@pytest.mark.parametrize(
    "case,phase", [("antigravity-checkpoint", "seed-primary"), ("opencode-family", "readiness")]
)
def test_actual_ordinary_process_interruption_retains_last_complete_json(tmp_path, case, phase):
    path = tmp_path / "report.json"
    source = (
        "import sys;sys.path.insert(0,sys.argv[1]);"
        "from scripts.run_native import write_incomplete_report;"
        "write_incomplete_report(sys.argv[2],sys.argv[3],sys.argv[4]);"
        "print('recorded',flush=True);sys.stdin.read()"
    )
    child = subprocess.Popen(
        [sys.executable, "-I", "-B", "-c", source, str(run_native.ROOT), str(path), case, phase],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        assert child.stdout.readline() == b"recorded\n"
        child.terminate()
        child.communicate()
        value = json.loads(path.read_text())
        assert value == {"result": "incomplete", "case": case, "phase": phase}
        assert child.returncode != 0 and "exit" not in value and "tests" not in value
    finally:
        if child.poll() is None:
            child.kill()
            child.communicate()


def test_fixed_schema_bounded_replacement_privacy_and_unwritable_path(tmp_path):
    path = tmp_path / "report.json"
    for _ in range(100):
        run_native.write_incomplete_report(path, "opencode-family", "exit")
    assert len(path.read_bytes()) < 160
    before = path.read_bytes()
    for case, phase in [
        ("PRIVATE", "exit"),
        ("opencode-family", "PRIVATE"),
        ([], {}),
        ("opencode-private", "readiness"),
    ]:
        run_native.write_incomplete_report(path, case, phase)
        assert path.read_bytes() == before
    run_native.write_incomplete_report(path / "not-a-directory", "opencode", "pytest")
    assert path.read_bytes() == before
    assert not list(tmp_path.glob("*.tmp"))


@pytest.mark.parametrize("branch", ["normal", "failed", "forced_tui", "forced_server"])
def test_actual_family_final_marker_retains_only_closed_existing_cleanup_facts(tmp_path, branch):
    source = run_native.ROOT / "tests/native/opencode/family_controller.py"
    tree = ast.parse(source.read_text())
    marker = next(
        node
        for node in tree.body
        if isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "write_incomplete_report"
    )
    report = {
        "result": "passed" if branch == "normal" else "failed",
        "forced_tui": branch == "forced_tui",
        "forced_server": branch == "forced_server",
        "tui_exit": -15 if branch == "forced_tui" else 0,
        "server_exit": 7 if branch == "forced_server" else 0,
        "error": "PRIVATE_PATH_TRANSCRIPT",
        "tui_pid": 12345,
    }
    path = tmp_path / "report.json"
    exec(
        compile(ast.Module(body=[marker], type_ignores=[]), str(source), "exec"),
        {
            "write_incomplete_report": run_native.write_incomplete_report,
            "progress_report": path,
            "report": report,
        },
    )
    value = json.loads(path.read_text())
    assert value == {
        "result": "incomplete",
        "case": "opencode-family",
        "phase": "controller-return",
        "controller": {
            key: report[key]
            for key in ("result", "forced_tui", "forced_server", "tui_exit", "server_exit")
        },
    }
    assert not {"tests", "exit", "failures", "errors", "skipped"} & value.keys()
    assert "PRIVATE" not in path.read_text() and "12345" not in path.read_text()
    assert len(path.read_bytes()) < 350


@pytest.mark.parametrize(
    "report,expected",
    [
        (
            {
                "result": "PRIVATE",
                "forced_tui": True,
                "forced_server": False,
                "tui_exit": -255,
                "server_exit": 255,
            },
            {
                "result": None,
                "forced_tui": True,
                "forced_server": False,
                "tui_exit": -255,
                "server_exit": 255,
            },
        ),
        (
            {
                "result": False,
                "forced_tui": 0,
                "forced_server": 1,
                "tui_exit": -256,
                "server_exit": 256,
            },
            None,
        ),
        (
            {
                "result": [],
                "forced_tui": "PRIVATE",
                "forced_server": {},
                "tui_exit": True,
                "server_exit": False,
            },
            None,
        ),
        (
            {
                "result": {},
                "forced_tui": [],
                "forced_server": None,
                "tui_exit": 0.0,
                "server_exit": "PRIVATE",
            },
            None,
        ),
    ],
)
def test_family_cleanup_projection_typed_unknowns_and_signed_bounds(tmp_path, report, expected):
    path = tmp_path / "report.json"
    run_native.write_incomplete_report(
        path, "opencode-family", "controller-return", controller=report
    )
    facts = json.loads(path.read_text())["controller"]
    assert facts == (expected if expected is not None else dict.fromkeys(report))
    if expected is not None:
        assert facts["forced_tui"] is True and facts["forced_server"] is False
        assert type(facts["tui_exit"]) is int and type(facts["server_exit"]) is int
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize(
    "case,phase",
    [
        ("opencode-family", "cleanup"),
        ("opencode", "pytest"),
        ("antigravity-checkpoint", "configure-primary"),
    ],
)
def test_cleanup_facts_are_confined_to_existing_family_final_marker(tmp_path, case, phase):
    path = tmp_path / "report.json"
    run_native.write_incomplete_report(path, case, phase, controller={"result": "passed"})
    assert json.loads(path.read_text()) == {"result": "incomplete", "case": case, "phase": phase}


@pytest.mark.parametrize("controller", [{}, [], "PRIVATE", False, 6])
def test_missing_or_malformed_family_controller_does_not_fabricate_cleanup(tmp_path, controller):
    path = tmp_path / "report.json"
    run_native.write_incomplete_report(
        path, "opencode-family", "controller-return", controller=controller
    )
    assert json.loads(path.read_text())["controller"] == dict.fromkeys(
        ["result", "forced_tui", "forced_server", "tui_exit", "server_exit"]
    )
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize(
    "counts",
    [
        None,
        [],
        True,
        "PRIVATE",
        {"phase_index": True, "private": "PRIVATE"},
        {"phase_index": -1, "main_requests": 6},
        {"phase_index": 0.0},
    ],
)
def test_bad_optional_counts_still_replace_phase_without_exposing_data(tmp_path, counts):
    path = tmp_path / "report.json"
    run_native.write_incomplete_report(path, "opencode-family", "controller-return")
    run_native.write_incomplete_report(path, "shared-cycle", "cleanup-view", counts=counts)
    assert json.loads(path.read_text()) == {
        "result": "incomplete",
        "case": "shared-cycle",
        "phase": "cleanup-view",
    }


def test_progress_counts_are_closed_and_final_cleanup_replaces_prior_case(tmp_path):
    path = tmp_path / "report.json"
    run_native.write_incomplete_report(path, "opencode-send", "retirement")
    run_native.write_incomplete_report(
        path,
        "shared-cycle",
        "provider-close",
        counts={
            "phase_index": 5,
            "completed_phases": 6,
            "main_requests": 5,
            "auxiliary_requests": 6,
            "provider_rejections": 9,
            "private": "PRIVATE",
        },
    )
    v = json.loads(path.read_text())
    assert v["case"] == "shared-cycle" and v["phase"] == "provider-close"
    assert v["counts"] == dict(
        phase_index=5,
        completed_phases=6,
        main_requests=5,
        auxiliary_requests=6,
        provider_rejections=9,
    )
    assert "PRIVATE" not in path.read_text()


def test_cycle_missing_optional_count_state_still_writes_milestone(tmp_path):
    from tests.native.cycle_controller import Cycle

    case = object.__new__(Cycle)
    case.progress_report = tmp_path / "report.json"
    case.server = object()
    case.report = {}
    case.progress("cleanup-view")
    assert json.loads(case.progress_report.read_text()) == {
        "result": "incomplete",
        "case": "shared-cycle",
        "phase": "cleanup-view",
    }
    # No reporting option means no access to optional state at all.
    del case.progress_report
    case.progress("cleanup-export")


@pytest.mark.parametrize(
    "client,suite",
    [
        ("codex", "acceptance"),
        ("claude", "acceptance"),
        ("opencode", "acceptance"),
        ("pi", "acceptance"),
        ("antigravity", "acceptance"),
        ("codex", "cycle"),
    ],
)
def test_outer_client_entry_is_durable_before_confinement_and_capture(
    monkeypatch, tmp_path, client, suite
):
    from types import SimpleNamespace

    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    path = tmp_path / "report.json"
    observed = []

    def inspect(phase):
        value = json.loads(path.read_text())
        assert value == {
            "result": "incomplete",
            "case": "outer-runner",
            "phase": phase,
            "client": client,
            "suite": suite,
        }
        assert not {"exit", "tests", "failures", "errors", "skipped"} & value.keys()
        observed.append(phase)

    def which(name):
        inspect("entry")
        return None

    def confinement(*args, **kwargs):
        inspect("before-confinement")
        return ["not-executed"]

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, argv, *, timeout=None):
            inspect("before-capture")
            assert timeout is None
            # Stand in for the already existing inner result writer.
            path.write_text(json.dumps({"client": client, "suite": suite, "exit": 0, "tests": 1}))
            return SimpleNamespace(stdout=b"", stderr=b"", returncode=0)

    monkeypatch.setattr(run_native.shutil, "which", which)
    monkeypatch.setattr(run_native, "confinement_command", confinement)
    monkeypatch.setattr(run_native, "Processes", Processes)
    assert (
        run_native.main(
            [
                "--client",
                client,
                "--suite",
                suite,
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(path),
            ]
        )
        == 0
    )
    assert observed[-2:] == ["before-confinement", "before-capture"]
    assert json.loads(path.read_text())["tests"] == 1


def test_outer_entry_survives_signal_before_any_child_launch(monkeypatch, tmp_path):
    import signal

    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    path = tmp_path / "report.json"
    previous = {value: signal.getsignal(value) for value in (signal.SIGINT, signal.SIGTERM)}

    def interrupted_lookup(name):
        assert json.loads(path.read_text())["phase"] == "entry"
        signal.getsignal(signal.SIGTERM)(signal.SIGTERM, None)

    monkeypatch.setattr(run_native.shutil, "which", interrupted_lookup)
    assert (
        run_native.main(
            [
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(path),
            ]
        )
        == 143
    )
    value = json.loads(path.read_text())
    assert value["phase"] == "entry" and value["interrupted_signal"] == signal.SIGTERM
    assert value["error_type"] == "NativeInterrupted" and "progress" not in value
    assert not {"tests", "failures", "errors", "skipped"} & value.keys()
    assert {value: signal.getsignal(value) for value in previous} == previous


def test_outer_progress_metadata_rejects_unknown_values_without_replacing_state(tmp_path):
    path = tmp_path / "report.json"
    run_native.write_incomplete_report(
        path, "outer-runner", "entry", client="codex", suite="acceptance"
    )
    original = path.read_bytes()
    for client, suite in [
        ("PRIVATE", "acceptance"),
        ([], "cycle"),
        ("codex", "PRIVATE"),
        ("pi", {}),
    ]:
        run_native.write_incomplete_report(
            path, "outer-runner", "entry", client=client, suite=suite
        )
        assert path.read_bytes() == original
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize("stop_at", ["entry", "before-isolation", "before-pytest"])
def test_inside_entry_receipt_precedes_isolation_and_pytest_without_native(
    monkeypatch, tmp_path, stop_at
):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    path = tmp_path / "report.json"
    observed = []

    def stage(phase):
        value = json.loads(path.read_text())
        assert value == {
            "result": "incomplete",
            "case": "inner-runner",
            "phase": phase,
            "client": "codex",
            "suite": "acceptance",
        }
        observed.append(phase)
        if phase == stop_at:
            raise KeyboardInterrupt("controlled incomplete boundary")

    monkeypatch.setattr(run_native, "enable_loopback", lambda: stage("entry"))

    def isolation():
        stage("before-isolation")
        return {}

    monkeypatch.setattr(run_native, "verify_isolation", isolation)
    monkeypatch.setattr(pytest, "main", lambda args: stage("before-pytest"))
    with pytest.raises(KeyboardInterrupt):
        run_native.main(
            [
                "--inside",
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(path),
            ]
        )
    assert observed[-1] == stop_at
    assert "exit" not in json.loads(path.read_text())


@pytest.mark.parametrize(
    "inner_phase", ["entry", "before-isolation", "before-pytest", "PRIVATE", []]
)
def test_outer_failure_preserves_only_valid_inner_entry_receipt(monkeypatch, tmp_path, inner_phase):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "confinement_command", lambda *a, **k: ["unexecuted"])
    path = tmp_path / "report.json"

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, argv, *, timeout=None):
            path.write_text(
                json.dumps(
                    {
                        "result": "incomplete",
                        "case": "inner-runner",
                        "phase": inner_phase,
                        "client": "codex",
                        "suite": "acceptance",
                        "private": "SECRET",
                    }
                )
            )
            raise OSError("controlled capture failure")

    monkeypatch.setattr(run_native, "Processes", Processes)
    assert (
        run_native.main(
            [
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(path),
            ]
        )
        == 4
    )
    value = json.loads(path.read_text())
    assert value["phase"] == "before-capture" and value["error_type"] == "OSError"
    if type(inner_phase) is str and inner_phase != "PRIVATE":
        assert value["inner_progress"] == {
            "result": "incomplete",
            "case": "inner-runner",
            "phase": inner_phase,
            "client": "codex",
            "suite": "acceptance",
        }
    else:
        assert "inner_progress" not in value
    assert "SECRET" not in path.read_text() and "PRIVATE" not in path.read_text()


def test_real_pytest_codex_case_publishes_current_wait_without_outer_recovery(
    tmp_path, processes, workspace
):
    """Actual collection/hooks/body, with owned Python replacing every Native action."""
    import textwrap

    report = tmp_path / "public.json"
    test = tmp_path / "test_codex.py"
    test.write_text(
        textwrap.dedent(f"""
        import json,os,sys,subprocess
        from pathlib import Path
        from tests.support.codex_progress import checkpoint
        REPORT=Path({str(report)!r})
        def test_owned_core_composition(monkeypatch,tmp_path):
            assert json.loads(REPORT.read_text())==dict(
                result='incomplete',case='codex-managed',phase='call')
            out=tmp_path/'codex-evidence';out.mkdir()
            monkeypatch.setenv('GIT_HARNESS_NATIVE_PROGRESS_REPORT',str(REPORT))
            checkpoint(out,'capsule','controller_wait')
            assert json.loads(REPORT.read_text())['phase']=='capsule-controller_wait'
            code="import sys;sys.path.insert(0,"+repr({str(run_native.ROOT)!r})+");"
            code+="from scripts import run_native;sys.platform='darwin';"
            code+="from pathlib import Path;from tests.support.codex_progress import checkpoint;"
            code+="checkpoint(Path(sys.argv[1]),'controller','wait',report="
            code+="{{'views':[],'commands':[1],'private':'SECRET'}})"
            result=subprocess.run([sys.executable,'-I','-c',code,str(out)])
            assert result.returncode==0
            value=json.loads(REPORT.read_text())
            assert value['phase']=='controller-wait'
            assert value['controller']['counts']=={{'views':0,'commands':1}}
            assert 'SECRET' not in REPORT.read_text()
        def test_ordinary_shared_daemon_gate(monkeypatch,tmp_path):
            assert json.loads(REPORT.read_text())==dict(
                result='incomplete',case='codex-ordinary',phase='call')
            out=tmp_path/'codex-ordinary-evidence';out.mkdir()
            monkeypatch.setenv('GIT_HARNESS_NATIVE_PROGRESS_REPORT',str(REPORT))
            checkpoint(out,'controller','wait')
            assert json.loads(REPORT.read_text())==dict(
                result='incomplete',case='codex-ordinary',phase='controller-wait')
    """)
    )
    driver = tmp_path / "driver.py"
    driver.write_text(
        textwrap.dedent(f"""
        import sys,json
        sys.path.insert(0,{str(run_native.ROOT)!r})
        import pytest
        from scripts import run_native
        sys.platform='darwin'
        class Observer:
            @pytest.hookimpl(trylast=True)
            def pytest_sessionstart(self,session):
                value=json.loads(__import__('pathlib').Path({str(report)!r}).read_text())
                assert value['phase']=='entry'
            @pytest.hookimpl(trylast=True)
            def pytest_collection_finish(self,session):
                value=json.loads(__import__('pathlib').Path({str(report)!r}).read_text())
                assert value['phase']=='collected'
        result=pytest.main(['-p','tests.conftest','-o','addopts=','--native-client','codex',
            '--native-progress-report',{str(report)!r},
            '--basetemp',{str(tmp_path / "child-temp")!r},
            {str(test)!r},'-q'],plugins=[Observer()])
        assert result==0
        value=json.loads(__import__('pathlib').Path({str(report)!r}).read_text())
        assert value==dict(result='incomplete',case='codex-ordinary',phase='teardown')
    """)
    )
    workspace.work = run_native.ROOT
    result = processes.capture([sys.executable, "-I", str(driver)])
    assert result.returncode == 0, "\n".join(
        output.decode("utf-8", errors="replace") for output in (result.stdout, result.stderr)
    )
    assert json.loads(report.read_text())["phase"] == "teardown"


@pytest.mark.parametrize("platform", ["linux", "darwin"])
@pytest.mark.parametrize("stop_case", ["claude-channels", "claude-imported"])
def test_real_claude_pytest_cases_publish_blocked_body_without_outer_recovery(
    tmp_path, processes, workspace, platform, stop_case
):
    """Owned Python pauses in each actual pytest body; no Native code executes."""
    import textwrap

    report = tmp_path / "public.json"
    report.write_text('{"controller":{"PRIVATE":"SECRET"},"counts":{"phase_index":5}}')
    test = tmp_path / "test_claude.py"
    cases = {
        "test_owned_core_ordinary": "claude-ordinary",
        "test_channels_existing_tui": "claude-channels",
        "test_imported_core_context": "claude-imported",
    }
    test.write_text(
        textwrap.dedent(f"""
        import json,sys
        from pathlib import Path
        from types import SimpleNamespace
        from tests.native.claude.channel_controller import Scenario
        REPORT=Path({str(report)!r})
        def body(case):
            assert json.loads(REPORT.read_text())==dict(
                result='incomplete',case=case,phase='call')
            def observed():
                print('CLAUDE_CASE:'+case,file=sys.__stdout__,flush=True)
                assert sys.__stdin__.readline()=='continue\\n'
                return True
            if case=='claude-channels':
                scenario=Scenario(REPORT.parent/'controller','never-executed',progress_report=REPORT)
                scenario.view=SimpleNamespace(status=None,pump=lambda:None)
                scenario.report['failure_observation']=dict(
                    cli_check_available='true',cli_check_status='unknown',selection_observed=True,
                    cli_actual_exit=0,PRIVATE='SECRET')
                scenario.wait(observed)
                facts=json.loads(REPORT.read_text())['controller']['observation']
                assert 'wait_call_line' not in facts
            else:
                assert observed()
        """)
        + "".join(f"def {name}():\n    body({case!r})\n" for name, case in cases.items())
    )
    driver = tmp_path / "driver.py"
    driver.write_text(
        textwrap.dedent(f"""
        import sys,json
        from pathlib import Path
        sys.path.insert(0,{str(run_native.ROOT)!r})
        import pytest
        from scripts import run_native
        from tests.native.claude.channel_controller import Scenario
        sys.platform={platform!r}
        class Observer:
            @pytest.hookimpl(trylast=True)
            def pytest_sessionstart(self,session):
                assert json.loads(Path({str(report)!r}).read_text())==dict(
                    result='incomplete',case='claude',phase='entry')
            @pytest.hookimpl(trylast=True)
            def pytest_collection_finish(self,session):
                assert json.loads(Path({str(report)!r}).read_text())==dict(
                    result='incomplete',case='claude',phase='collected')
        raise SystemExit(pytest.main(['-p','tests.conftest','-o','addopts=',
            '--capture=sys','--native-client','claude','--native-progress-report',{str(report)!r},
            '--basetemp',{str(tmp_path / "child-temp")!r},{str(test)!r},'-q'],
            plugins=[Observer()]))
    """)
    )
    workspace.work = run_native.ROOT
    child = processes.spawn([sys.executable, "-I", str(driver)], stdin=subprocess.PIPE)
    captured = bytearray()
    try:
        for case in cases.values():
            while True:
                line = child.stdout.readline()
                captured.extend(line)
                assert line, (captured + child.stderr.read()).decode("utf-8", "replace")
                if b"CLAUDE_CASE:" in line:
                    assert line.split(b"CLAUDE_CASE:", 1)[1].strip().decode() == case
                    break
            value = json.loads(report.read_text())
            assert {k: value[k] for k in ("result", "case", "phase")} == dict(
                result="incomplete", case=case, phase="call"
            )
            if case == "claude-channels":
                facts = value["controller"]["observation"]
                assert type(facts.pop("wait_call_line")) is int
                assert facts == dict(
                    cli_check_available="true",
                    cli_check_status="unknown",
                    selection_observed=True,
                    cli_actual_exit=0,
                )
            else:
                assert set(value) == {"result", "case", "phase"}
            if case == stop_case:
                before_cancel = report.read_bytes()
                break
            child.stdin.write(b"continue\n")
            child.stdin.flush()
        child.terminate()
        child.communicate()
        assert child.returncode != 0 and report.read_bytes() == before_cancel
        assert "SECRET" not in report.read_text()
    finally:
        if child.poll() is None:
            child.kill()
            child.communicate()


def test_channels_wait_projection_lifetime_and_private_data_refusal(tmp_path):
    from tests.native.claude.failure_projection import closed_channel_wait

    path = tmp_path / "public.json"
    raw = {
        "result": "failed",
        "error_type": "RuntimeError",
        "error_line": 99,
        "error": "SECRET /private/history",
        "counts": {"private": "SECRET"},
        "failure_observation": {
            "wait_call_line": 123,
            "cli_check_available": "true",
            "cli_check_status": "unknown",
            "cli_actual_exit": 0,
            "selection_observed": True,
            "controller_dev_step_done": True,
            "onboard_mcp_visible": False,
            "PRIVATE": "SECRET",
            "frame": "SECRET",
            "selection_error_at_call": 500,
            "channel_failure_type": True,
        },
    }
    expected = {
        "result": "failed",
        "error_type": "RuntimeError",
        "error_line": 99,
        "observation": {
            "wait_call_line": 123,
            "cli_check_available": "true",
            "cli_check_status": "unknown",
            "cli_actual_exit": 0,
            "selection_observed": True,
            "controller_dev_step_done": True,
            "onboard_mcp_visible": False,
        },
    }
    assert closed_channel_wait(raw) == expected
    assert closed_channel_wait(expected) == expected
    for malformed in (None, [], {"result": [], "error_type": [], "failure_observation": []}):
        assert closed_channel_wait(malformed) == {}
    run_native.write_incomplete_report(path, "claude-channels", "call", controller=raw)
    assert json.loads(path.read_text())["controller"] == expected
    run_native.write_incomplete_report(path, "claude-channels", "teardown")
    assert json.loads(path.read_text())["controller"] == expected
    run_native.write_incomplete_report(path, "claude-channels", "setup")
    assert "controller" not in json.loads(path.read_text())
    run_native.write_incomplete_report(path, "claude-channels", "call", controller=raw)
    run_native.write_incomplete_report(path, "claude-imported", "call")
    run_native.write_incomplete_report(path, "claude-channels", "teardown")
    assert "controller" not in json.loads(path.read_text())
    run_native.write_incomplete_report(path, "claude-channels", "call", controller=raw)
    run_native.write_incomplete_report(path, "claude-channels", "call")
    assert "controller" not in json.loads(path.read_text())
    assert "SECRET" not in path.read_text()


@pytest.mark.parametrize(
    "platform,client,exit_code",
    [
        ("linux", "codex", 0),
        ("darwin", "codex", 1),
        ("linux", "claude", 1),
        ("darwin", "claude", 0),
    ],
)
def test_progress_forwarding_preserves_completed_primary_result(
    monkeypatch, tmp_path, platform, client, exit_code
):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", platform)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(
        report_ci, "summarize", lambda path: dict(tests=2, failures=exit_code, errors=0, skipped=0)
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "clients": {client: {"version": "controlled"}},
                "node": {
                    "version": "controlled",
                    "sha256": "controlled",
                    "archive_sha256": "controlled",
                },
            }
        )
    )
    path = tmp_path / "report.json"

    def exercise(arguments):
        assert Path(arguments[arguments.index("--native-progress-report") + 1]) == path
        run_native.write_incomplete_report(
            path, client + "-ordinary", "call", controller={"PRIVATE": "SECRET"}
        )
        value = json.loads(path.read_text())
        assert value["phase"] == "call" and "SECRET" not in path.read_text()
        return exit_code

    monkeypatch.setattr(pytest, "main", exercise)
    assert (
        run_native.main(
            [
                "--inside",
                "--client",
                client,
                "--suite",
                "acceptance",
                "--manifest",
                str(manifest),
                "--report",
                str(path),
            ]
        )
        == exit_code
    )
    value = json.loads(path.read_text())
    assert value["exit"] == exit_code and value["tests"] == 2 and value["failures"] == exit_code
    assert value.get("result") != "incomplete"


@pytest.mark.parametrize(
    "interruption,case,phase,metadata",
    [
        (None, "claude", "entry", {}),
        (2, "claude", "collected", {}),
        (15, "claude-ordinary", "setup", {}),
        (None, "claude-channels", "call", {}),
        (2, "claude-imported", "teardown", {}),
        (15, "claude-channels", "controller-wait", {}),
        (None, "claude-ordinary", "call", {"client": "codex"}),
        (2, "claude-ordinary", "call", {"suite": "cycle"}),
        (15, "codex", "entry", {}),
        (None, "codex", "collected", {}),
        (2, "codex-managed", "setup", {}),
        (15, "codex-managed", "call", {}),
        (None, "codex-managed", "teardown", {}),
        (2, "codex-managed", "capsule-controller_wait", {}),
        (15, "codex-ordinary", "controller-wait", {}),
        (None, "codex-ordinary", "PRIVATE", {}),
        (2, "codex", "controller-wait", {}),
        (15, "codex-managed", "call", {"client": "claude"}),
        (None, "codex-managed", "call", {"suite": "cycle"}),
    ],
)
def test_outer_failure_keeps_current_pytest_progress(
    monkeypatch, tmp_path, interruption, case, phase, metadata
):
    client = case.split("-", 1)[0]
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "confinement_command", lambda *a, **k: ["unexecuted"])
    path = tmp_path / "report.json"

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, argv, *, timeout=None):
            path.write_text(
                json.dumps(
                    dict(
                        result="incomplete",
                        case=case,
                        phase=phase,
                        controller=(
                            {
                                "failure_observation": {
                                    "wait_call_line": 321,
                                    "cli_check_available": "true",
                                    "cli_check_status": "unknown",
                                    "PRIVATE": "SECRET",
                                },
                                "result": "failed",
                                "error_type": "RuntimeError",
                                "error_line": 543,
                            }
                            if case == "claude-channels"
                            else {"counts": {"commands": 2}, "PRIVATE": "SECRET"}
                        ),
                        private="SECRET",
                        **metadata,
                    )
                )
            )
            if interruption is not None:
                raise run_native.NativeInterrupted(interruption)
            raise OSError("controlled outer failure")

    monkeypatch.setattr(run_native, "Processes", Processes)
    expected = 4 if interruption is None else 128 + interruption
    assert (
        run_native.main(
            [
                "--client",
                client,
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(path),
            ]
        )
        == expected
    )
    value = json.loads(path.read_text())
    assert value["exit"] == expected and value["phase"] == "before-capture"
    if metadata or phase not in run_native.progress_phases(case):
        assert "inner_progress" not in value
    else:
        progress = value["inner_progress"]
        assert {k: progress[k] for k in ("result", "case", "phase")} == dict(
            result="incomplete", case=case, phase=phase
        )
        if case in {"codex-managed", "codex-ordinary"}:
            assert progress["controller"] == {"counts": {"commands": 2}}
        elif case == "claude-channels":
            assert progress["controller"] == dict(
                result="failed",
                error_type="RuntimeError",
                error_line=543,
                observation=dict(
                    wait_call_line=321, cli_check_available="true", cli_check_status="unknown"
                ),
            )
        else:
            assert set(progress) == {"result", "case", "phase"}
    assert "SECRET" not in path.read_text()


@pytest.mark.parametrize("change", [None, "version", "digest", "private-platform"])
def test_incomplete_codex_manifest_identity_is_closed(tmp_path, change):
    record = dict(
        version="0.179.0",
        sha256="a" * 64,
        lock_sha256="b" * 64,
        platform="darwin",
        architecture="x86_64",
        executable="/PRIVATE",
        source="/PRIVATE",
    )
    if change == "version":
        record["version"] = "PRIVATE"
    if change == "digest":
        record["sha256"] = "PRIVATE"
    if change == "private-platform":
        record["platform"] = "PRIVATE"
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"clients": {"codex": record}}))
    path = tmp_path / "public.json"
    run_native.write_incomplete_report(path, "codex-ordinary", "call", manifest=manifest)
    value = json.loads(path.read_text())
    if change in {"version", "digest"}:
        assert "pin" not in value
    else:
        pin = value["pin"]
        assert pin["version"] == "0.179.0" and pin["sha256"] == "a" * 64
        assert pin["lock_sha256"] == "b" * 64 and pin["architecture"] == "x86_64"
        assert ("platform" in pin) == (change != "private-platform")
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize("case", ["antigravity-checkpoint", "antigravity-delivery"])
@pytest.mark.parametrize("result,code", [("passed", 0), ("failed", 1), ("failed", -15)])
def test_antigravity_capture_keeps_reported_result_separate_from_observed_exit(
    tmp_path, result, code, case
):
    path = tmp_path / "public.json"
    run_native.write_incomplete_report(
        path,
        case,
        "capture-root-exited",
        controller={"result": result, "root_pid": 123, "root_exit": code, "payload": "PRIVATE"},
    )
    value = json.loads(path.read_text())
    assert value["result"] == "incomplete"
    assert value["controller"] == {"result": result, "root_pid": 123, "root_exit": code}
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize(
    "facts",
    [
        {"result": "PRIVATE", "root_pid": True, "root_exit": False},
        {"result": [], "root_pid": -1, "root_exit": 10000},
        {"result": {}, "root_pid": 2**31, "root_exit": "PRIVATE"},
    ],
)
@pytest.mark.parametrize("case", ["antigravity-checkpoint", "antigravity-delivery"])
def test_antigravity_capture_rejects_invalid_or_private_result_facts(tmp_path, facts, case):
    path = tmp_path / "public.json"
    run_native.write_incomplete_report(path, case, "controller-return", controller=facts)
    assert json.loads(path.read_text()) == {
        "result": "incomplete",
        "case": case,
        "phase": "controller-return",
    }


@pytest.mark.parametrize("phase", ["busy-from", "watcher", "timer", "primary-exit", "final-sync"])
def test_delivery_stage_replaces_prior_checkpoint_facts_without_inheritance(tmp_path, phase):
    path = tmp_path / "public.json"
    run_native.write_incomplete_report(
        path,
        "antigravity-checkpoint",
        "evidence-copied",
        controller={"result": "passed", "root_pid": 123, "root_exit": 0},
    )
    run_native.write_incomplete_report(path, "antigravity-delivery", phase)
    assert json.loads(path.read_text()) == {
        "result": "incomplete",
        "case": "antigravity-delivery",
        "phase": phase,
    }


@pytest.mark.parametrize(
    "inside,change",
    [
        (True, None),
        (False, None),
        (True, "client"),
        (False, "case"),
        (True, "suite"),
        (False, "phase"),
        (True, "result"),
        (False, "request-suite"),
        (False, "native-mcp-tmux"),
        (False, "mcp-owned-windows"),
    ],
)
def test_cycle_interrupt_progress_uses_same_closed_scope_at_both_boundaries(
    monkeypatch, tmp_path, inside, change
):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(run_native, "confinement_command", lambda *args, **kwargs: ["unexecuted"])
    path = tmp_path / "report.json"
    suite = "acceptance" if change == "request-suite" else "cycle"
    original = run_native.NativeInterrupted(15)
    selected_case = change if change in {"native-mcp-tmux", "mcp-owned-windows"} else "shared-cycle"
    selected_phase = "workspace-teardown" if selected_case != "shared-cycle" else "completion-wait"

    def interrupt(*args, **kwargs):
        prior = {
            "result": "incomplete",
            "case": selected_case,
            "phase": selected_phase,
            "private": "SECRET",
        }
        if selected_case != "shared-cycle":
            prior["controller"] = {"error_type": "NativeInterrupted", "raw": "SECRET"}
        if change in {"client", "suite", "case", "phase", "result"}:
            prior[change] = {
                "client": "claude",
                "suite": "acceptance",
                "case": "codex-ordinary",
                "phase": "PRIVATE_PHASE",
                "result": "passed",
            }[change]
        path.write_text(json.dumps(prior))
        raise original

    class Processes:
        def __init__(self, workspace):
            pass

        capture = interrupt

    monkeypatch.setattr(run_native, "Processes", Processes)
    monkeypatch.setattr(pytest, "main", interrupt)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"clients": {"codex": {}}, "node": {}}))
    argv = [
        "--client",
        "codex",
        "--suite",
        suite,
        "--manifest",
        str(manifest),
        "--report",
        str(path),
    ]
    assert run_native.main((["--inside"] if inside else []) + argv) == 143
    value = json.loads(path.read_bytes())
    assert value["exit"] == 143 and value["interrupted_signal"] == 15
    if change is None or selected_case != "shared-cycle":
        expected = {"result": "incomplete", "case": selected_case, "phase": selected_phase}
        if selected_case != "shared-cycle":
            expected["controller"] = {"error_type": "NativeInterrupted"}
        assert value["inner_progress"] == expected
    else:
        assert "inner_progress" not in value
    assert "SECRET" not in path.read_text() and "PRIVATE_PHASE" not in path.read_text()


@pytest.mark.parametrize("case", ["native-mcp-tmux", "mcp-owned-windows"])
def test_exact_later_cycle_node_progress_and_closed_primary(tmp_path, case):
    path = tmp_path / "report.json"
    run_native.write_incomplete_report(path, "shared-cycle", "workspace-teardown")
    run_native.write_incomplete_report(path, case, "entry")
    assert json.loads(path.read_bytes()) == {"result": "incomplete", "case": case, "phase": "entry"}
    raw = path.read_bytes()
    for wrong_case, wrong_phase in (("unknown-node", "entry"), (case, "PRIVATE_UNKNOWN_PHASE")):
        run_native.write_incomplete_report(path, wrong_case, wrong_phase)
        assert path.read_bytes() == raw
    primary = {"error_type": "NativeInterrupted", "error_file": "run_native.py", "error_line": 12}
    run_native.write_incomplete_report(
        path, case, "controller-return", controller={**primary, "raw": "PRIVATE_BODY", "pid": 123}
    )
    run_native.write_incomplete_report(path, case, "workspace-teardown")
    assert json.loads(path.read_bytes())["controller"] == primary
    assert "PRIVATE" not in path.read_text() and "123" not in path.read_text()
    for client, suite in (("codex", "cycle"), ("claude", "cycle"), ("codex", "acceptance")):
        path.write_text(
            json.dumps(
                {
                    "result": "incomplete",
                    "case": case,
                    "phase": "oracles",
                    "client": client,
                    "suite": suite,
                    "controller": primary,
                }
            )
        )
        run_native.write_incomplete_report(path, case, "workspace-teardown")
        current = json.loads(path.read_bytes())
        assert (current.get("controller") == primary) is (client == "codex" and suite == "cycle")
    # Cleanup may preserve only this exact node's validated prior primary.
    other = "native-mcp-tmux" if case == "mcp-owned-windows" else "mcp-owned-windows"
    run_native.write_incomplete_report(path, other, "oracles", controller=primary)
    run_native.write_incomplete_report(path, case, "workspace-teardown")
    assert "controller" not in json.loads(path.read_bytes())
    assert (
        run_native.closed_cycle_primary(
            {"error_type": "PRIVATE /path", "error_file": "/private/path.py", "error_line": True}
        )
        == {}
    )
    assert run_native.closed_cycle_primary(
        {"error_type": "TimeoutError", "frames": [{"file": "test_mcp_stdio.py", "line": 256}]}
    ) == {"error_type": "TimeoutError", "error_file": "test_mcp_stdio.py", "error_line": 256}


@pytest.mark.parametrize(
    "change",
    [
        None,
        "client",
        "suite",
        "phase",
        "scope",
        "kind",
        "signal",
        "exit",
        "unknown",
        "foreign nested",
        "overbound",
    ],
)
def test_actual_inner_interruption_published_before_outer_read_keeps_only_its_boundary(
    tmp_path, monkeypatch, change
):
    from types import SimpleNamespace

    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native, "sys", SimpleNamespace(**dict(vars(sys), platform="darwin")))
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(run_native, "confinement_command", lambda *args, **kwargs: ["unexecuted"])
    manifest, public = tmp_path / "manifest.json", tmp_path / "report.json"
    manifest.write_text(
        json.dumps(
            {"clients": {"codex": {"version": "controlled"}}, "node": {"version": "controlled"}}
        )
    )

    def interrupted(arguments):
        raise run_native.NativeInterrupted(15)

    monkeypatch.setattr(pytest, "main", interrupted)
    produced = []
    arguments = [
        "--client",
        "codex",
        "--suite",
        "acceptance",
        "--manifest",
        str(manifest),
        "--report",
        str(public),
    ]

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, *args, **kwargs):
            assert run_native.main(["--inside", *arguments]) == 143
            prior = json.loads(public.read_bytes())
            assert prior["error_scope"] == "inner_entrypoint"
            assert prior["phase"] == "before-pytest" and "tests" not in prior
            produced.append(prior.copy())
            key = {
                "scope": "error_scope",
                "kind": "error_type",
                "signal": "interrupted_signal",
            }.get(change, change)
            if change == "unknown":
                prior["PRIVATE_UNKNOWN"] = "PRIVATE_VALUE"
            elif change == "foreign nested":
                prior["inner_progress"] = {"case": "PRIVATE_FOREIGN", "phase": "call"}
            elif change == "overbound":
                prior["pin"] = {"version": "x" * run_native.FAILURE_REPORT_LIMIT}
            elif change is not None:
                prior[key] = 0 if change == "exit" else "PRIVATE_FOREIGN"
            public.write_text(json.dumps(prior))
            raise run_native.NativeInterrupted(15)

    monkeypatch.setattr(run_native, "Processes", Processes)
    assert run_native.main(arguments) == 143
    result = json.loads(public.read_bytes())
    assert len(produced) == 1
    assert result["exit"] == 143 and result["error_scope"] == "outer_runner"
    assert result["error_type"] == "NativeInterrupted" and result["interrupted_signal"] == 15
    if change is None:
        inner = result["inner_progress"]
        assert inner["case"] == "inner-runner" and inner["phase"] == produced[0]["phase"]
        assert inner["controller"] == {
            "error_type": "NativeInterrupted",
            "error_scope": "inner_entrypoint",
            "exit": 143,
            "interrupted_signal": 15,
        }
    else:
        assert "inner_progress" not in result
    assert "outer_interruption" not in result and "PRIVATE" not in public.read_text()


@pytest.mark.parametrize("case", ["antigravity-checkpoint", "antigravity-delivery"])
@pytest.mark.parametrize("inside,nested", [(True, False), (False, False), (False, True)])
@pytest.mark.parametrize("change", [None, "client", "suite", "case", "phase", "bound"])
def test_antigravity_existing_capture_state_survives_only_its_own_readers(
    tmp_path, monkeypatch, case, inside, nested, change
):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(run_native, "confinement_command", lambda *a, **k: ["unexecuted"])
    path = tmp_path / "report.json"
    primary = run_native.NativeInterrupted(15)
    expected = {
        "stage": "configure-primary",
        "error_type": "ValueError",
        "error_file": "controller.py",
        "error_line": 123,
        "root_exit": -15,
    }

    def interrupt(*args, **kwargs):
        run_native.write_incomplete_report(
            path, case, "capture-cleanup-complete", controller={**expected, "raw": "PRIVATE"}
        )
        prior = json.loads(path.read_bytes())
        if change in {"client", "suite", "case", "phase"}:
            prior[change] = {
                "client": "claude",
                "suite": "adapter",
                "case": "claude-imported",
                "phase": ["PRIVATE"],
            }[change]
        if change == "bound":
            prior["raw"] = "PRIVATE" * run_native.FAILURE_REPORT_LIMIT
        if nested:
            prior = {
                "client": "antigravity",
                "suite": "acceptance",
                "exit": 143,
                "error_type": "NativeInterrupted",
                "inner_progress": prior,
            }
        path.write_text(json.dumps(prior))
        raise primary

    class Capture:
        def __init__(self, workspace):
            pass

        capture = interrupt

    monkeypatch.setattr(run_native, "Processes", Capture)
    monkeypatch.setattr(pytest, "main", interrupt)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"clients": {"antigravity": {}}, "node": {}}))
    argv = [
        "--client",
        "antigravity",
        "--suite",
        "acceptance",
        "--manifest",
        str(manifest),
        "--report",
        str(path),
    ]
    assert run_native.main((["--inside"] if inside else []) + argv) == 143
    result = json.loads(path.read_bytes())
    assert result["exit"] == 143 and result["error_type"] == "NativeInterrupted"
    if change is None:
        assert result["inner_progress"] == {
            "result": "incomplete",
            "case": case,
            "phase": "capture-cleanup-complete",
            "controller": expected,
        }
    else:
        assert "inner_progress" not in result
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize("change", ["unknown-stage", "capture-stage", "error", "error-type", "raw"])
def test_antigravity_closed_details_do_not_promote_unknown_private_data(change):
    state = {
        "stage": "watcher",
        "error_type": "ValueError",
        "error_file": "controller.py",
        "error_line": 1,
        "raw": "PRIVATE_BODY",
    }
    if change in {"unknown-stage", "capture-stage"}:
        state["stage"] = "PRIVATE" if change == "unknown-stage" else "capture-cleanup-complete"
    if change in {"error", "error-type"}:
        state["error_type"] = "PRIVATE" if change == "error" else ["PRIVATE"]
    details = run_native.closed_antigravity_details(state, "antigravity-delivery")
    if change in {"unknown-stage", "capture-stage"}:
        assert details == {}
    elif change in {"error", "error-type"}:
        assert details == {"stage": "watcher"}
    else:
        assert details == {
            key: state[key] for key in ("stage", "error_type", "error_file", "error_line")
        }
    assert "PRIVATE" not in json.dumps(details)
    assert run_native.closed_antigravity_details(state, "claude-imported") == {}
    assert run_native.closed_antigravity_details(state, []) == {}
    assert run_native.closed_antigravity_details([], "antigravity-delivery") == {}
