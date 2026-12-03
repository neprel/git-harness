"""Reverse exactly five optional timeout facts, with no Native execution."""

import ast
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "e475fd3c"
FIELDS = {
    "timeout_command_kind": 2,
    "timeout_operation": 11,
    "timeout_limit_ms": 1_000_000,
    "timeout_caller_file": 3,
    "timeout_caller_line": 1_000_000,
}


def dump(tree):
    return ast.dump(tree, include_attributes=False)


def original(path):
    return subprocess.check_output(["git", "show", f"{BASE}:works/{path}"], cwd=ROOT)


class Reverse(ast.NodeTransformer):
    def __init__(self, projection):
        self.projection = projection
        self.removed = []

    def visit_Import(self, node):
        if self.projection and len(node.names) == 1 and node.names[0].name in {"math", "subprocess"}:
            self.removed.append("import:" + node.names[0].name)
            return None
        return node

    def visit_ImportFrom(self, node):
        if node.module == "tests.native.claude.failure_projection":
            assert [item.name for item in node.names] == [
                "frame_facts", "metadata_facts", "observe", "observe_timeout"
            ]
            node.names.pop()
            self.removed.append("import:observe_timeout")
        return node

    def visit_FunctionDef(self, node):
        if node.name == "observe_timeout":
            self.removed.append("function:observe_timeout")
            return None
        return self.generic_visit(node)

    def visit_With(self, node):
        if len(node.body) == 1 and isinstance(node.body[0], ast.Expr):
            call = node.body[0].value
            if isinstance(call, ast.Call) and ast.unparse(call.func) in {
                "observe_timeout", "base.observe_timeout"
            }:
                assert ast.unparse(node.items[0].context_expr) == "suppress(Exception)"
                assert ast.unparse(call) in {
                    "observe_timeout(scenario.state, error)",
                    "base.observe_timeout(scenario.state, error)",
                }
                assert len(node.items) == 1 and not node.items[0].optional_vars
                self.removed.append("optional:observe_timeout")
                return None
        return self.generic_visit(node)

    def visit_Tuple(self, node):
        if len(node.elts) == 2 and isinstance(node.elts[0], ast.Constant):
            key = node.elts[0].value
            if isinstance(key, str) and key in FIELDS:
                assert ast.literal_eval(node.elts[1]) == FIELDS[key]
                self.removed.append("field:" + key)
                return None
        return self.generic_visit(node)


results = {}
for path, expected in {
    "tests/native/claude/failure_projection.py": [
        "import:math", "import:subprocess", "function:observe_timeout"
    ],
    "tests/native/claude/controller.py": [
        "import:observe_timeout", "optional:observe_timeout"
    ],
    "tests/native/claude/import_controller.py": ["optional:observe_timeout"],
    "scripts/run_native.py": ["field:" + field for field in FIELDS],
}.items():
    before = ast.parse(original(path))
    after = ast.parse((ROOT / "works" / path).read_text())
    direct_before = sum(
        isinstance(node, ast.Call) and ast.unparse(node.func) == "subprocess.run"
        for node in ast.walk(before)
    )
    direct_after = sum(
        isinstance(node, ast.Call) and ast.unparse(node.func) == "subprocess.run"
        for node in ast.walk(after)
    )
    reverse = Reverse(path.endswith("failure_projection.py"))
    restored = reverse.visit(after)
    assert sorted(reverse.removed) == sorted(expected), (path, reverse.removed)
    assert dump(restored) == dump(before), path
    assert direct_before == direct_after
    results[path] = {
        "whole_original_ast_restored": True,
        "direct_subprocess_run_before": direct_before,
        "direct_subprocess_run_after": direct_after,
        "reversed": reverse.removed,
    }

# Product implementation, workflows, isolation support and all fixture files
# other than the three reviewed projection-only modules must be byte-identical.
changed = subprocess.check_output(
    ["git", "diff", "--name-only", BASE, "--", "works/src", ".github",
     "works/tests/support", "works/tests/native"], cwd=ROOT, text=True
).splitlines()
assert sorted(changed) == [
    "works/tests/native/claude/controller.py",
    "works/tests/native/claude/failure_projection.py",
    "works/tests/native/claude/import_controller.py",
], changed
print(json.dumps({"baseline": BASE, "results": results,
                  "runtime_workflow_support_and_other_fixtures_unchanged": True}, indent=2))
