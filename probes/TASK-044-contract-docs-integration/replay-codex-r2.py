"""Replay unchanged existing case with the corrected installed wheel, offline."""

import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WHEEL = Path("/tmp/task044-codex-r2-wheel/git_harness-1.0.0-py3-none-any.whl")
REPO = ROOT.parents[1]
with zipfile.ZipFile(WHEEL) as archive:
    matches = {}
    for name in archive.namelist():
        if name.startswith("git_harness/") and not name.endswith("/"):
            data = archive.read(name)
            assert data == (REPO / "works/src" / name).read_bytes(), name
            matches[name] = hashlib.sha256(data).hexdigest()
    assert len(matches) >= 100
source = {"wheel": str(WHEEL), "sha256": hashlib.sha256(WHEEL.read_bytes()).hexdigest(), "installed_source": matches}
(ROOT / "linux-r2-wheel.json").write_text(json.dumps(source, indent=2) + "\n")
argv = json.loads((ROOT / "linux-r1-active-case.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-codex-r2"
index = argv.index("git-harness-task044-latest:r1")
argv = argv[:index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/replay-entry.py"]
entry = ROOT / "replay-entry.py"
entry.write_text('''import os, subprocess
subprocess.run(["/usr/local/bin/uv", "pip", "install", "--python", ".venv/bin/python", "--offline", "--no-deps", "--reinstall", "/tmp/candidate.whl"], check=True)
os.execv("/usr/local/bin/uv", ["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "codex", "--suite", "acceptance", "--report", "/tmp/native-r2.json"])
'''.replace('"/tmp/candidate.whl"', '"/tmp/git_harness-1.0.0-py3-none-any.whl"'))
container = subprocess.check_output(argv, text=True).strip()
try:
    for local, remote in [(entry, "/tmp/replay-entry.py"), (WHEEL, "/tmp/" + WHEEL.name)]:
        subprocess.run(["docker", "cp", str(local), container + ":" + remote], check=True)
    with (ROOT / "linux-r2-acceptance-codex.log").open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    subprocess.run(["docker", "cp", container + ":/tmp/native-r2.json", str(ROOT / "linux-r2-acceptance-codex.json")], check=True)
    (ROOT / "linux-r2-result.json").write_text(json.dumps({"argv": argv, "container": container, "exit": result.returncode, "wheel_sha256": source["sha256"], "unchanged_case": True}, indent=2) + "\n")
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
