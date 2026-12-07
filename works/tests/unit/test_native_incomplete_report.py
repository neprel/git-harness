"""Recover only the last fixed observation, never a partial success."""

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
            client + ("-checkpoint" if client == "antigravity" else "-cases"),
            "seed-primary" if client == "antigravity" else "readiness",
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
        assert not {"result", "phase", "case", "launch"} & final.keys()


@pytest.mark.parametrize(
    "case,phase", [("antigravity-checkpoint", "seed-primary"), ("opencode-cases", "readiness")]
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
        child.communicate(timeout=10)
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
        run_native.write_incomplete_report(path, "opencode-cases", "exit", launch="first-explicit")
    assert len(path.read_bytes()) < 160
    before = path.read_bytes()
    for case, phase, launch in [
        ("PRIVATE", "exit", None),
        ("opencode-cases", "PRIVATE", None),
        ("opencode-cases", "exit", "PRIVATE"),
        ([], {}, []),
    ]:
        run_native.write_incomplete_report(path, case, phase, launch=launch)
        assert path.read_bytes() == before
    run_native.write_incomplete_report(path / "not-a-directory", "opencode", "pytest")
    assert path.read_bytes() == before
    assert not list(tmp_path.glob("*.tmp"))
