"""Controlled frame counterexample: readiness can stop before any composer probe."""

import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

assert Path.cwd().name == "works"
sys.path.insert(0, str(Path.cwd()))
from git_harness.harnesses.claude.composer import match_visible  # noqa: E402
from tests.native.claude import controller as ordinary  # noqa: E402

records = json.loads(Path("tests/fixtures/claude/composer/observations.json").read_text())[
    "records"
]
record = next(value for value in records if value["selector"] == "snapshots.empty")
valid = record["text"]
assert match_visible(valid, 120, 40, 2, 37).text == ""
lines = valid.splitlines()
lines[37] = "❯"
lines[38] = ""
changed = "\n".join(lines) + "\n"
assert match_visible(changed, 120, 40, 2, 37) is None
results = []
for label, text, pending, safe in [
    ("retained_empty_pending", valid, True, True),
    ("controlled_changed_pending", changed, True, True),
    ("retained_empty_positive_probe", valid, False, True),
    ("retained_empty_unsafe_probe", valid, False, False),
]:
    clock = [0.0]
    calls = []

    def view(calls=calls, safe=safe):
        calls.append(True)
        return object(), SimpleNamespace(available=True, safe_terminal=safe)

    case = SimpleNamespace(
        deadline=1,
        launch_started=0,
        state={},
        remaining=lambda _: None,
        screen=lambda text=text: {"text": text, "fields": ["1", "0", "", "2", "37", "120", "40"]},
        startup_pending=lambda pending=pending: pending,
        view=view,
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("no process or input allowed")

    with (
        patch.object(
            ordinary,
            "time",
            SimpleNamespace(
                monotonic=lambda clock=clock: clock[0],
                sleep=lambda seconds, clock=clock: clock.__setitem__(0, clock[0] + seconds),
            ),
        ),
        patch.object(subprocess, "Popen", forbidden),
    ):
        try:
            ordinary.Scenario.wait_empty(case, seconds=0.3, startup=True)
            outcome = "returned_positive_probe"
        except TimeoutError:
            outcome = "readiness_timeout"
    results.append(
        {
            "controlled_case": label,
            "startup_pending": pending,
            "probe_calls": len(calls),
            "outcome": outcome,
            "composer_empty_predicate": case.state["failure_observation"]["composer_empty_prompt"],
            "composer_lower_border": case.state["failure_observation"]["composer_lower_border"],
        }
    )
assert results[0]["outcome"] == results[1]["outcome"] == "readiness_timeout"
assert results[0]["probe_calls"] == results[1]["probe_calls"] == 0
assert results[2]["outcome"] == "returned_positive_probe" and results[2]["probe_calls"] == 1
assert results[3]["outcome"] == "readiness_timeout" and results[3]["probe_calls"] > 0
print(
    json.dumps(
        {
            "source_only_control": True,
            "results": results,
            "Native_client_invocations": 0,
            "terminal_inputs": 0,
            "runtime_or_fixture_changes": 0,
            "actual_Mac_frame_reconstructed": False,
            "actual_ordinary_pending_or_probe_cause_proven": False,
        },
        indent=2,
    )
)
