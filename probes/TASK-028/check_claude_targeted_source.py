"""Reverse only targeted optional observations; preserve complete original execution."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "e4e1a673f231d657b592ca58fd3a1724266f727d"


def source(relative):
    return ast.parse(subprocess.check_output(["git", "show", f"{BASE}:works/{relative}"], cwd=ROOT))


def dump(node):
    return ast.dump(node, include_attributes=False)


class Fixture(ast.NodeTransformer):
    def __init__(self, ordinary):
        self.ordinary = ordinary

    def visit_ImportFrom(self, node):
        if node.module == "tests.native.claude.failure_projection":
            return None
        if self.ordinary and node.module == "contextlib":
            assert [name.name for name in node.names] == ["suppress"]
            return None
        return node

    def visit_FunctionDef(self, node):
        if node.name == "project_failed_metadata":
            return None
        if self.ordinary and node.name == "pending_launch":
            assert len(node.body) == 1 and isinstance(node.body[0], ast.Try)
            wrapper = node.body[0]
            assert len(wrapper.handlers) == 1 and not wrapper.orelse and not wrapper.finalbody
            assert isinstance(wrapper.handlers[0].body[-1], ast.Raise)
            assert wrapper.handlers[0].body[-1].exc is None
            node.body = wrapper.body
        node = self.generic_visit(node)
        if self.ordinary and node.name == "startup_pending":
            # Temporary result merely carries the exact original one call past
            # an optional observe; no other statement is allowed between them.
            def restore(body):
                output = []
                index = 0
                while index < len(body):
                    item = body[index]
                    if (
                        isinstance(item, ast.Assign)
                        and len(item.targets) == 1
                        and ast.unparse(item.targets[0]) == "pending"
                    ):
                        assert ast.unparse(item.value) == "self.pending_launch()"
                        following = body[index + 1]
                        assert (
                            isinstance(following, ast.Return)
                            and ast.unparse(following.value) == "pending"
                        )
                        output.append(ast.Return(value=item.value))
                        index += 2
                    else:
                        output.append(item)
                        index += 1
                return output

            node.body = restore(node.body)
            for item in ast.walk(node):
                if isinstance(item, (ast.ExceptHandler, ast.If)):
                    item.body = restore(item.body)
                if isinstance(item, ast.ExceptHandler) and isinstance(item.type, ast.Tuple):
                    assert (
                        ast.unparse(item.type) == "(OSError, ValueError, KeyError, GitHarnessError)"
                    )
                    item.type = ast.Name(id="GitHarnessError", ctx=ast.Load())
                if (
                    isinstance(item, ast.If)
                    and isinstance(item.test, ast.BoolOp)
                    and ast.unparse(item.test.values[0]) == "not isinstance(error, GitHarnessError)"
                ):
                    assert len(item.test.values) == 2 and isinstance(item.test.op, ast.Or)
                    item.test = item.test.values[1]
        return node

    def visit_Expr(self, node):
        if (
            self.ordinary
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
            and node.value.func.id == "observe"
        ):
            return None
        return self.generic_visit(node)

    def visit_Assign(self, node):
        if len(node.targets) == 1 and ast.unparse(node.targets[0]) in {
            "self._failure_native",
            "self._failure_frame",
        }:
            assert isinstance(node.value, ast.Constant) and node.value.value is None
            return None
        return self.generic_visit(node)

    def visit_With(self, node):
        if len(node.body) == 1:
            item = node.body[0]
            if (
                isinstance(item, ast.Assign)
                and ast.unparse(item.targets[0]) == "self._failure_native"
            ):
                assert "native.owner.process.pid" in ast.unparse(item.value)
                return None
            if (
                isinstance(item, ast.Expr)
                and isinstance(item.value, ast.Call)
                and isinstance(item.value.func, ast.Attribute)
                and item.value.func.attr == "project_failed_metadata"
            ):
                return None
        return self.generic_visit(node)

    def visit_Dict(self, node):
        keep = [
            (key, value)
            for key, value in zip(node.keys, node.values, strict=True)
            if not (
                key is None
                and isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id == "frame_facts"
            )
        ]
        node.keys = [key for key, _ in keep]
        node.values = [value for _, value in keep]
        return self.generic_visit(node)

    def visit_If(self, node):
        if (
            self.ordinary
            and ast.unparse(node.test) == "sys.platform == 'darwin'"
            and "self._failure_frame = frame_facts" in ast.unparse(node)
        ):
            assert len(node.body) == 1 and isinstance(node.body[0], ast.With)
            return None
        if (
            not self.ordinary
            and ast.unparse(node.test)
            == "self.report.get('result') == 'failed' and sys.platform == 'darwin'"
        ):
            assert len(node.body) == 1 and isinstance(node.body[0], ast.With) and not node.orelse
            assert "metadata_facts" in ast.unparse(node) and "self.view.pid" in ast.unparse(node)
            return None
        return self.generic_visit(node)


results = {}
for relative, ordinary in [
    ("tests/native/claude/controller.py", True),
    ("tests/native/claude/import_controller.py", True),
    ("tests/native/claude/channel_controller.py", False),
]:
    before = source(relative)
    after = ast.parse((ROOT / "works" / relative).read_text())
    if not ordinary:
        block = next(
            node
            for node in ast.walk(after)
            if isinstance(node, ast.If)
            and ast.unparse(node.test)
            == "self.report.get('result') == 'failed' and sys.platform == 'darwin'"
        )
        parent = next(
            node
            for node in ast.walk(after)
            if isinstance(getattr(node, "body", None), list) and block in node.body
        )
        position = parent.body.index(block)
        assert ast.unparse(parent.body[position - 1]) == "frame = self.view.screen()"
        assert "last-frame.txt" in ast.unparse(parent.body[position + 1])
        assert "forced_fixture_cleanup" in ast.unparse(after)
    restored = Fixture(ordinary).visit(copy.deepcopy(after))
    if dump(before) != dump(restored):
        Path("/tmp/task028-targeted-before.data").write_text(ast.unparse(before))
        Path("/tmp/task028-targeted-restored.data").write_text(ast.unparse(restored))
        raise AssertionError(relative)
    results[relative] = "whole execution AST equals baseline after optional projection reversal"


class Runner(ast.NodeTransformer):
    def visit_For(self, node):
        if ast.unparse(node.target) == "(key, maximum)":
            assert isinstance(node.iter, ast.Tuple)
            node.iter.elts = [
                item
                for item in node.iter.elts
                if item.elts[0].value
                in {
                    "selection_error_at_call",
                    "selection_reject_predicate",
                    "selection_error_group",
                    "wait_call_line",
                }
            ]
        elif (
            ast.unparse(node.target) == "key"
            and isinstance(node.iter, ast.Tuple)
            and any(
                isinstance(item, ast.Constant) and item.value == "selection_observed"
                for item in node.iter.elts
            )
        ):
            node.iter.elts = [
                item
                for item in node.iter.elts
                if item.value in {"selection_missing_file_cause", "selection_observed"}
            ]
        return self.generic_visit(node)

    def visit_IfExp(self, node):
        if (
            isinstance(node.body, ast.Constant)
            and node.body.value == 0
            and isinstance(node.orelse, ast.Constant)
            and node.orelse.value == 1
        ):
            assert "composer_prompt_length" in ast.unparse(node.test)
            return ast.Constant(value=1)
        return self.generic_visit(node)


relative = "scripts/run_native.py"
assert dump(source(relative)) == dump(
    Runner().visit(ast.parse((ROOT / "works" / relative).read_text()))
)
results[relative] = "whole runner AST equals baseline after closed allowlist extension reversal"
helper = ast.parse((ROOT / "works/tests/native/claude/failure_projection.py").read_text())
calls = [ast.unparse(node.func) for node in ast.walk(helper) if isinstance(node, ast.Call)]
for call in ["os.open", "os.fstat", "os.read", "os.close"]:
    assert calls.count(call) == 1
assert not any(
    any(
        word in call
        for word in ["_process", "subprocess", "hashlib", "glob", "iterdir", "listdir", "monotonic"]
    )
    for call in calls
)
for relative in [
    "works/src",
    ".github/workflows",
    "works/tests/support",
    "works/tests/native/claude/capsule.py",
    "works/tests/native/claude/channel_capsule.py",
    "works/tests/native/claude/import_capsule.py",
    "works/tests/native/claude/owned_probe_observer.py",
    "works/tests/native/codex",
    "works/tests/native/cycle_controller.py",
    "works/tests/native/cycle_provider.py",
]:
    subprocess.run(
        ["git", "diff", "--exit-code", BASE, "--", relative],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
print(
    json.dumps(
        {
            "base": BASE,
            "execution_preserved": results,
            "Channels_projection_after_existing_frame_before_existing_cleanup": True,
            "known_file_helper_IO_counts": {
                call: calls.count(call) for call in ["os.open", "os.fstat", "os.read", "os.close"]
            },
            "new_Native_process_query_scan_hash_clock_calls": 0,
            "runtime_workflow_capsule_budgets_oracles_support_unchanged": True,
        },
        indent=2,
    )
)
