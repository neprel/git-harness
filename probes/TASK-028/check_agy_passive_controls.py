"""Run from works/: uv run --locked python ../probes/TASK-028/check_agy_passive_controls.py."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'ef034998'


def dump(node):
    return ast.dump(node, include_attributes=False)


def versions(relative):
    old = subprocess.check_output(['git', 'show', f'{BASE}:{relative}'], cwd=ROOT, text=True)
    return ast.parse(old), ast.parse((ROOT / relative).read_text())


class RemovePassiveGuard(ast.NodeTransformer):
    def visit_Assign(self, node):
        if (any(isinstance(x, ast.Attribute) and x.attr == 'refusal_guard' for x in node.targets)
                and isinstance(node.value, ast.Constant) and node.value.value == 9):
            return None
        return self.generic_visit(node)


old, new = versions('works/tests/native/antigravity/protocol.py')
checks = {'provider_whole_module_after_passive_guard_removal':
          dump(old) == dump(RemovePassiveGuard().visit(new))}
old, new = versions('works/tests/native/antigravity/controller.py')
oldmain, newmain = [next(x for x in tree.body if isinstance(x, ast.FunctionDef)
                        and x.name == 'main') for tree in (old, new)]
for kind in (ast.Assert, ast.If, ast.While):
    def values(tree):
        return [dump(x if kind is ast.Assert else x.test) for x in ast.walk(tree)
                if isinstance(x, kind)]
    checks['main_' + kind.__name__ + '_unchanged'] = values(oldmain) == values(newmain)


def calls(tree):
    return [dump(x) for x in ast.walk(tree) if isinstance(x, ast.Call)
            and isinstance(x.func, ast.Name) and x.func.id in {
                'call', 'seed_step', 'verify_trigger_history', 'configure',
                'events', 'workers', 'stored_step_facts'}]


checks['main_functional_call_arguments_unchanged'] = calls(oldmain) == calls(newmain)
oldcall, newcall = [next(x for x in tree.body if isinstance(x, ast.FunctionDef)
                        and x.name == 'call') for tree in (old, new)]


def subprocess_call(tree):
    return next(x for x in ast.walk(tree) if isinstance(x, ast.Call)
                and isinstance(x.func, ast.Attribute) and isinstance(x.func.value, ast.Name)
                and x.func.value.id == 'subprocess' and x.func.attr == 'run')


checks['public_command_subprocess_options_unchanged'] = (
    dump(subprocess_call(oldcall)) == dump(subprocess_call(newcall)))
checks['public_command_assert_unchanged'] = (
    [dump(x) for x in ast.walk(oldcall) if isinstance(x, ast.Assert)]
    == [dump(x) for x in ast.walk(newcall) if isinstance(x, ast.Assert)])
checks['product_workflow_diff_empty'] = not subprocess.check_output(
    ['git', 'diff', BASE, '--', 'works/src', '.github'], cwd=ROOT)
checks['native_invocations'] = 0
assert all(value for key, value in checks.items() if key != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-passive-controls.json').write_text(json.dumps(checks, indent=2) + '\n')
print(json.dumps(checks, indent=2))
