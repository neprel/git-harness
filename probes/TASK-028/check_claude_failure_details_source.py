"""Reverse only existing-error/result/frame scalar facts, no Native execution."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "52744174"


def old(path):
    return ast.parse(subprocess.check_output(["git", "show", f"{BASE}:works/{path}"], cwd=ROOT))


def current(path):
    return ast.parse((ROOT / "works" / path).read_text())


def dump(node):
    return ast.dump(node, include_attributes=False)


def function(tree, name):
    return next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)


results = {}
path = "src/git_harness/harnesses/claude/channel_server.py"
before, after = old(path), current(path)


class Runtime(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        if node.module == "pathlib":
            assert [alias.name for alias in node.names] == ["Path"]
            return None
        return node

    def visit_FunctionDef(self, node):
        if node.name == "_failure_details":
            return None
        return self.generic_visit(node)

    def visit_keyword(self, node):
        if node.arg is None:
            assert ast.unparse(node.value) == "_failure_details(error)"
            return None
        return self.generic_visit(node)


assert dump(Runtime().visit(after)) == dump(before)
results["whole_runtime_restored_only_closed_details_in_existing_optional_stderr_tag"] = True

path = "tests/native/claude/failure_projection.py"
before, after = old(path), current(path)
original = function(before, "observe_timeout")
helper = function(after, "_command_facts")
index = next(i for i, node in enumerate(original.body)
             if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "command")
body = copy.deepcopy(original.body[index+1])


class Rename(ast.NodeTransformer):
    def visit_Constant(self, node):
        if node.value in {"timeout_command_kind", "timeout_operation"}:
            node.value = node.value.removeprefix("timeout_")
        return node


assert dump(Rename().visit(body)) == dump(helper.body[1])
timeout = function(after, "observe_timeout")
update = next(i for i, node in enumerate(timeout.body) if isinstance(node, ast.Expr)
              and isinstance(node.value, ast.Call) and ast.unparse(node.value.func) == "facts.update")
assert ast.unparse(timeout.body[update]) == "facts.update({'timeout_' + key: value for key, value in _command_facts(error.cmd).items()})"
timeout.body[update:update+1] = copy.deepcopy(original.body[index:index+2])
parser = function(after, "channel_failure_facts")
schema = next(node for node in parser.body if isinstance(node, ast.Assign)
              and ast.unparse(node.targets[0]) == "schema")
assert {key: value for key, value in ast.literal_eval(schema.value).items()
        if key in {"code", "file", "line"}} == {"code": 4, "file": 12, "line": 1_000_000}
kept = [(key, value) for key, value in zip(schema.value.keys, schema.value.values, strict=True)
        if ast.literal_eval(key) not in {"code", "file", "line"}]
schema.value.keys, schema.value.values = map(list, zip(*kept, strict=True))
after.body = [node for node in after.body if not (isinstance(node, ast.FunctionDef)
             and node.name in {"_command_facts", "observe_cli"})]
assert dump(after) == dump(before)
results["whole_projection_restored_classifier_original_exact_and_parser_only_three_fields"] = True

path = "tests/native/claude/controller.py"
before, after = old(path), current(path)
selection = function(after, "managed_mcp_selection")
assert selection.args.args[-1].arg == "state" and ast.literal_eval(selection.args.defaults[-1]) is None
selection.args.args.pop()
selection.args.defaults.pop()
assert isinstance(selection.body[3], ast.If) and ast.unparse(selection.body[3].test) == "state is not None"
assert ast.unparse(selection.body[3].body[0].items[0].context_expr) == "suppress(Exception)"
del selection.body[3]


class Controller(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        if node.module == "tests.native.claude.failure_projection":
            node.names = [alias for alias in node.names if alias.name != "observe_cli"]
        return node

    def visit_With(self, node):
        if len(node.body) == 1 and isinstance(node.body[0], ast.Expr):
            call = node.body[0].value
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "observe_cli":
                assert ast.unparse(call) == "observe_cli(self.state, arguments, expected, result.returncode)"
                assert ast.unparse(node.items[0].context_expr) == "suppress(Exception)"
                return None
        return self.generic_visit(node)

    def visit_Call(self, node):
        if ast.unparse(node.func) == "managed_mcp_selection" and len(node.args) == 2:
            assert [ast.unparse(arg) for arg in node.args] == ["text", "state"]
            node.args.pop()
        return self.generic_visit(node)


assert dump(Controller().visit(after)) == dump(before)
results["whole_controller_restored_original_parser_gates_actions_cli_result_and_bounds"] = True

path = "scripts/run_native.py"
before, after = old(path), current(path)
expected = {"channel_failure_code": 4, "channel_failure_file": 12, "channel_failure_line": 1_000_000,
            "cli_command_kind": 2, "cli_operation": 11, "cli_expected_exit": 255, "cli_actual_exit": 255,
            "mcp_option_one_count": 40, "mcp_option_two_count": 40, "mcp_option_three_count": 40}


def numeric(tree):
    return next(node for node in ast.walk(function(tree, "emit_claude_failure_facts"))
                if isinstance(node, ast.For) and isinstance(node.target, ast.Tuple))


loop = numeric(after)
assert len(loop.iter.elts) == 33
assert {key: value for key, value in ast.literal_eval(loop.iter) if key in expected} == expected
original_low = next(node for node in ast.walk(numeric(before)) if isinstance(node, ast.IfExp))


class Emitter(ast.NodeTransformer):
    def visit_Tuple(self, node):
        if len(node.elts) == 2 and isinstance(node.elts[0], ast.Constant) and node.elts[0].value in expected:
            return None
        return self.generic_visit(node)

    def visit_IfExp(self, node):
        if isinstance(node.body, ast.UnaryOp) and ast.literal_eval(node.body) == -255:
            assert set(ast.literal_eval(node.test.comparators[0])) == {"cli_expected_exit", "cli_actual_exit"}
            assert set(ast.literal_eval(node.orelse.test.comparators[0])) == {
                "composer_prompt_length", "composer_lower_length", "mcp_option_one_count",
                "mcp_option_two_count", "mcp_option_three_count"}
            assert ast.literal_eval(node.orelse.body) == 0 and ast.literal_eval(node.orelse.orelse) == 1
            return copy.deepcopy(original_low)
        return self.generic_visit(node)


assert dump(Emitter().visit(after)) == dump(before)
results["whole_runner_restored_only_ten_bounded_fields_exit_signed_and_counts_zero"] = True
changed = subprocess.check_output(["git", "diff", BASE, "--name-only", "--", "works/src",
    "works/tests/native", "works/tests/support", ".github", "specs/current"], cwd=ROOT, text=True).splitlines()
assert sorted(changed) == sorted("works/" + path for path in (
    "src/git_harness/harnesses/claude/channel_server.py", "tests/native/claude/controller.py",
    "tests/native/claude/failure_projection.py")), changed
results["all_other_runtime_capsules_fixtures_deadlines_holds_workflows_specs_byte_identical"] = True
print(json.dumps(dict(baseline=BASE, numeric_schema=33, checks=results), indent=2))
