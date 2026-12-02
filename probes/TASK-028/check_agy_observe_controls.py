"""From works/: uv run --locked python ../probes/TASK-028/check_agy_observe_controls.py."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'dc78182e'


def dump(node):
    return ast.dump(node, include_attributes=False)


def versions(path):
    return ast.parse(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)), ast.parse((ROOT/path).read_text())


class RemoveObserveFacts(ast.NodeTransformer):
    def visit_Import(self, node):
        return None if len(node.names) == 1 and node.names[0].name in {'time', 'contextlib'} else node

    def visit_FunctionDef(self, node):
        if node.name == 'observe':
            wrapped = next(x for x in node.body if isinstance(x, ast.Try))
            node.body = node.body[:2] + [node.body[2]] + wrapped.body
        return self.generic_visit(node)

    def visit_Assign(self, node):
        if any(isinstance(x, ast.Name) and x.id in {'phases', 'phase', 'phase_started', 'now'}
               for target in node.targets for x in ast.walk(target)):
            return None
        return self.generic_visit(node)


old, new = versions('works/src/git_harness/harnesses/antigravity/runtime.py')
checks = {'whole_runtime_after_passive_reversal': dump(old) == dump(RemoveObserveFacts().visit(new))}


class RemoveCaller(ast.NodeTransformer):
    def visit_Assign(self, node):
        if any(isinstance(x, ast.Name) and x.id == 'caller' for x in node.targets):
            return None
        return self.generic_visit(node)

    def visit_Dict(self, node):
        pairs = [(key, value) for key, value in zip(node.keys, node.values)
                 if not (isinstance(key, ast.Constant) and key.value in {'caller', 'observe'})]
        node.keys = [x[0] for x in pairs]
        node.values = [x[1] for x in pairs]
        return self.generic_visit(node)


old, new = versions('works/src/git_harness/harnesses/antigravity/registration.py')
checks['whole_registration_after_caller_reversal'] = dump(old) == dump(RemoveCaller().visit(new))


class RemoveSummary(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        if node.name == 'callback_failure_facts':
            body = []
            for statement in node.body:
                if isinstance(statement, ast.Assign) and any(isinstance(x, ast.Name) and x.id in {'caller', 'phases'} for x in statement.targets):
                    continue
                if isinstance(statement, ast.If):
                    continue
                body.append(statement)
            node.body = body
        return self.generic_visit(node)

    def visit_Tuple(self, node):
        node.elts = [x for x in node.elts if not (isinstance(x, ast.Set)
                     and {'caller', 'observe'}.issubset({v.value for v in x.elts if isinstance(v, ast.Constant)}))]
        return self.generic_visit(node)


old, new = versions('works/tests/native/antigravity/controller.py')
checks['whole_controller_after_closed_summary_reversal'] = dump(old) == dump(RemoveSummary().visit(new))
checks['native_transport_hook_and_all_fixture_bounds_unchanged'] = not subprocess.check_output([
    'git', 'diff', BASE, '--', 'works/src/git_harness/harnesses/antigravity/native.py',
    'works/tests/native/antigravity/hook.py', 'works/tests/native/antigravity/protocol.py',
    'works/tests/native/antigravity/capsule.py', 'works/tests/support/acceptance.py',
    'works/scripts/run_native.py', '.github'], cwd=ROOT)
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k != 'native_invocations')
(ROOT/'probes/TASK-028/agy-observe-source-controls.json').write_text(json.dumps(checks, indent=2)+'\n')
