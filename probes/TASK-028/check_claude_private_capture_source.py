"""Whole-source reversibility and exact nonselected boundaries; no Native."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "5d77697a"


def dump(node):
    return ast.dump(node, include_attributes=False)


def old(path):
    return ast.parse(subprocess.check_output(["git", "show", f"{BASE}:works/{path}"], cwd=ROOT))


def current(path):
    return ast.parse((ROOT / "works" / path).read_text())


def expression(text):
    return ast.parse(text, mode="eval").body


def function(tree, name):
    return next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name)


class Server(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        if node.name in {"_failure", "_failure_type"}:
            return None
        if node.name in {"serve", "main"}:
            return self.generic_visit(node)
        return node

    def visit_Assign(self, node):
        targets = {part.id for target in node.targets for part in ast.walk(target) if isinstance(part, ast.Name)}
        if targets == {"arguments"}:
            assert ast.unparse(node.value) == "(binding, server.url, HARNESSES['claude'], HARNESSES)"
        if targets == {"remaining"}:
            assert ast.unparse(node.value) == "budget.remaining()"
        if targets <= {"phase", "site", "last_callback", "last_error", "callback", "arguments", "remaining"}:
            return None
        return self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.name == "error":
            node.name = None
        return self.generic_visit(node)

    def visit_With(self, node):
        if len(node.body) == 1 and isinstance(node.body[0], ast.Expr):
            call = node.body[0].value
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "_failure":
                assert ast.unparse(node.items[0].context_expr) == "suppress(Exception)"
                return None
        return self.generic_visit(node)

    def visit_If(self, node):
        if ast.unparse(node.test) == "callback":
            assert len(node.body) == 1 and isinstance(node.body[0], ast.Assign)
            return None
        return self.generic_visit(node)

    def visit_Call(self, node):
        if ast.unparse(node.func) == "channel_binding.publish":
            assert ast.unparse(node) == "channel_binding.publish(*arguments, remaining)"
            return expression('channel_binding.publish(binding, server.url, HARNESSES["claude"], HARNESSES, budget.remaining())')
        return self.generic_visit(node)

    def visit_While(self, node):
        node = self.generic_visit(node)
        if isinstance(node.test, ast.Constant) and node.test.value is True:
            assert len(node.body) == 2
            assert ast.unparse(node.body[0]) == "if wire.ready.wait(min(0.1, remaining)):\n    break"
            assert ast.unparse(node.body[1]) == "if stopped.is_set():\n    return"
            node.test = expression("not wire.ready.wait(min(0.1, budget.remaining()))")
            node.body = node.body[1:]
        return node


results = {}
path = "src/git_harness/harnesses/claude/channel_server.py"
before, after = old(path), current(path)
assert dump(Server().visit(after)) == dump(before)
results["whole_server_original_AST_restored_only_closed_local_diagnostics"] = True

path = "tests/native/claude/controller.py"
before, after = old(path), current(path)
cli_before, cli_after = function(before, "cli"), function(after, "cli")
assert dump(cli_after.body[0].value) == dump(cli_before.body[0].value.args[0])
assert ast.unparse(cli_after.body[1]) == "maximum = 8 if expected is None else TIMING['command']"
selected = cli_after.body[2]
assert ast.unparse(selected.test) == "expected == 0 and args[:1] == ('message',)"
assert ast.unparse(selected.body[0]) == "result = _message_command(arguments, self.remaining(self.deadline - self.started), self.output)"
assert ast.unparse(selected.orelse[0]) == "result = subprocess.run(arguments, capture_output=True, text=True, input='', timeout=self.remaining(maximum))"
assert dump(ast.Module(body=cli_after.body[3:], type_ignores=[])) == dump(ast.Module(body=cli_before.body[1:], type_ignores=[]))
cli_after.body = copy.deepcopy(cli_before.body)
helper = function(after, "_message_command")
calls = [node for node in ast.walk(helper) if isinstance(node, ast.Call) and ast.unparse(node.func) == "subprocess.run"]
assert len(calls) == 1
assert ast.unparse(calls[0]) == "subprocess.run(arguments, stdout=output, stderr=errors, text=True, input='', timeout=timeout)"
after.body = [node for node in after.body if node is not helper and not (
    isinstance(node, ast.Import) and len(node.names) == 1 and node.names[0].name in {"io", "tempfile"})]
assert dump(after) == dump(before)
results["whole_controller_restored_only_positive_MESSAGE_bound_and_root_spool"] = True
results["root_run_has_no_cwd_env_group_or_worker_cleanup_override"] = True

path = "tests/native/claude/failure_projection.py"
before, after = old(path), current(path)
after.body = [node for node in after.body if not (isinstance(node, ast.FunctionDef) and node.name == "channel_failure_facts")]
assert dump(after) == dump(before)
results["whole_projection_restored_only_one_known_file_closed_parser"] = True


class Capsule(ast.NodeTransformer):
    def __init__(self):
        self.configuration = None

    def visit_FunctionDef(self, node):
        if node.name == "_redirect_mcp":
            return None
        return self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module == "contextlib":
            assert [item.name for item in node.names] == ["suppress"]
            return None
        return node

    def visit_Assign(self, node):
        if len(node.targets) == 1 and ast.unparse(node.targets[0]) == "configuration":
            self.configuration = node.value
            return None
        return self.generic_visit(node)

    def visit_Call(self, node):
        if ast.unparse(node.func) == "HARNESSES['claude'].configure":
            assert ast.unparse(node.args[0]) == "configuration"
            node.args[0] = self.configuration
        return self.generic_visit(node)

    def visit_If(self, node):
        if ast.unparse(node.test) == "mac" and len(node.body) == 1 and isinstance(node.body[0], ast.Expr):
            assert ast.unparse(node.body[0]) == "_redirect_mcp(configuration, output)"
            return None
        if ast.unparse(node.test) == "mac and report.get('result') == 'failed'":
            assert len(node.body) == 1 and isinstance(node.body[0], ast.With)
            assert ast.unparse(node.body[0].items[0].context_expr) == "suppress(Exception)"
            return None
        return self.generic_visit(node)


path = "tests/native/claude/channel_capsule.py"
before, after = old(path), current(path)
assert dump(Capsule().visit(after)) == dump(before)
results["whole_capsule_restored_only_verified_config_exec_and_optional_failed_case_parse"] = True

class Emitter(ast.NodeTransformer):
    def visit_Tuple(self, node):
        if len(node.elts) == 2 and isinstance(node.elts[0], ast.Constant) and str(node.elts[0].value).startswith("channel_failure_"):
            return None
        return self.generic_visit(node)

path = "scripts/run_native.py"
before, after = old(path), current(path)
emit = function(after, "emit_claude_failure_facts")
numeric = next(ast.literal_eval(node.iter) for node in ast.walk(emit) if isinstance(node, ast.For) and isinstance(node.target, ast.Tuple))
assert len(numeric) == 23
assert {key: limit for key, limit in numeric if key.startswith("channel_failure_")} == {
    "channel_failure_phase": 6, "channel_failure_type": 8, "channel_failure_site": 10,
    "channel_failure_last_callback": 2, "channel_failure_last_type": 8,
}
assert dump(Emitter().visit(after)) == dump(before)
results["whole_runner_restored_only_five_numeric_fields_original_bounds_unchanged"] = True

changed = subprocess.check_output(["git", "diff", BASE, "--name-only", "--", "works/src", "works/tests/native", "works/tests/support", ".github", "specs/current"], cwd=ROOT, text=True).splitlines()
assert sorted(changed) == sorted("works/" + path for path in (
    "src/git_harness/harnesses/claude/channel_server.py", "tests/native/claude/controller.py",
    "tests/native/claude/failure_projection.py", "tests/native/claude/channel_capsule.py")), changed
results["all_other_runtime_nativefixtures_support_deadlines_holds_workflows_specs_byte_identical"] = True
print(json.dumps(dict(baseline=BASE, checks=results, numeric_schema=23), indent=2))
