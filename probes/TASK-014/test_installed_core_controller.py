"""Source/fake preflight only: Python PTYs, never Node/Pi/SDK/model execution."""

import ast
import contextlib
import importlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from git_harness.cli import build_parser


@pytest.fixture
def view_class(tmp_path):
    path = Path(__file__).with_name("installed-core-controller.py")
    parsed = ast.parse(path.read_text())
    view = next(
        node for node in parsed.body if isinstance(node, ast.ClassDef) and node.name == "View"
    )
    namespace = dict(
        globals(),
        OUT=tmp_path,
        env=dict(os.environ),
        suppress=contextlib.suppress,
        deadline=time.monotonic() + 15,
        report={"actions": [], "views": [], "forced_kill": False},
    )
    namespace.update(
        {
            name: importlib.import_module(name)
            for name in (
                "errno",
                "fcntl",
                "json",
                "pty",
                "re",
                "select",
                "signal",
                "struct",
                "termios",
            )
        }
    )
    # Execute only the View class, not the native objective's top-level body.
    exec(compile(ast.Module(body=[view], type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def test_private_python_pty_normal_quit_uses_separate_submission(view_class):
    fixture = "print('READY',flush=True); assert input() == '/quit'"
    view = view_class["View"]("fake", [sys.executable, "-I", "-c", fixture])
    try:
        view.wait(lambda: b"READY" in view.output, seconds=3)
        view.quit()
    finally:
        view.close()
    assert view.record["normal_exit"] and view.record["exit"] == 0
    assert not view_class["report"]["forced_kill"]
    assert (view_class["OUT"] / "fake-tui.bin").is_file()


def test_owned_python_pty_failed_case_is_reaped_and_marked_failed(view_class):
    view = view_class["View"](
        "fake", [sys.executable, "-I", "-c", "import time;print('READY',flush=True);time.sleep(30)"]
    )
    view.wait(lambda: b"READY" in view.output, seconds=3)
    view.close()
    assert view_class["report"]["forced_kill"]
    assert view.record["exit"] != 0 and not view.record["normal_exit"]
    with pytest.raises(ChildProcessError):
        os.waitpid(view.pid, os.WNOHANG)


@pytest.mark.parametrize(
    "arguments",
    [
        ["message", "TASK014_INSTALLED_SEED 世界\nsecond line"],
        ["message", "TASK014_RESTORED_NEW_TURN"],
        ["sync", "--json"],
        ["sync", "--harness", "pi", "--json"],
        ["timer", "--every", "3600s", "--background", "--name", "native-reload-preservation"],
        ["run", "--harness", "pi"],
    ],
)
def test_controller_commands_match_actual_common_parser(arguments):
    parsed = build_parser().parse_args(
        [*arguments, "--target", "/tmp/fixture/agent.json", "--timeout", "5s"]
    )
    assert parsed.target == "/tmp/fixture/agent.json" and parsed.timeout == 5


def test_all_exact_scripts_compile_without_executing_native_entrypoints():
    for name in (
        "installed-core-controller.py",
        "installed-core-native.py",
        "run-installed-core-native.py",
    ):
        path = Path(__file__).with_name(name)
        compile(path.read_text(), str(path), "exec")


def test_launcher_removes_owned_container_after_evidence_export_timeout(tmp_path, monkeypatch):
    source = Path(__file__).with_name("run-installed-core-native.py")
    spec = importlib.util.spec_from_file_location("fixture_native_launcher", source)
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    work = tmp_path / "works"
    artifacts = work / "dist/task014-final-source"
    artifacts.mkdir(parents=True)
    (artifacts / "fixture.whl").write_bytes(b"not installed: fake Docker transport")
    (work / "pyproject.toml").write_text("fixture")
    probe = tmp_path / "probes/TASK-014"
    probe.mkdir(parents=True)
    for name in ("installed-core-controller.py", "installed-core-native.py"):
        (probe / name).write_text("not executed")
    calls = []

    def fake_run(argv, **options):
        calls.append(argv)
        if argv[:2] == ["docker", "create"]:
            output = "owned-fixture-container\n"
        elif argv[:2] == ["docker", "inspect"]:
            output = json.dumps([{"Mounts": [], "HostConfig": {"NetworkMode": "none"}}])
        elif argv[:2] == ["docker", "cp"] and ":/evidence/." in argv[2]:
            raise subprocess.TimeoutExpired(argv, 30)
        else:
            output = ""
        return subprocess.CompletedProcess(argv, 0, output, "")

    monkeypatch.chdir(work)
    monkeypatch.setattr(sys, "argv", [str(source), "fake-result", "--execute"])
    monkeypatch.setattr(
        launcher.subprocess, "check_output", lambda *args, **kwargs: "works/pyproject.toml\n"
    )
    monkeypatch.setattr(launcher.subprocess, "run", fake_run)
    assert launcher.main() == 1  # An export timeout cannot produce acceptance.
    report = json.loads((probe / "fake-result/driver.json").read_text())
    assert report["container_removed"] and "evidence_export_error" in report
    assert ["docker", "rm", "--force", "owned-fixture-container"] in calls
