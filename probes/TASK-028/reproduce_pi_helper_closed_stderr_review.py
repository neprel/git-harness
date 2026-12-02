"""From works/: uv run --locked python ../probes/TASK-028/reproduce_pi_helper_closed_stderr_review.py.
Read immutable source; no Native/process/file-query helper is invoked.
"""
import ast
import io
import json
import subprocess
from pathlib import Path
from unittest.mock import patch
from git_harness.harnesses.pi import registration

ROOT = Path(__file__).resolve().parents[2]
class CloseAfterFirstLine(io.StringIO):
    def write(self, value):
        result = super().write(value)
        if value == "\n":
            self.close()
        return result

def reject(*args):
    raise ValueError("Pi native parent command differs")

results = {}
for label, revision in [("baseline", "f967a2e9"), ("submitted", "60f44d1d")]:
    source = subprocess.check_output(["git", "show", revision + ":works/src/git_harness/harnesses/pi/registration.py"], cwd=ROOT, text=True)
    function = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    namespace = {**registration.__dict__, "read_pipe": lambda *args: {}, "handle": reject}
    exec(compile(ast.Module(body=[function], type_ignores=[]), "<immutable-helper-main>", "exec"), namespace)
    with patch.object(registration.sys, "stderr", CloseAfterFirstLine()):
        try:
            value = {"exit": namespace["main"](["prepare"])}
        except Exception as error:
            value = {"raised": type(error).__name__}
    results[label] = value
assert results == {"baseline": {"exit": 1}, "submitted": {"raised": "ValueError"}}
print(json.dumps(results, indent=2))
