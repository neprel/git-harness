"""Verify probe source and independent baseline replay without executing clients."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path


def blob(path):
    return subprocess.check_output(["git", "show", "b433be6:probes/TASK-013/" + path])


script = blob("native-peer-bound-exact.py")
files = {
    "Path('/workspace/works/tests/support/native_isolation.py')": subprocess.check_output(["git", "show", "35c8e36:works/tests/support/native_isolation.py"]),
    "Path('/tmp/peer_client.py')": blob("peer-bound/peer_client.py"),
    "Path('/tmp/pty-tui-controller.py')": blob("peer-bound/phase-controller.py"),
    "Path('/tmp/server-views-controller.py')": blob("peer-bound/control.py"),
    "directory / 'tui.ts'": blob("peer-bound/peer-plugin.ts"),
}
seen = {}
for node in ast.walk(ast.parse(script)):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "write_text":
        key = ast.unparse(node.func.value)
        if key in files:
            data = ast.literal_eval(node.args[0]).encode()
            assert data == files[key]
            seen[key] = hashlib.sha256(data).hexdigest()
assert seen.keys() == files.keys()
driver = json.loads(blob("native-peer-bound/driver.json"))
assert hashlib.sha256(script).hexdigest() == driver["script_sha256"]
assert hashlib.sha256(blob("run-native-probe.py")).hexdigest() == driver["driver_sha256"]
root = Path(__file__).resolve().parent
assert json.loads((root / "exact-replay/driver.json").read_text()) == driver
for name in ["peer_client.py", "phase-controller.py", "control.py", "prepare-control.py", "prepare-plugin.py", "prepare-phase-controller.py"]:
    compile(blob("peer-bound/" + name), name, "exec")
print(json.dumps({"revision": "b433be6", "script_sha256": driver["script_sha256"], "embedded_overlays_match": seen, "driver_sha256": driver["driver_sha256"], "base_source": driver["source"], "compiled_probe_modules": 6, "independent_driver_matches": True}, indent=2))
