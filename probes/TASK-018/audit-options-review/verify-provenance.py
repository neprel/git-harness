"""Verify immutable foundation overlay and independent replay metadata."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path


def blob(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"])


base = "probes/TASK-013/"
script = blob("82ac539", base + "audit-foundation-options.py")
tree = ast.parse(script)
module = next(
    ast.literal_eval(node.value.args[0])
    for node in tree.body
    if isinstance(node, ast.Expr)
    and isinstance(node.value, ast.Call)
    and isinstance(node.value.func, ast.Attribute)
    and node.value.func.attr == "write_text"
)
data = blob("35c8e36", "works/tests/support/native_isolation.py")
assert data == module.encode()
digest = hashlib.sha256(data).hexdigest()
driver = json.loads(blob("82ac539", base + "audit-foundation-options/driver.json"))
assert hashlib.sha256(script).hexdigest() == driver["script_sha256"]
assert hashlib.sha256(blob("82ac539", base + "run-native-probe.py")).hexdigest() == driver["driver_sha256"]
root = Path(__file__).resolve().parent / "replay"
replayed = json.loads((root / "driver.json").read_text())
assert replayed == driver
report = json.loads((root / "report.json").read_text())
assert report["foundation_module_sha256"] == digest
assert report["result"] == "passed" and report["native_client_invocations"] == 0
options = [json.loads(line)["argv"] for line in (root / "effective-strace-options.jsonl").read_text().splitlines()]
assert len(options) == 25
assert all(a.count("-s") == 1 and a[a.index("-s") + 1] == "0" and a.count("-v") == 1 for a in options)
print(json.dumps({"module_sha256": digest, "exact_overlay_script_driver_match": True, "effective_option_invocations": len(options), "base_image_source": driver["source"]}, indent=2))
