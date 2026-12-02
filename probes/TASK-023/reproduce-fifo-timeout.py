"""Private synthetic metadata only; bound and terminate blocked test subprocesses."""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path


for name, kind in (("activation-intent.json", "fifo"), ("owners.json", "fifo"), ("owners.json", "overdeep-json")):
    with tempfile.TemporaryDirectory(prefix="review-activation-fifo-") as directory:
        root = Path(directory)
        target = root / "agent.json"
        target.write_text(json.dumps({"agent_id": "fixture", "harness": "fake", "fake": {"session_id": "A"}}))
        runtime = root / ".agent.json.runtime"
        runtime.mkdir(mode=0o700)
        fifo = runtime / name
        if kind == "fifo":
            os.mkfifo(fifo, 0o600)
        else:
            fifo.write_bytes(b'{"version":1,"entries":' + b'[' * 2000 + b'0' + b']' * 2000 + b',"enrollments":[]}')
            fifo.chmod(0o600)
        operation = (
            "from git_harness.activation import recover; recover(t,{},0.05)"
            if name == "activation-intent.json"
            else "from git_harness.session import check_registration; check_registration(t,{},0.05)"
        )
        source = (
            "from pathlib import Path\nfrom git_harness.session import Target\n"
            f"t=Target(Path({str(target)!r}),Path({str(root)!r}))\n" + operation
        )
        started = time.monotonic()
        child = subprocess.Popen([sys.executable, "-c", source], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            stdout, stderr = child.communicate(timeout=1)
            result = {"returned": child.returncode, "stderr": stderr.decode()[-400:]}
        except subprocess.TimeoutExpired:
            child.kill()
            child.communicate()
            result = {"blocked_past_external_one_second_limit": True, "child_killed": True}
        print(json.dumps({"file": name, "kind": kind, "requested_budget_seconds": 0.05, "elapsed_seconds": time.monotonic() - started, **result}))
