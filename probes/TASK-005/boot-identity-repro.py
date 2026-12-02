"""From works/: uv run --locked python ../probes/TASK-005/boot-identity-repro.py.

Reproduce the old guard. Emit only comparisons, never actual OS runtime proof.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.support.workspace import Workspace

code = '''import hashlib,json,platform,psutil,uuid
node=uuid.getnode()
value=f"{platform.node()}:{node}:{psutil.boot_time()}"
print(json.dumps({"digest":hashlib.sha256(value.encode()).hexdigest(),
                  "random_fallback":bool(node & (1<<40))}))'''
with tempfile.TemporaryDirectory() as temporary:
    workspace = Workspace(Path(temporary))
    runs = [json.loads(subprocess.run([sys.executable, "-c", code], env=workspace.environment,
                                     capture_output=True, text=True, timeout=5, check=True).stdout)
            for _ in range(2)]
    print(json.dumps({"process_count":len(runs),
                      "original_guard_stable":runs[0]["digest"] == runs[1]["digest"],
                      "random_fallback_detected":any(r["random_fallback"] for r in runs)}))
