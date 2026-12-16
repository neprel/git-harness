"""Replay immutable reviewer counterexamples in private ordinary workspaces."""

import hashlib
import json
import shlex
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.codex.configuration import helper_invocation
from git_harness.invocation import installed_invocation
from tests.support.workspace import Workspace

PROBE = Path(__file__).resolve().parent
review = PROBE / "reviewer-1"
negative = json.loads((review / "ordinary-negative-counterexamples.json").read_text())
merges = json.loads((review / "ordinary-selective-merge-counterexamples.json").read_text())
prefix = installed_invocation(module="git_harness")
rows = []


def snapshot(root):
    return {
        str(p.relative_to(root)): (p.is_dir(), p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
        for p in root.rglob("*")
    }


def forbidden(*args, **kwargs):
    raise AssertionError("configuration must not execute a candidate")


for record in merges["rows"]:
    with tempfile.TemporaryDirectory(prefix="gh-task052-r2-") as temporary:
        workspace = Workspace(Path(temporary))
        case = record["case"]
        harness = case.split("-", 1)[0]
        name = {
            "codex-SessionStart": ".codex/hooks.json",
            "claude-SessionStart": ".claude/settings.json",
            "claude-MCP": ".mcp.json",
            "antigravity-Stop": ".agents/hooks.json",
            "antigravity-status": ".agents/git-harness-antigravity-settings.json",
        }[case]
        file = workspace.work / name
        file.parent.mkdir(parents=True, exist_ok=True)
        original = record["before"]
        file.write_text(json.dumps(original))
        before = snapshot(workspace.work)
        request = ConfigureRequest(workspace.work, workspace.work, workspace.environment, prefix)
        with patch.object(subprocess, "Popen", forbidden):
            if case == "claude-MCP":
                try:
                    HARNESSES[harness].configure(request)
                except GitHarnessError as error:
                    assert "user-owned" in str(error)
                else:
                    raise AssertionError("foreign reserved MCP must refuse")
                assert snapshot(workspace.work) == before
                outcome = "foreign MCP refused without writes"
            else:
                HARNESSES[harness].configure(request)
                after = json.loads(file.read_text())
                if case.endswith("SessionStart"):
                    assert after["hooks"]["SessionStart"][0] == original["hooks"]["SessionStart"][0]
                elif case.endswith("Stop"):
                    assert after["git-harness"]["Stop"][0] == original["git-harness"]["Stop"][0]
                else:
                    assert shlex.split(after["statusLine"]["command"])[-1] == original["statusLine"]["command"]
                outcome = "unrelated full user entry preserved"
        rows.append({"case": case, "outcome": outcome, "candidate_executed": False})

for record in negative["rows"]:
    with tempfile.TemporaryDirectory(prefix="gh-task052-r1-") as temporary:
        workspace = Workspace(Path(temporary))
        argv = helper_invocation(prefix)
        assert list(argv) == negative["actual_emitted_command"]
        before = snapshot(workspace.work)
        result = subprocess.run(
            argv,
            input=json.dumps({"hook_event_name": record["event_value"]}).encode(),
            cwd=workspace.work,
            env=workspace.environment,
            capture_output=True,
        )
        assert result.returncode == 5 and not result.stdout
        assert b"hook_event_name" in result.stderr and b"Traceback" not in result.stderr
        assert snapshot(workspace.work) == before
        rows.append({"case": "R1", "event": record["event_value"], "exit": result.returncode, "stdout_empty": True, "traceback": False, "state_unchanged": True})

result = {
    "original_review_manifest": negative["freeze"],
    "original_counterexamples_sha256": {
        name: hashlib.sha256((review / name).read_bytes()).hexdigest()
        for name in ["ordinary-negative-counterexamples.json", "ordinary-selective-merge-counterexamples.json"]
    },
    "actual_original_R2_cases_pass": 5,
    "actual_original_R1_cases_refuse_5_without_traceback": 4,
    "rows": rows,
    "no_Native_or_owner_action": True,
}
(PROBE / "r1r2-counterexample-replay.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"R1": 4, "R2": 5, "pass": True}))
