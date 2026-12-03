"""Fixed numeric loopback binding only; no runtime contract/budget/input change."""

import ast
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "b56c1dd7"
path = "works/src/git_harness/harnesses/claude/channel_server.py"
before = ast.parse(subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT))
after = ast.parse((ROOT / path).read_text())
node = next(node for node in after.body if isinstance(node, ast.ClassDef) and node.name == "Ingress")
method = next(item for item in node.body if isinstance(item, ast.FunctionDef) and item.name == "server_bind")
assert [ast.unparse(item) for item in method.body] == ["TCPServer.server_bind(self)", "self.server_name, self.server_port = self.server_address[:2]"]
node.body.remove(method)
after.body = [node for node in after.body if not isinstance(node, ast.ImportFrom) or node.module != "socketserver"]
assert ast.dump(before, include_attributes=False) == ast.dump(after, include_attributes=False)
controller_path = "works/tests/native/claude/controller.py"
controller_old = ast.parse(subprocess.check_output(["git", "show", BASE + ":" + controller_path], cwd=ROOT))
controller_new = ast.parse((ROOT / controller_path).read_text())
function = lambda tree, name: next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
old_parser = function(controller_old, "managed_mcp_selection")
new_parser = function(controller_new, "managed_mcp_selection")
options_old = next(node for node in old_parser.body if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "options")
options_new = next(node for node in new_parser.body if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "options")
constant = next(node for node in controller_new.body if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "_MANAGED_MCP_OPTIONS")
assert ast.literal_eval(constant.value) == ast.literal_eval(options_old.value)
assert ast.unparse(options_new.value) == "_MANAGED_MCP_OPTIONS"
options_new.value = options_old.value
controller_new.body.remove(constant)
incomplete = function(controller_new, "_incomplete_managed_mcp")
assert not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and ast.unparse(node.func.value) in {"os", "time", "subprocess", "self"} for node in ast.walk(incomplete))
controller_new.body.remove(incomplete)
decline = function(controller_new, "decline_managed_mcp")
original_try = decline.body.pop(0)
assert isinstance(original_try, ast.Try) and len(original_try.handlers) == 1
assert ast.unparse(original_try.body[0]) == "selected = managed_mcp_selection(text, state)"
assert ast.unparse(original_try.handlers[0].body[0].test) == "error.args == ('unexpected MCP consent options',) and _incomplete_managed_mcp(text)"
assert ast.unparse(original_try.handlers[0].body[0].body[0]) == "return False"
assert isinstance(original_try.handlers[0].body[1], ast.Raise)
assert ast.unparse(decline.body[0].test.left) == "selected"
decline.body[0].test.left = original_try.body[0].value
assert ast.dump(controller_old, include_attributes=False) == ast.dump(controller_new, include_attributes=False)
changed = subprocess.check_output(["git", "diff", BASE, "--name-only", "--", "works/src", "works/tests/native", "works/tests/support", "works/scripts", ".github", "specs/current"], cwd=ROOT, text=True).splitlines()
assert sorted(changed) == sorted([path, controller_path]), changed
print(json.dumps({"baseline": BASE, "whole_runtime_AST_only_fixed_TCPServer_bind_override": True,
                  "original_socket_bind_listen_context_and_constructor_identity": True,
                  "all_other_runtime_native_report_workflow_specs_byte_identical": True,
                  "whole_controller_AST_only_incomplete_generated_menu_wait_and_shared_exact_option_tuple": True,
                  "original_complete_parser_selection_input_actions_and_both_startup_deadlines_exact": True,
                  "no_budget_guard_or_input_changes": True}, indent=2))
