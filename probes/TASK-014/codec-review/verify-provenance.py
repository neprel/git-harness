"""Verify immutable codec/native-evidence/fixture bindings without native execution."""
import ast
import hashlib
import json
import subprocess


def blob(path, revision="50d6fff"):
    return subprocess.check_output(["git", "show", revision + ":" + path])


base = "probes/TASK-014/"
script = blob(base + "native-history-hardened-exact.py")
tree = ast.parse(script)
codec = blob("works/src/git_harness/harnesses/pi/history.py", "1c8cc22")
embedded = next(ast.literal_eval(n.args[0]).encode() for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "write_text" and ast.unparse(n.func.value) == "Path('/workspace/works/src/git_harness/harnesses/pi/history.py')")
assert codec == embedded
digest = hashlib.sha256(codec).hexdigest()
driver = json.loads(blob(base + "native-history-hardened/driver.json"))
assert hashlib.sha256(script).hexdigest() == driver["script_sha256"]
assert hashlib.sha256(blob(base + "run-native-probe.py")).hexdigest() == driver["driver_sha256"]
report = json.loads(blob(base + "native-history-hardened/report.json"))
assert report["codec_sha256"] == digest and report["result"] == "passed"
modules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "EXPECTED_MODULES" for t in n.targets))
for path, expected in modules.items():
    assert hashlib.sha256(blob(base + "npm-source/" + path)).hexdigest() == expected
manifest = json.loads(blob("works/tests/fixtures/pi-0.80.6/history-manifest.json"))
for record in manifest["files"]:
    raw = blob(record["source"])
    assert hashlib.sha256(raw).hexdigest() == record["source_sha256"]
    rows = [json.loads(line) for line in raw.splitlines()]
    rows[0]["cwd"] = "/fixture/work"
    normalized = b"".join(json.dumps(row, separators=(",", ":")).encode() + b"\n" for row in rows)
    actual = blob("works/tests/fixtures/pi-0.80.6/" + record["file"])
    assert normalized == actual
    assert hashlib.sha256(actual).hexdigest() == record["sha256"]
assert manifest["codec_sha256"] == "fceed824558784a5c7657eb497556191cb2953045bc55c3ac8ffa4e5c0527e6f"
print(json.dumps({"product": "1c8cc22", "evidence": "50d6fff", "codec_sha256": digest, "native_script_sha256": driver["script_sha256"], "base_source": driver["source"], "verified_root_js_modules": len(modules), "verified_fixture_transformations": len(manifest["files"]), "fixture_original_codec": manifest["codec_sha256"], "native_replay_performed_by_reviewer": False}, indent=2))
