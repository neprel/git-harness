"""Verify text-only failure capture preserves actual execution and report bounds."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "5776f5f2"


def old(path):
    return ast.parse(subprocess.check_output(["git", "show", f"{BASE}:works/{path}"], cwd=ROOT))


def current(path):
    return ast.parse((ROOT / "works" / path).read_text())


def dump(node):
    return ast.dump(node, include_attributes=False)


class Controller(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        if node.module == "tests.native.claude.failure_projection":
            node.names = [item for item in node.names if item.name != "_consent_region"]
        return node

    def visit_Expr(self, node):
        if isinstance(node.value, ast.Call) and ast.unparse(node.value.func) == "observe":
            if any(key.arg == "mcp_consent_region" for key in node.value.keywords):
                assert ast.unparse(node.value) == "observe(state, mcp_consent_region=_consent_region(text.splitlines()))"
                return None
        return self.generic_visit(node)

    def visit_Call(self, node):
        if ast.unparse(node.func) == "observe_cli":
            assert [(key.arg, ast.unparse(key.value)) for key in node.keywords] == [
                ("target", "self.target.path"), ("result", "result")]
            node.keywords = []
        return self.generic_visit(node)


results = {}
path = "tests/native/claude/controller.py"
assert dump(Controller().visit(current(path))) == dump(old(path))
results["whole_controller_original_AST_only_existing_frame_result_diagnostic_arguments"] = True


class Publisher(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        if node.module == "contextlib":
            assert [item.name for item in node.names] == ["suppress"]
            return None
        return node

    def visit_If(self, node):
        if "closed_text_facts" in ast.unparse(node) and isinstance(node.test, ast.Compare):
            assert set(ast.literal_eval(node.test.comparators[0])) == {
                "claude-ordinary", "claude-imported", "claude-channels"}
            assert len(node.body) == 1 and isinstance(node.body[0], ast.With)
            assert ast.unparse(node.body[0].items[0].context_expr) == "suppress(Exception)"
            return None
        return self.generic_visit(node)


path = "tests/support/native_isolation.py"
before, after = old(path), current(path)
for tree in (before, after):
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "record_failure")
    function.body[0] = ast.Expr(value=ast.Constant(value="original docstring"))
assert dump(Publisher().visit(after)) == dump(before)
results["whole_common_publisher_original_AST_only_optional_Claude_text_validation"] = True


class Runner(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        if node.module == "tests.native.claude.failure_projection":
            assert [item.name for item in node.names] == ["closed_text_facts"]
            return None
        return node

    def visit_Expr(self, node):
        if isinstance(node.value, ast.Call) and ast.unparse(node.value.func) == "closed.update":
            assert ast.unparse(node.value) == "closed.update(closed_text_facts(observation))"
            return None
        return self.generic_visit(node)


path = "scripts/run_native.py"
assert dump(Runner().visit(current(path))) == dump(old(path))
results["whole_runner_original_AST_only_same_text_validator_numeric_boolean_and_limits_unchanged"] = True

path = "tests/native/claude/failure_projection.py"
before, after = old(path), current(path)
functions_before = {node.name: node for node in before.body if isinstance(node, ast.FunctionDef)}
functions_after = {node.name: node for node in after.body if isinstance(node, ast.FunctionDef)}
for name in functions_before.keys() - {"channel_failure_facts", "observe_cli"}:
    assert dump(functions_before[name]) == dump(functions_after[name]), name
after_cli = copy.deepcopy(functions_after["observe_cli"])
assert [arg.arg for arg in after_cli.args.kwonlyargs] == ["target", "result"]
after_cli.args.kwonlyargs = []; after_cli.args.kw_defaults = []
assert ast.unparse(after_cli.body[-1].test) == "target is not None and result is not None"
assert ast.unparse(after_cli.body[-1].body[0].items[0].context_expr) == "suppress(Exception)"
after_cli.body.pop()
assert dump(after_cli) == dump(functions_before["observe_cli"])
results["all_existing_projection_functions_unchanged_except_private_file_status_and_existing_CLI_text"] = True

def file_calls(function):
    return [ast.unparse(node.func) for node in ast.walk(function) if isinstance(node, ast.Call)
            and ast.unparse(node.func) in {"os.open", "os.fstat", "os.pread", "os.close"}]

assert sorted(file_calls(functions_before["channel_failure_facts"])) == sorted(file_calls(functions_after["channel_failure_facts"]))
results["same_four_known_file_IO_sites_no_directory_walk_or_new_read"] = True

source_paths = ["src/git_harness/delivery.py", "src/git_harness/tmux.py",
    "src/git_harness/harnesses/claude/channel.py", "src/git_harness/harnesses/claude/managed.py",
    "src/git_harness/activation.py", "src/git_harness/session.py",
    "src/git_harness/harnesses/claude/history.py", "src/git_harness/harnesses/claude/read_context.py",
    "src/git_harness/harnesses/claude/storage.py"]
literals = {node.value for relative in source_paths for node in ast.walk(current(relative))
            if isinstance(node, ast.Constant) and type(node.value) is str}
reasons = next(ast.literal_eval(node.value) for node in after.body if isinstance(node, ast.Assign)
               and ast.unparse(node.targets[0]) == "_CLI_REASONS")
assert reasons <= literals, reasons - literals
results["all_retained_reason_strings_are_exact_existing_product_literals"] = True

changed = subprocess.check_output(["git", "diff", BASE, "--name-only", "--", "works/src", ".github",
    "works/tests/native", "works/tests/support", "specs/current"], cwd=ROOT, text=True).splitlines()
assert sorted(changed) == sorted("works/" + path for path in (
    "tests/native/claude/controller.py", "tests/native/claude/failure_projection.py",
    "tests/support/native_isolation.py")), changed
results["entire_runtime_all_other_fixtures_capsules_deadlines_holds_workflows_specs_byte_identical"] = True
print(json.dumps(dict(baseline=BASE, numeric_schema=33, boolean_schema=34,
    text_fields=["cli_status", "cli_transport", "cli_reason", "cli_error_code", "mcp_consent_region",
                 "channel_capture_status", "channel_helper_lines"], checks=results), indent=2))
