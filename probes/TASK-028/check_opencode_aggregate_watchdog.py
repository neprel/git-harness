"""Exact OpenCode test-watchdog scope controls, from works/, no Native launch."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'bc5afea5'


def old(path):
    return ast.parse(subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT).decode())


def dump(value):
    return ast.dump(value, include_attributes=False)


helper_path = 'works/tests/support/acceptance.py'
helper = ast.parse((ROOT / helper_path).read_text())
helper.body = [node for node in helper.body if not isinstance(node, ast.FunctionDef) or node.name != 'opencode_timing']
assert dump(helper) == dump(old(helper_path))
wrapper_path = 'works/tests/native/test_opencode.py'
wrapper = (ROOT / wrapper_path).read_text().replace('from tests.support.acceptance import opencode_timing\n', '').replace('timeout=opencode_timing()["controller"]', 'timeout=100')
assert dump(ast.parse(wrapper)) == dump(old(wrapper_path))
runner_path = 'works/scripts/run_native.py'
runner = ast.parse((ROOT / runner_path).read_text())
condition = ast.parse('not args.isolation_only and args.client == "opencode" and args.suite in {"acceptance", "adapter"}', mode='eval').body


class Reverse(ast.NodeTransformer):
    count = 0

    def visit_If(self, node):
        if dump(node.test) == dump(condition):
            self.count += 1
            return None
        return self.generic_visit(node)


reverse = Reverse()
runner = reverse.visit(runner)
assert reverse.count == 1 and dump(runner) == dump(old(runner_path))
unchanged = subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', 'works/src', '.github/workflows', 'works/tests/native/opencode', 'works/tests/support/native_isolation.py'], cwd=ROOT).decode().splitlines()
assert unchanged == []
print(json.dumps({'result':'passed','base':BASE,'helper_only_added':True,
    'wrapper_ast_restored_to_100_controller':True,'runner_ast_restored_by_one_selected_branch_removal':True,
    'all_product_workflow_controllers_isolation_unchanged':True,'native_invocations':0}, indent=2))
