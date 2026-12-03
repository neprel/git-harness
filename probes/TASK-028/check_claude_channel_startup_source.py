"""Reverse ONLY selected startup composition; compare all original server AST."""

import ast
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "821341a5"
PATH = "works/src/git_harness/harnesses/claude/channel_server.py"
before_bytes = subprocess.check_output(["git", "show", f"{BASE}:{PATH}"], cwd=ROOT)
after_bytes = (ROOT / PATH).read_bytes()
before, after = ast.parse(before_bytes), ast.parse(after_bytes)
serve = next(node for node in after.body if isinstance(node, ast.FunctionDef) and node.name == "serve")
assert ast.unparse(serve.body[2]) == "budget = Budget(2 * timeout)"
assert ast.unparse(serve.body[3]) == "startup_deadline = budget.deadline + timeout"
serve.body[2] = ast.parse("budget = Budget(timeout)").body[0]
del serve.body[3]
wrapper = serve.body[3]
assert isinstance(wrapper, ast.Try)
assert ast.unparse(wrapper.body[1]) == "if stopped.is_set():\n    return"
assert ast.unparse(wrapper.body[2]) == "budget.remaining()"
assert ast.unparse(wrapper.body[3]) == "budget = Budget(timeout)"
assert ast.unparse(wrapper.body[4]) == "budget.deadline = min(budget.deadline, startup_deadline)"
del wrapper.body[1:5]
assert ast.dump(before, include_attributes=False) == ast.dump(after, include_attributes=False)
changed = subprocess.check_output(["git", "diff", BASE, "--name-only", "--",
    "works/src", ".github", "works/tests/native", "works/tests/support"], cwd=ROOT, text=True).splitlines()
assert changed == [PATH], changed
wire = "works/src/git_harness/harnesses/claude/channel_wire.py"
wire_bytes = (ROOT / wire).read_bytes()
assert wire_bytes == subprocess.check_output(["git", "show", f"{BASE}:{wire}"], cwd=ROOT)
print(json.dumps(dict(baseline=BASE, server_whole_original_AST_restored=True,
    server_before_sha256=hashlib.sha256(before_bytes).hexdigest(),
    server_after_sha256=hashlib.sha256(after_bytes).hexdigest(),
    wire_byte_identical=True, wire_sha256=hashlib.sha256(wire_bytes).hexdigest(),
    only_runtime_workflow_fixture_support_change=changed,
    original_capture_publish_retry_ingress_main_EOF_shutdown_AST_unchanged=True), indent=2))
