"""One manager-coordinated original cycle; no overwrite or retry."""

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
assert not (HERE / "cycle-result.json").exists()
image = json.loads((HERE / "image.json").read_text())
assert (
    subprocess.check_output(
        ["docker", "image", "inspect", image["image"], "--format", "{{.Id}}"], text=True
    ).strip()
    == image["id"]
)
argv = json.loads((HERE.parent / "tmux-backports-install/cycle-result.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-project-cycle"
index = argv.index("git-harness-task044-tmux:local")
argv[index] = image["id"]
argv = argv[: index + 1] + [
    "run",
    "--locked",
    "--offline",
    "--no-sync",
    "python",
    "/tmp/task044-project-cycle-entry.py",
]
record = {
    "argv": argv,
    "image_id": image["id"],
    "source_manifest_sha256": hashlib.sha256((HERE / "source.json").read_bytes()).hexdigest(),
    "script_sha256": {
        name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        for name in ("prepare.py", "cycle_entry.py", "run_cycle.py")
    },
}
container = subprocess.check_output(argv, text=True).strip()
record["container"] = container
try:
    for name, target in (
        ("prepare.py", "task044-project-prepare.py"),
        ("source.json", "task044-project-source.json"),
        ("cycle_entry.py", "task044-project-cycle-entry.py"),
    ):
        subprocess.run(
            ["docker", "cp", str(HERE / name), container + ":/tmp/" + target], check=True
        )
    (HERE / "active.json").write_text(json.dumps(record, indent=2) + "\n")
    with (HERE / "cycle.log").open("w") as log:
        record["exit"] = subprocess.run(
            ["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT
        ).returncode
    record["copied"] = {}
    for name in (
        "native-acceptance.json",
        "task044-project-prepare.json",
        "task044-project-cycle-evidence",
    ):
        target = HERE / ("cycle-" + name)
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
    (HERE / "cycle-result.json").write_text(json.dumps(record, indent=2) + "\n")
print(record.get("exit"), record.get("copied"), record["removed"])
