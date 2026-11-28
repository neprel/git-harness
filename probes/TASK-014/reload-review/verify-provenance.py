"""Read immutable probe/source objects and verify independent replay provenance."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path


def blob(path, revision="3c88622"):
    return subprocess.check_output(["git", "show", revision + ":" + path])


base = "probes/TASK-014/"
script = blob(base + "native-reload-diagnostic-exact.py")
tree = ast.parse(script)
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "write_text" and node.args and isinstance(node.args[0], ast.Constant):
        target = ast.unparse(node.func.value)
        name = {"Path('/tmp/pty-controller.py')": "pty-lifecycle-controller.py", "directory / 'git-harness.ts'": "recorder-lifecycle.ts"}.get(target)
        if name:
            assert ast.literal_eval(node.args[0]).encode() == blob(base + name)
modules = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "EXPECTED_MODULES" for t in node.targets))
assert len(modules) == 165
for path, expected in modules.items():
    assert hashlib.sha256(blob(base + "npm-source/" + path)).hexdigest() == expected
sources = json.loads(blob(base + "exact-source-verification.json"))
for record in sources["files"]:
    data = blob(base + "native-source/" + record["path"])
    assert hashlib.sha256(data).hexdigest() == record["sha256"]
    assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == record["git_blob"]
foundation = blob("works/tests/support/native_isolation.py", "a65334f")
assert hashlib.sha256(foundation).hexdigest() == "60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950"
driver = json.loads(blob(base + "native-reload-diagnostic/driver.json"))
assert hashlib.sha256(script).hexdigest() == driver["script_sha256"]
assert hashlib.sha256(blob(base + "run-native-probe.py")).hexdigest() == driver["driver_sha256"]
root = Path(__file__).resolve().parent
assert json.loads((root / "replay/driver.json").read_text()) == driver
print(json.dumps({"checkpoint": "3c88622", "script_sha256": driver["script_sha256"], "embedded_controller_extension_match": True, "verified_root_js_modules": len(modules), "verified_source_files": len(sources["files"]), "source_commit": sources["commit"], "foundation_sha256": hashlib.sha256(foundation).hexdigest(), "independent_driver_matches": True, "image_source": driver["source"]}, indent=2))
