"""Actual failure handlers with ordinary blocked cleanup; never Native."""

import ast
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

current = Path("tests/native/claude/channel_controller.py").read_bytes()
baseline = (
    Path(sys.argv[1]).read_bytes()
    if len(sys.argv) > 1
    else subprocess.check_output(
        ["git", "show", "23258c86:works/tests/native/claude/channel_controller.py"]
    )
)
assert (
    hashlib.sha256(baseline).hexdigest()
    == "2837aa033b546ccd5c4a45b89cabbeebd2955664788c30bedbba9c9d70fce9fd"
)
records = []
with tempfile.TemporaryDirectory(prefix="task016-save-counter-") as temporary:
    root = Path(temporary)
    for label, source in [("baseline", baseline), ("current", current)]:
        cls = next(
            n
            for n in ast.parse(source).body
            if isinstance(n, ast.ClassDef) and n.name == "Scenario"
        )
        method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "run")
        outer = next(n for n in method.body if isinstance(n, ast.Try))
        assert len(outer.handlers) == 1
        controlled = ast.parse("""try:
    raise ValueError('controlled phase failure')
except Exception:
    pass
finally:
    marker.touch()
    while not release.exists():
        time.sleep(.01)
""").body[0]
        controlled.handlers = outer.handlers
        code = ast.unparse(ast.fix_missing_locations(controlled))
        directory = root / label
        directory.mkdir()
        script = directory / "actor.py"
        script.write_text(
            """import json,time,traceback
from pathlib import Path
class Case:
    def __init__(self):
        self.report={'stage':'channel_wait'}
    def save(self):
        report.write_text(json.dumps(self.report))
report=Path(__file__).parent/'controller.json'
marker=Path(__file__).parent/'blocked-cleanup'
release=Path(__file__).parent/'release'
self=Case()
self.save()
"""
            + code
            + "\n"
        )
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            process = subprocess.Popen(
                [sys.executable, "-I", "-B", str(script)], stdout=stdout, stderr=stderr
            )
            try:
                until = time.monotonic() + 5
                while not (directory / "blocked-cleanup").exists() and time.monotonic() < until:
                    time.sleep(0.01)
                assert (directory / "blocked-cleanup").exists()
                state = json.loads((directory / "controller.json").read_text())
                retained = (
                    state.get("result") == "failed" and state.get("error_type") == "ValueError"
                )
                assert retained is (label == "current")
            finally:
                (directory / "release").touch()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    raise
            assert process.returncode == 1
        records.append(
            {
                "case": label,
                "prior_failure_retained_while_cleanup_blocked": retained,
                "stage": state["stage"],
                "child_exit": process.returncode,
                "child_reaped": True,
                "blocked_cleanup_cannot_be_counted_positive": True,
            }
        )
print(
    json.dumps(
        {
            "exact_current_source_sha256": hashlib.sha256(current).hexdigest(),
            "Native_invocations": 0,
            "historical_CI_cause_proved": False,
            "cases": records,
        },
        indent=2,
    )
)
