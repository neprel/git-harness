"""Recover only the last fixed observation, never a partial success."""

import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import report_ci, run_native


@pytest.mark.parametrize("client", ["antigravity", "opencode"])
@pytest.mark.parametrize("interrupted", [True, False])
def test_runner_seeds_before_pytest_and_final_report_replaces_stub(
    monkeypatch, tmp_path, client, interrupted
):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "linux")
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(
        report_ci, "summarize", lambda path: dict(tests=2, failures=0, errors=0, skipped=0)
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
    path.write_text('{"exit":0,"tests":999}')

    def exercise(arguments):
        initial = json.loads(path.read_text())
        assert initial == {"result": "incomplete", "case": client, "phase": "pytest"}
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
        if interrupted:
            raise KeyboardInterrupt("controlled interruption, no Native")
        return 0

    monkeypatch.setattr(pytest, "main", exercise)
    arguments = [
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
        ("opencode-cases", "readiness"),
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
    "value", [None, True, False, 0, 6, -15, -255, 255, -256, 256, 0.0, "PRIVATE_PATH", [], {}]
)
def test_family_cleanup_projection_typed_unknowns_and_signed_bounds(tmp_path, value):
    path = tmp_path / "report.json"
    report = {
        key: value for key in ("result", "forced_tui", "forced_server", "tui_exit", "server_exit")
    }
    run_native.write_incomplete_report(
        path, "opencode-family", "controller-return", controller=report
    )
    facts = json.loads(path.read_text())["controller"]
    assert facts["result"] is None
    for key in ("forced_tui", "forced_server"):
        assert facts[key] is (value if type(value) is bool else None)
    for key in ("tui_exit", "server_exit"):
        expected = value if type(value) is int and -255 <= value <= 255 else None
        assert facts[key] == expected
        assert type(facts[key]) is type(expected)
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize(
    "case,phase",
    [
        ("opencode-family", "cleanup"),
        ("opencode", "pytest"),
        ("antigravity-checkpoint", "controller-return"),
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
