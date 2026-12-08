"""One existing delivery case; capture controlled reply rows at its real predicate."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
argv = json.loads((ROOT / "linux-r3-result-antigravity.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-agy-render"
index = argv.index("git-harness-task044-latest:r3")
argv = argv[:index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/agy-render-entry.py"]
entry = ROOT / "agy-render-entry.py"
entry.write_text('''import os, json
from pathlib import Path
p = Path("tests/native/antigravity/controller.py")
s = p.read_text()
needle = "        rendered = rendered_trigger_reply(marker, frame)"
assert s.count(needle) == 1
s = s.replace(needle, needle + '\\n        if marker == wire.TIMER_REPLY:\\n            Path("/tmp/agy-timer-current.json").write_text(json.dumps({"rendered": rendered, "marker_present": marker in frame, "controlled_reply_rows": [line for line in frame.splitlines() if marker in line][:4], "frame_rows": len(frame.splitlines())}, indent=2))')
p.write_text(s)
import sys
sys.path.insert(0, str(Path.cwd()))
from tests.support import acceptance
original = acceptance.acceptance_nodes
def only_delivery(client):
    nodes = original(client)
    return [n for n in nodes if n.endswith("::test_existing_tui_native_delivery_and_triggers")]
acceptance.acceptance_nodes = only_delivery
import runpy,sys
sys.argv = ["scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "antigravity", "--suite", "acceptance", "--report", "/tmp/agy-render-report.json"]
runpy.run_path("scripts/run_native.py", run_name="__main__")
''')
container = subprocess.check_output(argv, text=True).strip()
subprocess.run(["docker", "cp", str(entry), container + ":/tmp/agy-render-entry.py"], check=True)
(ROOT / "agy-render-container.json").write_text(json.dumps({"container": container, "source": "linux-r3-source.json", "argv": argv, "diagnostic_only": True}, indent=2) + "\n")
with (ROOT / "agy-render.log").open("w") as log:
    result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
print(result.returncode)
