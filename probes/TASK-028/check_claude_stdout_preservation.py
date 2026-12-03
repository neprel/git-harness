"""Actual inside runner, ordinary fake pytest: old report-only vs closed stdout."""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import patch

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from scripts import run_native  # noqa: E402
from tests.support import acceptance, native_isolation  # noqa: E402

assert len(acceptance.acceptance_nodes("claude")) == 3

BASE = "b6cdf24e"
source = subprocess.check_output(["git", "show", f"{BASE}:works/scripts/run_native.py"])
before = types.ModuleType("ordinary_frozen_runner")
before.__file__ = str(Path("scripts/run_native.py").resolve())
exec(compile(source, before.__file__, "exec"), before.__dict__)
original_reports, outputs, deleted = [], [], []

for module in (before, run_native):
    with tempfile.TemporaryDirectory(prefix="gh-claude-facts-", dir="/tmp") as directory:
        private = Path(directory)
        manifest, report = private / "manifest.json", private / "report.json"
        manifest.write_text(
            json.dumps(
                {
                    "clients": {"claude": {"version": "ordinary-fixture"}},
                    "node": {
                        "version": "ordinary-fixture",
                        "sha256": "ordinary",
                        "archive_sha256": "ordinary",
                    },
                }
            )
        )
        roots = []

        def ordinary_pytest(arguments, roots=roots):
            root = Path(arguments[arguments.index("--basetemp") + 1])
            roots.append(root)
            for index, name in enumerate(("claude-ordinary", "claude-channels", "claude-imported")):
                output = root / f"ordinary-{index}" / "private"
                output.mkdir(parents=True)
                native_isolation.record_failure(
                    output,
                    name,
                    {
                        "result": "failed",
                        "controller": {
                            "error_type": "TimeoutError",
                            "error_file": "channel_controller.py",
                            "error_line": 629,
                            "closing_worker": {"pid": 424242, "alive": False},
                            "traceback": (
                                'File "/ordinary/PRIVATE_TOKEN/hidden.py", line 9, in hidden'
                            ),
                            "failure_observation": {
                                "selection_error_at_call": 4,
                                "selection_reject_predicate": None,
                                "selection_error_group": 4,
                                "selection_missing_file_cause": True,
                                "selection_observed": False,
                                "wait_call_line": 608,
                                "native_owner_pid": 424242,
                                "arbitrary_counter": 56789,
                            },
                        },
                    },
                )
            junit = Path(arguments[arguments.index("--junitxml") + 1])
            junit.write_text(
                "<testsuites><testsuite>"
                + "<testcase><failure/></testcase>" * 3
                + "</testsuite></testsuites>"
            )
            return 1

        def forbidden(*args, **kwargs):
            raise AssertionError("no Native or ordinary child is needed for fake pytest")

        with (
            patch.dict(sys.modules, pytest=types.SimpleNamespace(main=ordinary_pytest)),
            patch.object(module, "enable_loopback", lambda: None),
            patch.object(module, "verify_isolation", lambda: {}),
            patch.object(subprocess, "Popen", forbidden),
            tempfile.TemporaryFile(mode="w+") as stdout,
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            result = module.main(
                [
                    "--inside",
                    "--client",
                    "claude",
                    "--suite",
                    "acceptance",
                    "--manifest",
                    str(manifest),
                    "--report",
                    str(report),
                ]
            )
            assert result == 1 and report.is_file()
            original_reports.append(report.read_bytes())
            stdout.seek(0)
            outputs.append(stdout.read())
        assert len(roots) == 1 and not roots[0].exists()
        deleted.append(True)
        report.unlink()  # The ordinary report transport is now unavailable.
        assert not report.exists()

assert original_reports[0] == original_reports[1]
assert "native_failure_facts" not in outputs[0]
lines = [json.loads(line) for line in outputs[1].splitlines() if line.startswith("{")]
records = [line["native_failure_facts"] for line in lines if "native_failure_facts" in line]
assert len(records) == 1 and len(records[0]) == 3
for record in records[0]:
    assert record["observation"] == {
        "selection_error_at_call": 4,
        "selection_reject_predicate": None,
        "selection_error_group": 4,
        "selection_missing_file_cause": True,
        "selection_observed": False,
        "wait_call_line": 608,
    }
assert all(value not in outputs[1] for value in ("PRIVATE_TOKEN", "424242", "56789", "hidden.py"))
print(
    json.dumps(
        {
            "ordinary_fake_pytest_cases": 3,
            "original_failure_exit": 1,
            "before_stdout_closed_facts_available": False,
            "after_stdout_closed_facts_available": True,
            "already_written_report_bytes_identical": True,
            "existing_case_directories_cleaned": all(deleted),
            "report_transport_unavailable_after_control": True,
            "one_closed_JSON_record": True,
            "private_paths_PID_arbitrary_keys_absent": True,
            "fake_pytest_started_no_Native_or_child_process": True,
            "host_or_owner_configuration_changes": 0,
            "Native_cause_or_compatibility_proof": False,
        },
        indent=2,
    )
)
