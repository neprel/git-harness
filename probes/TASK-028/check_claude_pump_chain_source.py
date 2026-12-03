"""Whole execution ASTs plus accepted Pi pump and bounded original traceback."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "84f9346c"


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
original = function(before, "_failure_details")
index = after.body.index(function(after, "_failure_details"))
after.body[index] = original
assert dump(after) == dump(before)
results["whole_runtime_original_AST_except_optional_existing_traceback_details"] = True


class Controller(ast.NodeTransformer):
    def visit_Import(self, node):
        if [item.name for item in node.names] == ["threading"]:
            return None
        return node

    def visit_FunctionDef(self, node):
        if node.name == "_with_pty_pump":
            return None
        return self.generic_visit(node)

    def visit_Call(self, node):
        if ast.unparse(node.func) == "_with_pty_pump":
            assert ast.unparse(node.args[0]) == "getattr(self, 'client', None)"
            assert ast.unparse(node.args[1]) == "_message_command"
            node.func = node.args[1]
            node.args = node.args[2:]
        return self.generic_visit(node)


path = "tests/native/claude/controller.py"
assert dump(Controller().visit(current(path))) == dump(old(path))
results["whole_controller_original_AST_except_positive_MESSAGE_PTY_service"] = True

pi = function(current("tests/native/pi/controller.py"), "_with_pty_pump")
expected = copy.deepcopy(pi)
expected.args.args.insert(0, ast.arg(arg="view"))
expected.args.kwarg = None
expected.body.insert(0, ast.parse("if view is None:\n    return callback(*arguments)").body[0])
for node in ast.walk(expected):
    if isinstance(node, ast.Constant) and node.value == "pi-fixture-call":
        node.value = "claude-fixture-call"
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "callback":
        node.keywords = []
    if isinstance(node, ast.While):
        node.body = ast.parse("if view.status is None and view.master >= 0:\n    view.pump()\nelse:\n    done.wait(0.02)").body
actual = function(current(path), "_with_pty_pump")
actual.body.pop(0)  # explanatory docstring only
assert dump(expected) == dump(actual)
results["accepted_Pi_worker_event_join_error_precedence_only_single_view_and_no_kwargs"] = True

path = "tests/native/claude/failure_projection.py"
before, after = old(path), current(path)
after.body[after.body.index(function(after, "_channel_tag"))] = function(before, "_channel_tag")
parser = function(after, "channel_failure_facts")
changed = 0
for node in ast.walk(parser):
    if isinstance(node, ast.Constant) and node.value == 2048:
        node.value = 256
        changed += 1
assert changed == 1
assert dump(after) == dump(before)
results["whole_projection_original_AST_except_closed_trace_tag_validation_and_2048B_tag_bound"] = True

changed = subprocess.check_output(["git", "diff", BASE, "--name-only", "--", "works/src", "works/tests/native", "works/tests/support", "works/scripts", ".github", "specs/current"], cwd=ROOT, text=True).splitlines()
assert sorted(changed) == sorted("works/" + path for path in ("src/git_harness/harnesses/claude/channel_server.py", "tests/native/claude/controller.py", "tests/native/claude/failure_projection.py")), changed
results["all_other_runtime_capsules_frames_inputs_parser_predicates_deadlines_holds_workflows_specs_exact"] = True
print(json.dumps({"baseline": BASE, "numeric_schema": 33, "boolean_schema": 34, "text_fields": 7,
                  "checks": results}, indent=2))
