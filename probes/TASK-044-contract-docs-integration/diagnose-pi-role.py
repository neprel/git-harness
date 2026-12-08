"""Read only the unsupported native role/schema before the unchanged refusal."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
argv = json.loads((ROOT / "linux-r5-result-pi.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-pi-role"
index = argv.index("git-harness-task044-latest:r5")
argv = argv[:index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/pi-role-entry.py"]
entry = ROOT / "pi-role-entry.py"
entry.write_text('''import os
from pathlib import Path
from git_harness.harnesses.pi import history
p = Path(history.__file__)
s = p.read_text()
needle = '            raise HistoryConflict("Pi message role is unsupported")'
assert s.count(needle) == 1
injection = \'\'\'
            __import__("pathlib").Path("/tmp/pi-role.json").write_text(_dump({"role": role if isinstance(role, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,48}", role) else None, "message_keys": sorted(message), "entry_type": entry["type"], "content_kind": type(message.get("content")).__name__, "content_block_types": [b.get("type") for b in message.get("content", []) if isinstance(b, dict)] if isinstance(message.get("content"), list) else None}))
\'\'\'
p.write_text(s.replace(needle, injection + needle))
os.execv("/usr/local/bin/uv", ["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "pi", "--suite", "acceptance", "--report", "/tmp/pi-role-report.json"])
''')
container = subprocess.check_output(argv, text=True).strip()
try:
    subprocess.run(["docker", "cp", str(entry), container + ":/tmp/pi-role-entry.py"], check=True)
    with (ROOT / "pi-role.log").open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    for remote in ["pi-role.json", "pi-role-report.json"]:
        subprocess.run(["docker", "cp", container + ":/tmp/" + remote, str(ROOT / remote)], check=True)
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
    (ROOT / "pi-role-result.json").write_text(json.dumps({"source": "linux-r5-source.json", "argv": argv, "container": container, "diagnostic_only": True}, indent=2) + "\n")
