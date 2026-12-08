"""One existing case on the exact r3 snapshot; no retries or acceptance changes."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUND = sys.argv[2] if len(sys.argv) > 2 else "r3"
assert ROUND in {"r3", "r4", "r5", "r6", "r7"}
client = sys.argv[1]
assert client in {"codex", "claude", "opencode", "pi", "antigravity", "cycle"}
argv = json.loads((ROOT / "linux-r1-active-case.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-" + ROUND + "-" + client
argv[argv.index("git-harness-task044-latest:r1")] = "git-harness-task044-latest:" + ROUND
argv[argv.index("--client") + 1] = "codex" if client == "cycle" else client
if client == "cycle":
    argv[argv.index("--suite") + 1] = "cycle"
container = subprocess.check_output(argv, text=True).strip()
record = {"client": client, "argv": argv, "container": container, "source": "linux-" + ROUND + "-source.json"}
try:
    with (ROOT / ("linux-" + ROUND + "-acceptance-" + client + ".log")).open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    record["exit"] = result.returncode
    copied = subprocess.run(["docker", "cp", container + ":/tmp/native-acceptance.json", str(ROOT / ("linux-" + ROUND + "-acceptance-" + client + ".json"))], capture_output=True)
    record["report_copied"] = copied.returncode == 0
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
    record["removed"] = True
    (ROOT / ("linux-" + ROUND + "-result-" + client + ".json")).write_text(json.dumps(record, indent=2) + "\n")
