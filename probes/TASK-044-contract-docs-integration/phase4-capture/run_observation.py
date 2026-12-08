"""One explicitly coordinated phase4 observation or zero-native prepare; no retry."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
mode = sys.argv[1]
assert mode in {"prepare", "observe"}
assert not (HERE / (mode + "-result.json")).exists(), "never overwrite an attempt"
source_path = HERE.parent / "tmux-backports-install/source.json"
source = json.loads(source_path.read_text())
scripts = json.loads((HERE / "scripts.json").read_text())
for name, digest in scripts.items():
    assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
assert (
    subprocess.check_output(
        ["docker", "image", "inspect", source["image"], "--format", "{{.Id}}"], text=True
    ).strip()
    == source["image_id"]
)
base = json.loads((HERE.parent / "tmux-backports-install/cycle-result.json").read_text())
argv = base["argv"].copy()
argv[argv.index("--name") + 1] = "git-harness-task044-phase4-" + mode
index = argv.index(source["image"])
argv = argv[: index + 1] + [
    "run",
    "--locked",
    "--offline",
    "--no-sync",
    "python",
    "/tmp/task044-capture-entry.py",
]
if mode == "prepare":
    argv.append("--prepare-only")
container = subprocess.check_output(argv, text=True).strip()
record = {
    "mode": mode,
    "argv": argv,
    "container": container,
    "image_id": source["image_id"],
    "source_manifest_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
    "scripts_manifest_sha256": hashlib.sha256((HERE / "scripts.json").read_bytes()).hexdigest(),
    "diagnostic_only": True,
    "native_gate_verdict": False,
    "native_calls": 0
    if mode == "prepare"
    else "original prefix through phase4 only; see controlled report",
}
try:
    for name, target in [
        ("capture_entry.py", "task044-capture-entry.py"),
        ("selection_capture.py", "task044-selection-capture.py"),
    ]:
        subprocess.run(
            ["docker", "cp", str(HERE / name), container + ":/tmp/" + target], check=True
        )
    subprocess.run(
        ["docker", "cp", str(source_path), container + ":/tmp/task044-source.json"], check=True
    )
    with (HERE / (mode + ".log")).open("w") as log:
        result = subprocess.run(
            ["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT
        )
    record["exit"] = result.returncode
    names = ["task044-phase4-candidate.json", "task044-phase4-instrumentation.json"]
    names += (
        ["task044-phase4-validation.json"]
        if mode == "prepare"
        else ["task044-phase4-capture", "task044-phase4-report.json"]
    )
    record["copied"] = {}
    for name in names:
        target = HERE / (mode + "-" + name)
        assert not target.exists()
        record["copied"][name] = (
            subprocess.run(
                ["docker", "cp", container + ":/tmp/" + name, str(target)], capture_output=True
            ).returncode
            == 0
        )
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
    record["removed"] = True
    (HERE / (mode + "-result.json")).write_text(json.dumps(record, indent=2) + "\n")
print(mode, record.get("exit"), record.get("copied"))
