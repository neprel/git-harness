"""Run the submitted driver with fake subprocess results; never calls Docker/native."""

import json
import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

root = Path.cwd().parent
script = root / "probes/TASK-011/run-owned-core-diagnostic.py"
results = []
for case in ("timeout", "copy-failure"):
    commands = []

    def fake_run(argv, **kwargs):
        commands.append(argv)
        if argv[:2] == ["docker", "create"]:
            return subprocess.CompletedProcess(argv, 0, "fake-container\n", "")
        if argv[:2] == ["docker", "inspect"]:
            return subprocess.CompletedProcess(
                argv, 0, json.dumps([{"Mounts": [], "HostConfig": {"NetworkMode": "none"}}]), ""
            )
        if argv[:2] == ["docker", "exec"] and case == "timeout":
            raise subprocess.TimeoutExpired(argv, 80)
        if argv[:2] == ["docker", "cp"] and "/evidence/" in argv[2]:
            return subprocess.CompletedProcess(argv, 1, "", "deliberate copy failure")
        return subprocess.CompletedProcess(argv, 0, "", "")

    with tempfile.TemporaryDirectory(prefix="diagnostic-review-") as temporary:
        fixture = Path(temporary)
        (fixture / "works").mkdir()
        folder = fixture / "probes/TASK-011"
        folder.mkdir(parents=True)
        (folder / "arm64-provision.json").write_text(
            json.dumps({"result": "provisioned_without_client_execution", "local_image": "fake", "source": "fake"})
        )
        (folder / "fake.py").write_text("pass")
        previous = Path.cwd()
        try:
            os.chdir(fixture / "works")
            with patch("subprocess.run", fake_run), patch.object(
                sys, "argv", [str(script), "fake.py", "result"]
            ):
                try:
                    runpy.run_path(str(script), run_name="__main__")
                except SystemExit as exit_status:
                    code = exit_status.code
            report = json.loads((folder / "result/driver.json").read_text())
        finally:
            os.chdir(previous)
    results.append({"case": case, "driver_exit": code, "report": report, "commands": commands})

print(json.dumps({"native_docker_calls": 0, "results": results}, indent=2))
