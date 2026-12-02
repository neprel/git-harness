"""Full driver failure-path fakes. Docker and native clients never execute."""

import hashlib
import importlib.util
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

SOURCE = Path(__file__).resolve().parent / "run-import-native.py"
spec = importlib.util.spec_from_file_location("owned_driver", SOURCE)
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)


@pytest.fixture
def setup(tmp_path, monkeypatch):
    works = tmp_path / "repo/works"
    dist = works / "dist"
    dist.mkdir(parents=True)
    evidence = tmp_path / "repo/probes/TASK-012"
    evidence.mkdir(parents=True)
    wheel = dist / "git_harness-0.1.0-py3-none-any.whl"
    with zipfile.ZipFile(wheel, "w") as package:
        for index in range(82):
            package.writestr(f"git_harness/module{index}.py", "# static fixture\n")
    for name in (
        "owned-native-controller.py",
        "import-native-probe.py",
        "import-native-controller.py",
        "import-native-wire-fixture.json",
        "owned_probe_observer.py",
    ):
        (evidence / name).write_text("static fake, never executed")
    monkeypatch.chdir(works)
    monkeypatch.setattr(driver, "WHEEL_SHA", hashlib.sha256(wheel.read_bytes()).hexdigest())
    return evidence


@pytest.mark.parametrize(
    "case",
    [
        "success",
        "native-failed",
        "exec-timeout",
        "copy-failed",
        "copy-timeout",
        "remove-failed",
        "remove-timeout",
        "exec-timeout-copy-failed",
        "stage-only",
        "install-failed",
    ],
)
def test_every_execution_outcome_exports_before_removal_and_preserves_failure(
    setup, monkeypatch, case
):
    calls = []

    def result(code=0, out="", err=""):
        return SimpleNamespace(returncode=code, stdout=out, stderr=err)

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        if argv[0] == "git":
            Path(argv[argv.index("-o") + 1]).write_bytes(b"frozen support fake")
        elif argv[1] == "create":
            return result(out="fixture-container\n")
        elif argv[1] == "inspect":
            return result(out=json.dumps([{"Mounts": [], "HostConfig": {"NetworkMode": "none"}}]))
        elif argv[1] == "exec" and argv[-1] == "/tmp/import-native-probe.py":
            if case.startswith("exec-timeout"):
                raise subprocess.TimeoutExpired(
                    argv, 115, output=b"partial native stdout", stderr=b"partial native stderr"
                )
            return result(1 if case == "native-failed" else 0, "native stdout", "native stderr")
        elif argv[1] == "exec" and "'runtime82_exact'" in argv[-1]:
            return result(out=json.dumps({"runtime82_exact": True, "native_invocations": 0}))
        elif argv[1] == "exec" and "pip" in argv and case == "install-failed":
            return result(1, err="install refused")
        elif argv[1] == "cp" and argv[2].endswith(":/evidence/."):
            if case == "copy-timeout":
                raise subprocess.TimeoutExpired(argv, 15, output=b"partial export")
            return result(1 if case.endswith("copy-failed") else 0, err="export result")
        elif argv[1] == "rm":
            if case == "remove-timeout":
                raise subprocess.TimeoutExpired(argv, 15, stderr=b"partial remove")
            return result(1 if case == "remove-failed" else 0, err="remove result")
        return result()

    monkeypatch.setattr(driver.subprocess, "run", run)
    argv = ["run-import-native.py", "evidence"]
    if case != "stage-only":
        argv.append("--execute-native")
    monkeypatch.setattr(sys, "argv", argv)
    code = driver.main()
    dest = setup / "evidence"
    report = json.loads((dest / "driver.json").read_text())
    native = [
        i
        for i, (args, _) in enumerate(calls)
        if args[0] == "docker" and args[1] == "exec" and args[-1] == "/tmp/import-native-probe.py"
    ]
    exports = [
        i
        for i, (args, _) in enumerate(calls)
        if args[0] == "docker" and args[1] == "cp" and args[2].endswith(":/evidence/.")
    ]
    removals = [i for i, (args, _) in enumerate(calls) if args[0] == "docker" and args[1] == "rm"]
    assert len(removals) == 1
    if case in {"stage-only", "install-failed"}:
        assert native == exports == [] and report["native_execution_attempts"] == 0
        assert report["evidence_copy"] == "not_applicable_no_native_execution"
    else:
        assert len(native) == len(exports) == 1 and native[0] < exports[0] < removals[0]
        assert calls[native[0]][1]["timeout"] == 115 and calls[exports[0]][1]["timeout"] == 15
        if case.startswith("exec-timeout"):
            assert (dest / "driver.stdout").read_bytes() == b"partial native stdout"
            assert (dest / "driver.stderr").read_bytes() == b"partial native stderr"
            assert report["native_exec_timed_out"] is True and "TimeoutExpired" in report["error"]
        else:
            assert (dest / "driver.stdout").read_text() == "native stdout"
        if case.endswith("copy-failed"):
            assert report["evidence_copy_exit"] == 1
        if case == "copy-timeout":
            assert report["evidence_copy_timed_out"] is True
            assert (dest / "export.stdout").read_bytes() == b"partial export"
    assert report["container_removed"] is (case not in {"remove-failed", "remove-timeout"})
    assert code == (0 if case in {"success", "stage-only"} else 1)
    assert (report["result"] == "failed") is (code == 1)
