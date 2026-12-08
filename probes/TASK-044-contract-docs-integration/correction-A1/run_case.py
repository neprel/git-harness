"""Task-only launcher for the four manager-coordinated runs and prepare checks."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
mode = sys.argv[1]
assert mode in {"codex", "cycle", "claude", "agy", "prepare-claude", "prepare-agy"}
assert not (HERE / (mode + "-result.json")).exists(), "never overwrite a prior run"
source = json.loads((HERE / "source.json").read_text())
argv = json.loads((HERE.parent / "linux-r1-active-case.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-a1-" + mode
index = argv.index("git-harness-task044-latest:r1")
argv[index] = source["image"]
prepare = mode.startswith("prepare-")
client = mode.removeprefix("prepare-")
entry = None
if client in {"claude", "agy"}:
    entry = HERE / ("claude_capture_entry.py" if client == "claude" else "agy_capture_entry.py")
    argv = argv[: index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/task044-entry.py"]
    if prepare:
        argv.append("--prepare-only")
else:
    argv[argv.index("--client") + 1] = "codex"
    if client == "cycle":
        argv[argv.index("--suite") + 1] = "cycle"
container = subprocess.check_output(argv, text=True).strip()
record = {"mode": mode, "argv": argv, "container": container, "image_id": source["image_id"], "source_manifest_sha256": hashlib.sha256((HERE / "source.json").read_bytes()).hexdigest(), "diagnostic_only": entry is not None, "native_calls": 0 if prepare else "existing selection"}
if entry:
    record["entry_sha256"] = hashlib.sha256(entry.read_bytes()).hexdigest()
    capture = HERE / "capture-source.json"
    if capture.exists():
        details = json.loads(capture.read_text())
        assert details["base_source_manifest_sha256"] == record["source_manifest_sha256"]
        assert details["scripts"][entry.name] == record["entry_sha256"]
        record["capture_manifest_sha256"] = hashlib.sha256(capture.read_bytes()).hexdigest()
try:
    if entry:
        subprocess.run(["docker", "cp", str(entry), container + ":/tmp/task044-entry.py"], check=True)
    (HERE / "active.json").write_text(json.dumps(record, indent=2) + "\n")
    with (HERE / (mode + ".log")).open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    record["exit"] = result.returncode
    if client in {"claude", "agy"}:
        names = ["task044-" + client + "-instrumentation.json"]
        names += ["task044-" + client + "-validation.json"] if prepare else (
            ["task044-claude-events.jsonl", "task044-claude-pane.jsonl", "task044-claude-report.json"]
            if client == "claude" else ["task044-agy-report.json", "task044-agy-capture"]
        )
    else:
        names = ["native-acceptance.json"]
    record["copied"] = {}
    for name in names:
        target = HERE / (mode + "-" + name)
        assert not target.exists()
        copied = subprocess.run(["docker", "cp", container + ":/tmp/" + name, str(target)], capture_output=True)
        record["copied"][name] = copied.returncode == 0
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
    record["removed"] = True
    (HERE / (mode + "-result.json")).write_text(json.dumps(record, indent=2) + "\n")
print(mode, record.get("exit"), json.dumps(record.get("copied", {})))
