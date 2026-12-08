"""Existing independent adapter cases with the same source-matched wheel."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WHEEL = Path("/tmp/task044-codex-r2-wheel/git_harness-1.0.0-py3-none-any.whl")
base = json.loads((ROOT / "linux-r1-active-case.json").read_text())["argv"]
results = []
for client in ["claude", "opencode", "pi", "antigravity"]:
    argv = list(base)
    argv[argv.index("--name") + 1] = "git-harness-task044-r2-" + client
    index = argv.index("git-harness-task044-latest:r1")
    argv = argv[:index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/other-entry.py"]
    entry = ROOT / ("replay-" + client + "-entry.py")
    entry.write_text('''import os, subprocess
subprocess.run(["/usr/local/bin/uv", "pip", "install", "--python", ".venv/bin/python", "--offline", "--no-deps", "--reinstall", "/tmp/git_harness-1.0.0-py3-none-any.whl"], check=True)
os.execv("/usr/local/bin/uv", ["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", CLIENT, "--suite", "acceptance", "--report", "/tmp/native-result.json"])
'''.replace("CLIENT", repr(client)))
    container = subprocess.check_output(argv, text=True).strip()
    record = {"client": client, "argv": argv, "container": container, "wheel_source": "linux-r2-wheel.json"}
    try:
        for local, remote in [(entry, "/tmp/other-entry.py"), (WHEEL, "/tmp/" + WHEEL.name)]:
            subprocess.run(["docker", "cp", str(local), container + ":" + remote], check=True)
        with (ROOT / ("linux-r2-acceptance-" + client + ".log")).open("w") as log:
            run = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
        record["exit"] = run.returncode
        subprocess.run(["docker", "cp", container + ":/tmp/native-result.json", str(ROOT / ("linux-r2-acceptance-" + client + ".json"))], check=True)
    finally:
        subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
        record["removed"] = True
        results.append(record)
        (ROOT / "linux-r2-other-results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(client, record.get("exit"), flush=True)
    if record["exit"] != 0:
        break
