"""Remove only optional progress operations; require the whole old execution AST."""

import ast
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "1d48a0d1a54102a5496fc85a8ef3e7ec5799228c"


class OriginalExecution(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        if node.module in {"tests.support.codex_progress", "contextlib"}:
            return None
        return node

    def visit_Expr(self, node):
        if (
            isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
            and node.value.func.id == "checkpoint"
        ):
            return None
        return self.generic_visit(node)

    def visit_Assign(self, node):
        if any(isinstance(target, ast.Name) and target.id == "progress" for target in node.targets):
            assert isinstance(node.value, ast.List) and not node.value.elts
            return None
        return self.generic_visit(node)

    def visit_If(self, node):
        if isinstance(node.test, ast.Name) and node.test.id == "progress":
            assert len(node.body) == 1 and isinstance(node.body[0], ast.Assign)
            return None
        return self.generic_visit(node)

    def visit_Try(self, node):
        if len(node.finalbody) == 1 and isinstance(node.finalbody[0], ast.Expr):
            value = node.finalbody[0].value
            if (
                isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id == "checkpoint"
            ):
                assert not node.handlers and not node.orelse
                return [result for item in node.body if (result := self.visit(item)) is not None]
        if (
            len(node.body) == 1
            and isinstance(node.body[0], ast.Assign)
            and isinstance(node.body[0].value, ast.Call)
            and ast.unparse(node.body[0].value.func) == "owned.capture"
        ):
            assert len(node.handlers) == 1 and not node.orelse and not node.finalbody
            handler = node.handlers[0]
            assert (
                ast.unparse(handler.type)
                == "(IsolationUnavailable, OSError, subprocess.TimeoutExpired, ValueError)"
            )
            assert len(handler.body) == 2 and isinstance(handler.body[-1], ast.Raise)
            assert handler.body[-1].exc is None
            assert isinstance(handler.body[0], ast.If)
            assert "recover" in ast.unparse(handler.body[0])
            return node.body
        return self.generic_visit(node)


results = {}
for relative in [
    "scripts/run_native.py",
    "tests/native/codex/controller.py",
    "tests/native/codex/capsule.py",
]:
    before = ast.parse(
        subprocess.check_output(["git", "show", f"{BASE}:works/{relative}"], cwd=ROOT)
    )
    after = ast.parse((ROOT / "works" / relative).read_text())
    restored = OriginalExecution().visit(after)
    assert ast.dump(before, include_attributes=False) == ast.dump(
        restored, include_attributes=False
    ), relative
    results[relative] = "whole execution AST identical after removing optional progress operations"

# Runtime, deadlines, workflow, selection, provider and all other helpers are unchanged.
for relative in [
    "works/src",
    ".github/workflows",
    "works/tests/support/acceptance.py",
    "works/tests/support/native_isolation.py",
    "works/tests/support/workspace.py",
    "works/tests/support/offline_provider.py",
    "works/tests/native/test_codex.py",
    "works/tests/native/codex/exporter.py",
    "works/tests/native/codex/protocol.py",
]:
    subprocess.run(
        ["git", "diff", "--exit-code", BASE, "--", relative],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
print(
    json.dumps(
        {"execution_preserved": results, "runtime_budgets_workflow_oracles_unchanged": True},
        indent=2,
    )
)
