"""Verify the entire native module differs only by authorized Darwin env read."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "03f0ecf5"
path = "works/src/git_harness/harnesses/pi/native.py"
old = subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT).decode()
module = ast.parse((ROOT/path).read_text())
removed = []
body = []
for node in module.body:
    if isinstance(node, ast.Import) and len(node.names) == 1 and node.names[0].name in {"ctypes", "sys"}:
        continue
    if isinstance(node, ast.FunctionDef) and node.name in {"_procargs_environment", "_darwin_environment"}:
        removed.append(node.name)
        continue
    body.append(node)
assert set(removed) == {"_procargs_environment", "_darwin_environment"}
module.body = body
snapshot = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == "snapshot")
assignment = next(n for n in snapshot.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "environment" for t in n.targets))
assert ast.unparse(assignment.value) == "_darwin_environment(parent.pid) if platform.system() == 'Darwin' else parent.environ()"
assignment.value = ast.parse("parent.environ()", mode="eval").body
assert ast.dump(module, include_attributes=False) == ast.dump(ast.parse(old), include_attributes=False)
changed = subprocess.check_output(["git", "diff", "--name-only", BASE, "--", "works/src", "works/scripts", ".github/workflows", "works/tests/support", "works/tests/native"],cwd=ROOT).decode().splitlines()
assert changed == [path], changed
print(json.dumps({"result":"passed", "base":BASE,
                  "entire_native_module_execution_AST_restored":True,
                  "Linux_environ_call_and_all_other_snapshot_fields_unchanged":True,
                  "same_six_selected_keys_and_full_resnapshot_unchanged":True,
                  "all_other_product_fixture_runner_workflow_bytes_unchanged":True,
                  "native_client_invocations":0},indent=2))
