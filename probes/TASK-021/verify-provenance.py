"""Read immutable Git objects only; no native client or user state access."""
import ast
import hashlib
import json
import subprocess


def blob(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"])


base = "probes/TASK-011/"
revision = "94d295b"
checked = []
for name in ["codex-0.165.0-writer-lock-source.json", "codex-0.165.0-shutdown-order-source2.json", "codex-source-0.165.0.json", "codex-0.165.0-runtime-source.json"]:
    records = json.loads(blob(revision, base + name))
    if isinstance(records, dict):
        records = records["files"]
    for record in records:
        if not all(key in record for key in ["path", "git_blob", "sha256"]):
            continue
        data = blob(revision, base + "codex-source/0.165.0/" + record["path"])
        assert hashlib.sha256(data).hexdigest() == record["sha256"]
        assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == record["git_blob"]
        checked.append(record["path"])

fault = "6d93c27"
driver = json.loads(blob(fault, base + "native-writer-directory-fault/driver.json"))
for name, field in [("native-writer-directory-fault.py", "script_sha256"), ("run-native-probe.py", "driver_sha256")]:
    assert hashlib.sha256(blob(fault, base + name)).hexdigest() == driver[field]
tree = ast.parse(blob(fault, base + "native-writer-directory-fault.py"))
controller = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "controller" for t in node.targets))
assert controller.encode() == blob(fault, base + "pty-writer-directory-fault-controller.py")
compile(controller, "immutable-controller", "exec")
assert blob(revision, "works/src/git_harness/harnesses/codex/adapter.py") == blob("86bf6f1", "works/src/git_harness/harnesses/codex/adapter.py")
print(json.dumps({"initial_checkpoint": revision, "fault_checkpoint": fault, "verified_source_files": checked, "fault_script_driver_and_embedded_controller_match": True}, indent=2))
