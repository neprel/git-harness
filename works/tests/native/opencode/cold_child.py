"""Ordinary CLI with a synthetic source and the inherited real OpenCode writer."""

import json
import os
import sys
from pathlib import Path

import git_harness
from git_harness.cli import main
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.opencode import cold
from git_harness.harnesses.opencode.adapter import Adapter
from git_harness.session import Target

assert Path(git_harness.__file__).resolve() == Path(os.environ["TASK013_PACKAGE"]).resolve()
sys.path.insert(0, os.environ["TASK013_TEST_ROOT"])
from tests.support.history_harness import HistoryHarness  # noqa: E402

mode, registration, launch, source_root = sys.argv[1:]
record = Path(os.environ["TASK013_EVIDENCE"]) / "import-attempt.json"
original = cold._call
fresh = None


def observed(cli, arguments, environment, cwd, path, budget):
    global fresh
    if arguments[:2] == ["session", "import"]:
        assert mode == "import" and not record.exists(), "native import must not be repeated"
        fresh = json.loads(Path(arguments[2]).read_text())["info"]["id"]
        record.write_text(json.dumps({"attempts": 1, "session_id": fresh}) + "\n")
    return original(cli, arguments, environment, cwd, path, budget)


cold._call = observed


class InterruptedRead(Adapter):
    # No write override: exercise public Adapter.write_history and defaults.
    def read_history(self, request):
        if mode == "import" and request.session.session_id == fresh:
            raise OSError("controlled interruption after common candidate persistence")
        return super().read_history(request)


HARNESSES["fixture"] = HistoryHarness("fixture", Path(source_root))
HARNESSES["opencode"] = InterruptedRead()
target = Target(Path(registration), Path(launch))
os.chdir(target.launch_directory)
code = main(
    [
        "sync",
        "--target",
        str(target.path),
        "--harness",
        "opencode",
        "--json",
        *(["--dry-run"] if mode == "preview" else []),
    ]
)
raise SystemExit(code)
