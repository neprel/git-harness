"""Reverse only approved cycle fixture OS/timing edits; compare whole execution AST."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "3ff197ffd33409d231e7f8949be6e265bd184032"


def expression(value):
    return ast.parse(value, mode="eval").body


def old(relative):
    return ast.parse(subprocess.check_output(["git", "show", f"{BASE}:works/{relative}"], cwd=ROOT))


def dump(tree):
    return ast.dump(tree, include_attributes=False)


class Controller(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        return None if node.module == "tests.support.acceptance" else node

    def visit_FunctionDef(self, node):
        if node.name in {"remaining", "operation_deadline", "positive_timeout"}:
            return None
        if node.name == "cli":
            assert len(node.body) >= 3 and all(isinstance(n, ast.If) for n in node.body[:2])
            node.body = node.body[2:]
            assert node.args.kw_defaults == [None] or dump(node.args.kw_defaults[0]) == dump(
                expression("None")
            )
            node.args.kw_defaults = [ast.Constant(value=15)]
        if node.name == "run":
            assert [ast.unparse(n.targets[0]) for n in node.body[:2]] == [
                "self.timing",
                "self.deadline",
            ]
            node.body = node.body[2:]
        return self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Attribute) and node.func.attr == "positive_timeout":
            assert not node.args and not node.keywords
            return ast.Constant(value=3)
        if isinstance(node.func, ast.Attribute) and node.func.attr == "operation_deadline":
            assert len(node.args) == 2 and not node.keywords
            if ast.unparse(node.args[0]) == "self.timing['startup']":
                return expression("min(self.deadline, time.monotonic() + 55)")
            return self.visit(node.args[1])
        if isinstance(node.func, ast.Name) and node.func.id == "seed_source":
            node.keywords = [key for key in node.keywords if key.arg != "timeout"]
        return self.generic_visit(node)

    def visit_If(self, node):
        if (
            len(node.body) == 1
            and isinstance(node.body[0], ast.Assign)
            and ast.unparse(node.body[0].targets[0]) == "until"
            and "self.timing" in ast.unparse(node.body[0].value)
        ):
            return None
        if ast.unparse(node.test) == "sys.platform == 'darwin'":
            assert len(node.body) == 1 and "path.resolve()" in ast.unparse(node)
            return None
        return self.generic_visit(node)

    def visit_IfExp(self, node):
        if (
            ast.unparse(node.test) == "getattr(self, 'timing', None)"
            and ast.unparse(node.orelse) == "15"
        ):
            return ast.Constant(value=15)
        return self.generic_visit(node)

    def visit_Assert(self, node):
        if (
            isinstance(node.test, ast.BoolOp)
            and isinstance(node.test.op, ast.Or)
            and "platform.machine()" in ast.unparse(node.test)
        ):
            assert "platform.machine()" in ast.unparse(node.test) and "'darwin'" in ast.unparse(
                node.test
            )
            node.test = node.test.values[0]
        return self.generic_visit(node)


class Profiles(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        if node.name != "seed_source":
            return node
        assert node.args.kwonlyargs[-1].arg == "timeout" and node.args.kw_defaults[-1].value == 10
        node.args.kwonlyargs.pop()
        node.args.kw_defaults.pop()
        return self.generic_visit(node)

    def visit_Name(self, node):
        return ast.Constant(value=10) if node.id == "timeout" else node


class Capsule(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        return None if node.module == "tests.support.acceptance" else node

    def visit_Assign(self, node):
        target = ast.unparse(node.targets[0])
        if target in {"mac", "private", "pin_path"}:
            return None
        return self.generic_visit(node)

    def visit_Assert(self, node):
        if isinstance(node.test, ast.BoolOp) and ast.unparse(node.test.values[-1]) == "mac":
            node.test = node.test.values[0]
            node.msg = ast.Constant(
                value="private Linux ARM Docker required before any native lookup"
            )
        return self.generic_visit(node)

    def visit_If(self, node):
        if ast.unparse(node.test) == "mac":
            assert len(node.body) == 1 and (
                "manifest_path" in ast.unparse(node) or "network_observation" in ast.unparse(node)
            )
            return None
        return self.generic_visit(node)

    def visit_Name(self, node):
        if node.id == "pin_path":
            return expression("source / 'tests/native/antigravity/pin.json'")
        if node.id == "private":
            return expression("Path(directory)")
        return node

    def visit_IfExp(self, node):
        if ast.unparse(node.test) == "mac":
            return self.visit(node.orelse)
        if ast.unparse(node.test) == "observe_startup or observe_opencode or observe_codex":
            assert ast.unparse(node.body) == "420"
            return ast.Constant(value=420)
        return self.generic_visit(node)

    def visit_Call(self, node):
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "str"
            and len(node.args) == 1
            and ast.unparse(node.args[0]) == "private"
        ):
            return ast.Name(id="directory", ctx=ast.Load())
        return self.generic_visit(node)


class Support(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        return None if node.name == "cycle_timing" else node


class Runner(ast.NodeTransformer):
    def visit_If(self, node):
        if ast.unparse(node.test) == "not args.isolation_only and args.suite == 'cycle'":
            assert len(node.body) == 2 and isinstance(node.body[0], ast.ImportFrom)
            assert node.body[0].module == "tests.support.acceptance"
            return None
        return self.generic_visit(node)


results = {}
for relative, transform in [
    ("tests/native/cycle_controller.py", Controller),
    ("tests/native/cycle_profiles.py", Profiles),
    ("tests/native/test_cross_harness_cycle.py", Capsule),
    ("tests/support/acceptance.py", Support),
    ("scripts/run_native.py", Runner),
]:
    before = old(relative)
    after = ast.parse((ROOT / "works" / relative).read_text())
    if relative.endswith("cycle_controller.py"):
        before_diag = {
            n.name: dump(n)
            for n in ast.walk(before)
            if isinstance(n, ast.FunctionDef) and n.name.startswith("observe_")
        }
        after_diag = {
            n.name: dump(n)
            for n in ast.walk(after)
            if isinstance(n, ast.FunctionDef) and n.name.startswith("observe_")
        }
        assert before_diag == after_diag
    restored = transform().visit(copy.deepcopy(after))
    if dump(before) != dump(restored):
        # Only own fixture AST, outside Git; no upstream snapshot or Native data.
        Path("/tmp/task028-cycle-before-ast.data").write_text(ast.unparse(before))
        Path("/tmp/task028-cycle-restored-ast.data").write_text(ast.unparse(restored))
        raise AssertionError(relative)
    results[relative] = "whole execution AST equals baseline after approved OS/timing reversal"

workflow_path = ".github/workflows/_native-acceptance.yml"
before = json.loads(subprocess.check_output(["git", "show", f"{BASE}:{workflow_path}"], cwd=ROOT))
after = json.loads((ROOT / workflow_path).read_text())
assert before["jobs"]["native-acceptance"]["timeout-minutes"] == 90
assert after["jobs"]["native-acceptance"]["timeout-minutes"] == 110
after["jobs"]["native-acceptance"]["timeout-minutes"] = 90
assert before == after
for relative in [
    "works/src",
    "works/tests/native/cycle_provider.py",
    "works/tests/native/cycle_protocol.py",
    "works/tests/native/cycle_wire.json",
    "works/tests/native/acceptance.json",
    "works/tests/support/native_isolation.py",
    "works/tests/support/workspace.py",
    "works/tests/support/offline_provider.py",
    "works/tests/native/claude",
    "works/tests/native/codex",
    "works/tests/native/antigravity",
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
            "unmapped_diagnostic_execution_AST_unchanged": True,
            "whole_workflow_only_Linux_watchdog90_to110": True,
            "runtime_protocol_provider_oracles_pins_components_unchanged": True,
        },
        indent=2,
    )
)
