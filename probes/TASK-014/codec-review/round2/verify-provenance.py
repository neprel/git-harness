"""Verify that native replay changes only the exact private codec overlay/hash."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path


def blob(revision, path):
    return subprocess.check_output(["git", "show", revision + ":" + path])


root = Path(__file__).resolve().parent
module = blob("39a821b", "works/src/git_harness/harnesses/pi/history.py")
digest = hashlib.sha256(module).hexdigest()
script = blob("50d6fff", "probes/TASK-014/native-history-hardened-exact.py").decode()
for node in ast.walk(ast.parse(script)):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "write_text" and ast.unparse(node.func.value) == "Path('/workspace/works/src/git_harness/harnesses/pi/history.py')":
        script = script.replace(ast.get_source_segment(script, node.args[0]), repr(module.decode()))
        break
else:
    raise AssertionError("missing base overlay")
script = script.replace("611b5d20911909335186c40c650eb3615856713855a369644bdabc3b5f181158", digest)
assert script.encode() == (root / "native-history-corrected.py").read_bytes()
driver = json.loads((root / "native-replay/driver.json").read_text())
assert driver["script_sha256"] == hashlib.sha256(script.encode()).hexdigest()
assert driver["driver_sha256"] == hashlib.sha256(blob("50d6fff", "probes/TASK-014/run-native-probe.py")).hexdigest()
assert driver["exit"] == 0 and driver["container_removed"]
report = json.loads((root / "native-replay/report.json").read_text())
assert report["codec_sha256"] == digest and report["result"] == "passed"
print(json.dumps({"product": "39a821b", "executor_evidence": "0825df7", "codec_sha256": digest, "native_script_sha256": driver["script_sha256"], "changes_limited_to_codec_overlay_and_hash": True, "base_source": driver["source"], "actual_branch_coverage": json.loads((root / "coverage.json").read_text())["totals"]["covered_branches"] / json.loads((root / "coverage.json").read_text())["totals"]["num_branches"] * 100}, indent=2))
