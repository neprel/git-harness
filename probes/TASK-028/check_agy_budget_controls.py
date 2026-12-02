"""From works/: uv run --locked python ../probes/TASK-028/check_agy_budget_controls.py."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'd4174212'


def dump(node):
    return ast.dump(node, include_attributes=False)


def versions(path):
    old = subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)
    return ast.parse(old), ast.parse((ROOT / path).read_text())


class ReversePolicy(ast.NodeTransformer):
    scope = None

    def visit_ImportFrom(self, node):
        node.names = [x for x in node.names if x.name not in {'antigravity_timing', 'DEFAULTS', 'duration'}]
        return node if node.names else None

    def visit_FunctionDef(self, node):
        if node.name == 'antigravity_timing':
            return None
        previous, self.scope = self.scope, node.name
        result = self.generic_visit(node)
        self.scope = previous
        return result

    def visit_Attribute(self, node):
        if isinstance(node.value, ast.Name) and node.value.id == 'DEFAULTS' and node.attr == 'timeout':
            return ast.Constant(value='2s')
        return self.generic_visit(node)

    def visit_Assign(self, node):
        if any(isinstance(x, ast.Attribute) and x.attr == 'deadline' and isinstance(x.value, ast.Name)
               and x.value.id in {'server', 'provider'} for x in node.targets):
            return None
        if any(isinstance(x, ast.Name) and x.id == 'timeout' for x in node.targets):
            return None
        if any(isinstance(x, ast.Name) and x.id == 'deadline' for x in node.targets):
            node.value.right = ast.Constant(value=45)
        return self.generic_visit(node)

    def visit_If(self, node):
        if any(isinstance(x, ast.ImportFrom) and any(n.name == 'antigravity_timing' for n in x.names)
               for x in node.body):
            return None
        return self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id == 'ReadHistoryRequest':
            node.args[1] = ast.Constant(value=2 if self.scope == 'install_history' else 1)
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'wait' and isinstance(node.func.value, ast.Attribute) and node.func.value.attr == 'release_first':
            node.args = [ast.Constant(value=5)]
        for keyword in node.keywords:
            if keyword.arg == 'timeout':
                if isinstance(keyword.value, ast.Name) and keyword.value.id == 'timeout':
                    keyword.value = ast.Constant(value=120)
                elif isinstance(keyword.value, ast.Subscript):
                    name = keyword.value.slice.value
                    keyword.value = ast.Constant(value=60 if name == 'capsule' else 5)
        return self.generic_visit(node)


paths = [
    'works/tests/support/acceptance.py',
    'works/tests/native/antigravity/controller.py',
    'works/tests/native/antigravity/protocol.py',
    'works/tests/native/antigravity/capsule.py',
    'works/scripts/run_native.py',
]
checks = {}
for path in paths:
    old, new = versions(path)
    checks[path + '_whole_ast_after_exact_policy_reversal'] = dump(old) == dump(ReversePolicy().visit(new))
checks['all_product_and_workflow_bytes_unchanged'] = not subprocess.check_output(
    ['git', 'diff', BASE, '--', 'works/src', '.github'], cwd=ROOT)
checks['actual_hook_and_negative_native_tests_unchanged'] = not subprocess.check_output(
    ['git', 'diff', BASE, '--', 'works/tests/native/antigravity/hook.py',
     'works/tests/unit/test_antigravity_native.py', 'works/tests/unit/test_antigravity_registration.py'], cwd=ROOT)
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(value for key, value in checks.items() if key != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-budget-source-controls.json').write_text(json.dumps(checks, indent=2) + '\n')
