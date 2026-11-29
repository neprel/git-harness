"""Exact driver failure-path regression with fake subprocess; Docker/native0."""

import contextlib
import io
import json
import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

driver_name = sys.argv[1] if len(sys.argv) > 1 else "run-owned-core-diagnostic.py"
assert driver_name in {
    "run-owned-core-diagnostic.py",
    "run-owned-core-full.py",
    "run-startup-capture.py",
}
exec_budget = {
    "run-owned-core-diagnostic.py": 80,
    "run-owned-core-full.py": 120,
    "run-startup-capture.py": 60,
}[driver_name]
script = Path(__file__).with_name(driver_name).resolve()
reports = []
for mode in [
    "success",
    "native_error",
    "exec_timeout",
    "copy_timeout",
    "copy_error",
    "remove_error",
]:
    with tempfile.TemporaryDirectory(prefix="task011-driver-smoke-") as temporary:
        root = Path(temporary)
        work = root / "works"
        work.mkdir()
        probe = root / "probes/TASK-011"
        probe.mkdir(parents=True)
        (probe / "fixture.py").write_text('raise AssertionError("must never execute")\n')
        (probe / "arm64-provision.json").write_text(
            json.dumps(
                {
                    "result": "provisioned_without_client_execution",
                    "local_image": "fake",
                    "source": "fake-only",
                }
            )
        )
        calls = []

        def fake(argv, *, mode=mode, calls=calls, **kwargs):
            calls.append(argv)
            if argv[:2] == ["docker", "create"]:
                return subprocess.CompletedProcess(argv, 0, "fixture-container\n", "")
            if argv[:2] == ["docker", "inspect"]:
                return subprocess.CompletedProcess(
                    argv, 0, json.dumps([{"Mounts": [], "HostConfig": {"NetworkMode": "none"}}]), ""
                )
            if argv[:2] == ["docker", "exec"]:
                assert kwargs["timeout"] == exec_budget
                if mode == "exec_timeout":
                    raise subprocess.TimeoutExpired(
                        argv, exec_budget, output=b"partial stdout", stderr=b"partial stderr"
                    )
                return subprocess.CompletedProcess(
                    argv, 5 if mode == "native_error" else 0, "native fixture stdout", ""
                )
            if argv[:2] == ["docker", "cp"] and ":/evidence/." in argv[2]:
                assert kwargs["timeout"] == 10
                if mode == "copy_timeout":
                    raise subprocess.TimeoutExpired(argv, 10)
                if mode == "copy_error":
                    return subprocess.CompletedProcess(argv, 1, "", "fake copy failure")
                (Path(argv[3]) / "copied-fixture.json").write_text('{"exported":true}')
            if argv[:2] == ["docker", "rm"]:
                assert kwargs["timeout"] == 10
                return subprocess.CompletedProcess(
                    argv,
                    1 if mode == "remove_error" else 0,
                    "",
                    "fake removal failure" if mode == "remove_error" else "",
                )
            return subprocess.CompletedProcess(argv, 0, "", "")

        previous = Path.cwd()
        try:
            os.chdir(work)
            with (
                patch("subprocess.run", fake),
                patch.object(sys, "argv", [str(script), "fixture.py", "result"]),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                try:
                    runpy.run_path(str(script), run_name="__main__")
                except SystemExit as exit_status:
                    status = exit_status.code
        finally:
            os.chdir(previous)
        result = json.loads((probe / "result/driver.json").read_text())
        exported = next(
            i
            for i, argv in enumerate(calls)
            if argv[:2] == ["docker", "cp"] and ":/evidence/." in argv[2]
        )
        removed = next(i for i, argv in enumerate(calls) if argv[:2] == ["docker", "rm"])
        assert exported < removed
        assert result["container_removed"] == (mode != "remove_error")
        assert status == (0 if mode == "success" else 5 if mode == "native_error" else 1)
        if mode == "exec_timeout":
            assert (probe / "result/driver.stdout").read_text() == "partial stdout"
            assert (probe / "result/driver.stderr").read_text() == "partial stderr"
            commands = json.loads((probe / "result/commands.json").read_text())
            assert any(
                item.get("timed_out") and item["argv"][:2] == ["docker", "exec"]
                for item in commands
            )
        if mode not in {"copy_timeout", "copy_error"}:
            assert (probe / "result/copied-fixture.json").exists()
        reports.append(
            {
                "case": mode,
                "exit": status,
                "export_before_remove": True,
                "container_removed": result["container_removed"],
            }
        )
print(
    json.dumps(
        {"result": "passed", "cases": reports, "docker_invocations": 0, "native_invocations": 0},
        indent=2,
    )
)
