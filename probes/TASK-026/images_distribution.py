import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

label = sys.argv[1] if len(sys.argv) > 1 else "images"
assert label in ("images", "images-context", "compaction", "fallback", "checkpoint", "checkpoint-pending", "checkpoint-handoff", "final")

product = Path.cwd()
probe = product.parent / "probes/TASK-026"
files = (
    subprocess.check_output(["git", "ls-files", "-z", "works"], cwd=product.parent)
    .decode()
    .split("\0")
)
with tempfile.TemporaryDirectory(prefix="task026-images-distribution-") as temporary:
    root = Path(temporary)
    for name in filter(None, files):
        destination = root / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(product.parent / name, destination)
    artifacts = root / "works/dist"
    artifacts.mkdir()
    for name in ["git_harness-1.0.0-py3-none-any.whl", "git_harness-1.0.0.tar.gz"]:
        shutil.copyfile(Path(f"/tmp/task026-{label}-dist") / name, artifacts / name)
    script = root / "works/scripts/verify_distribution.py"
    text = script.read_text()
    needle = "assert result.returncode == 0, result.stderr"
    assert needle in text
    script.write_text(
        text.replace(needle, "assert result.returncode == 0, result.stdout + result.stderr")
    )
    result = subprocess.run(
        [sys.executable, "scripts/verify_distribution.py"],
        cwd=root / "works",
        capture_output=True,
        text=True,
        timeout=120,
    )
    (probe / f"{label}-distribution.log").write_text(result.stdout + result.stderr)
    print(
        json.dumps({"exit": result.returncode, "native_executions": 0, "isolated_snapshot": True})
    )
    raise SystemExit(result.returncode)
