"""Ordinary blocked child: closed existing checkpoints preserved before cleanup."""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from scripts import run_native  # noqa: E402
from tests.support.native_isolation import confinement_command  # noqa: E402
from tests.support.workspace import Processes  # noqa: E402

original_capture, original_spawn = Processes.capture, Processes.spawn
saved, children = [], []


def capture(self, _arguments, *, timeout):
    assert timeout == 1134
    output = Path(self.workspace.environment["TMPDIR"]) / (
        "native-tests-ordinary/test_owned_core_composition0/codex-evidence"
    )
    marker = output / "provider-state.json"
    script = """import json,sys,time
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from tests.support.native_isolation import verify_isolation
print(json.dumps(verify_isolation()),flush=True)
output=Path(sys.argv[2]);output.mkdir(parents=True)
from tests.support.codex_progress import checkpoint
checkpoint(output,'capsule','controller_wait')
checkpoint(output,'controller','normal_close')
(output/'provider-state.json').write_text(json.dumps({'main':[],'title':[],'unknown':[]}))
time.sleep(10)
"""
    arguments = confinement_command(
        "darwin",
        [sys.executable, "-I", "-B", "-c", script, str(Path.cwd()), str(output)],
        {"sandbox-exec": shutil.which("sandbox-exec")},
    )

    def spawn(instance, *args, **kwargs):
        process = original_spawn(instance, *args, **kwargs)
        children.append(process)
        until = time.monotonic() + 3
        while not marker.exists() and time.monotonic() < until:
            time.sleep(0.01)
        assert marker.exists()
        return process

    try:
        with patch.object(Processes, "spawn", spawn):
            return original_capture(self, arguments, timeout=0.1)
    except subprocess.TimeoutExpired as error:
        facts = json.loads(marker.read_text())
        network = json.loads(error.output.decode().splitlines()[0])
        assert facts == {"main": [], "title": [], "unknown": []}
        assert network["loopback"] == "connected" and all(network["child_denials"].values())
        saved.append({"marker": marker, "facts": facts, "network": network})
        raise


with tempfile.TemporaryDirectory(prefix="gh-progress-", dir="/tmp") as temporary:
    report_path = Path(temporary) / "report.json"
    with patch.object(Processes, "capture", capture), contextlib.redirect_stderr(io.StringIO()):
        result = run_native.main(
            [
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(Path(temporary) / "unused-ordinary-manifest.json"),
                "--report",
                str(report_path),
            ]
        )
    assert result == 4 and len(saved) == len(children) == 1
    report = json.loads(report_path.read_text())
    assert report["error_type"] == "TimeoutExpired" and report["timeout_seconds"] == 0.1
    assert not saved[0]["marker"].exists() and children[0].poll() is not None
    assert not any(key in report for key in ("tests", "failures", "errors", "skipped"))
    assert report["progress"] == {
        "incomplete": True,
        "cases": [
            {
                "capsule": {"incomplete": True, "stage": "controller_wait"},
                "controller": {"incomplete": True, "stage": "normal_close"},
                "recognized_requests": {"main": 0, "title": 0, "unknown": 0},
            }
        ],
    }
    closed = {
        "ordinary_root_reaped": True,
        "existing_file_recoverable_before_outer_cleanup": True,
        "existing_confinement_stdout_recoverable": True,
        "existing_file_removed_after_closed_facts_preserved": True,
        "current_report_progress_available": True,
        "reported_case_counts": "unknown",
        "ordinary_timeout_seconds": 0.1,
        "native_client_invocations": 0,
        "host_or_owner_config_changes": 0,
        "source_stage_instrumentation_added": True,
    }
assert os.getuid() != 0
print(json.dumps(closed, indent=2))
