"""Verify immutable socket probe components and independent replay metadata."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path


def blob(path):
    return subprocess.check_output(["git", "show", "da96ada:probes/TASK-014/" + path])


script = blob("native-socket-exact.py")
tree = ast.parse(script)
seen = []
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "write_text":
        name = {"Path('/tmp/pty-controller.py')": "pty-socket-controller.py", "directory / 'git-harness.ts'": "recorder-socket.ts"}.get(ast.unparse(node.func.value))
        if name:
            assert ast.literal_eval(node.args[0]).encode() == blob(name)
            seen.append(name)
assert len(seen) == 2
modules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "EXPECTED_MODULES" for t in n.targets))
for path, expected in modules.items():
    assert hashlib.sha256(blob("npm-source/" + path)).hexdigest() == expected
driver = json.loads(blob("native-socket/driver.json"))
assert driver["script_sha256"] == hashlib.sha256(script).hexdigest()
assert driver["driver_sha256"] == hashlib.sha256(blob("run-native-probe.py")).hexdigest()
root = Path(__file__).resolve().parent
assert json.loads((root / "replay/driver.json").read_text()) == driver
report = json.loads((root / "replay/report.json").read_text())
assert report["result"] == "passed" and report["provider_requests"] == 0
compile(blob("pty-socket-controller.py"), "immutable-controller", "exec")
print(json.dumps({"checkpoint": "da96ada", "script_sha256": driver["script_sha256"], "embedded_sources_match": seen, "verified_root_js_modules": len(modules), "image_source": driver["source"], "independent_driver_matches": True}, indent=2))
