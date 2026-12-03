"""Actual corrected snapshot vs immutable baseline; ordinary Node, never Pi."""
import ast
import json
import os
import subprocess
import tempfile
from pathlib import Path

import psutil

from git_harness.harnesses.pi import native

source = subprocess.check_output([
    "git", "show", "03f0ecf5:works/src/git_harness/harnesses/pi/native.py"
]).decode()
function = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "snapshot")
namespace = native.__dict__.copy()
exec(compile(ast.Module(body=[function], type_ignores=[]), "<baseline-snapshot>", "exec"), namespace)
baseline = namespace["snapshot"]
results = []
with tempfile.TemporaryDirectory(prefix="task028-snapshot-env-") as temporary:
    home = str(Path(temporary).resolve())
    values = {
        "HOME": home, "PI_CODING_AGENT_DIR": "relative-profile",
        "GIT_HARNESS_DIR": ".synthetic", "GIT_HARNESS_FILE": "agent.json",
        "GIT_HARNESS_HISTORY_MAX_SIZE": "512K", native.REGISTRATION: str(Path(home)/"target"),
    }
    for titled in (False, True):
        script = (("process.title='pi';" if titled else "")
                  + "console.log(JSON.stringify({node:process.versions.node,home:!!process.env.HOME}));"
                  "process.stdin.once('data',()=>process.exit(0));")
        child = subprocess.Popen(["node", "-e", script], env={**values, "PATH": os.environ["PATH"]},
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            ready = json.loads(child.stdout.readline())
            parent = psutil.Process(child.pid)
            before = baseline(parent)
            actual = native.snapshot(parent)
            assert actual[-1] == values
            assert before[:-1] == actual[:-1]
            assert native.snapshot(parent) == actual
            results.append({"titled": titled, "node": ready["node"], "node_HOME_present": ready["home"],
                            "baseline_six_keys_match": before[-1] == values,
                            "corrected_six_keys_match": actual[-1] == values,
                            "all_non_environment_snapshot_fields_unchanged": before[:-1] == actual[:-1],
                            "corrected_resnapshot_identical": True})
        finally:
            child.communicate("quit\n", timeout=5)
            assert child.returncode == 0
assert results[0]["baseline_six_keys_match"] and not results[1]["baseline_six_keys_match"]
print(json.dumps({"platform":os.uname().sysname,"architecture":os.uname().machine,
                  "psutil":psutil.__version__, "observations":results,"native_client_invocations":0,
                  "qualification":"ordinary local Node26 ARM; not Intel22/Pi cause or acceptance"},indent=2))
