"""From works/: uv run --locked python ../probes/TASK-028/check_agy_origin_report_controls.py."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'e56f0e9f'


def dump(node):
    return ast.dump(node, include_attributes=False)


def versions(path):
    return (ast.parse(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)), ast.parse((ROOT / path).read_text()))


class RuntimeReverse(ast.NodeTransformer):
    scope = None

    def visit_ImportFrom(self, node):
        if node.module == 'dataclasses':
            node.names = [x for x in node.names if x.name != 'dataclass']
        return node

    def visit_ClassDef(self, node):
        return None if node.name == '_CallbackOrigin' else node

    def visit_FunctionDef(self, node):
        if node.name in {'_parent_from_origin', 'observe'}:
            return None
        previous, self.scope = self.scope, node.name
        if node.name == '_observe':
            node.name = 'observe'
        result = self.generic_visit(node)
        self.scope = previous
        return result

    def visit_Return(self, node):
        if self.scope == '_observe' and isinstance(node.value, ast.Tuple):
            node.value = node.value.elts[0]
        return node


class CheckpointReverse(ast.NodeTransformer):
    scope = None

    def visit_FunctionDef(self, node):
        previous, self.scope = self.scope, node.name
        pairs = [(a, d) for a, d in zip(node.args.kwonlyargs, node.args.kw_defaults) if a.arg != 'origin']
        node.args.kwonlyargs = [a for a, _ in pairs]
        node.args.kw_defaults = [d for _, d in pairs]
        result = self.generic_visit(node)
        self.scope = previous
        return result

    def visit_Call(self, node):
        node.keywords = [k for k in node.keywords if k.arg != 'origin']
        return self.generic_visit(node)

    def visit_If(self, node):
        if self.scope == 'on_stop' and any(isinstance(x, ast.Compare) and isinstance(x.left, ast.Name) and x.left.id == 'origin' for x in ast.walk(node.test)):
            return None
        return self.generic_visit(node)

    def visit_Assign(self, node):
        if self.scope == 'on_stop' and any(isinstance(x, ast.Name) and x.id == 'stamp' for x in node.targets):
            return None
        if self.scope == 'on_stop' and isinstance(node.value, ast.IfExp) and any(isinstance(x, ast.Name) and x.id == 'process' for target in node.targets for x in ast.walk(target)):
            node.value = ast.parse('runtime.native_parent()', mode='eval').body
        return self.generic_visit(node)

    def visit_Name(self, node):
        if self.scope == 'after_status' and node.id == 'context':
            node.id = 'origin'
        if self.scope == 'on_stop' and node.id == 'stamp':
            return ast.parse('(callback.create_time(), callback.pid)', mode='eval').body
        return node


class RegistrationReverse(ast.NodeTransformer):
    def visit_Assign(self, node):
        if len(node.targets) == 1 and isinstance(node.targets[0], ast.Tuple) and [x.id for x in node.targets[0].elts] == ['result', 'origin']:
            node.targets = [ast.Name(id='result', ctx=ast.Store())]
        return self.generic_visit(node)

    def visit_Attribute(self, node):
        if node.attr == '_observe':
            node.attr = 'observe'
        return node

    def visit_Call(self, node):
        node.keywords = [k for k in node.keywords if k.arg != 'origin']
        return self.generic_visit(node)


class DiagnosticReverse(ast.NodeTransformer):
    def visit_If(self, node):
        if any(isinstance(x, ast.Constant) and x.value == '_observe' for x in ast.walk(node.test)):
            return None
        return self.generic_visit(node)


class FailureLimitReverse(ast.NodeTransformer):
    def visit_ImportFrom(self, node):
        node.names = [x for x in node.names if x.name != 'FAILURE_REPORT_LIMIT']
        return node

    def visit_Assign(self, node):
        if any(isinstance(x, ast.Name) and x.id == 'FAILURE_REPORT_LIMIT' for x in node.targets):
            return None
        return self.generic_visit(node)

    def visit_Assert(self, node):
        if isinstance(node.test, ast.Compare) and any(isinstance(x, ast.Name) and x.id == 'FAILURE_REPORT_LIMIT' for x in ast.walk(node.test)):
            assert isinstance(node.test.left, ast.BinOp)
            node.test.left = node.test.left.left
        return self.generic_visit(node)

    def visit_Name(self, node):
        return ast.Constant(value=2048) if node.id == 'FAILURE_REPORT_LIMIT' else node


checks = {}
for path, transform in [
    ('works/src/git_harness/harnesses/antigravity/runtime.py', RuntimeReverse()),
    ('works/src/git_harness/harnesses/antigravity/registration.py', RegistrationReverse()),
    ('works/src/git_harness/harnesses/antigravity/checkpoint.py', CheckpointReverse()),
    ('works/tests/native/antigravity/controller.py', DiagnosticReverse()),
    ('works/tests/support/native_isolation.py', FailureLimitReverse()),
    ('works/scripts/run_native.py', FailureLimitReverse()),
]:
    old, new = versions(path)
    checks[path + '_whole_ast_after_exact_reversal'] = dump(old) == dump(transform.visit(new))
checks['public_adapter_base_current_pin_transport_hooks_protocol_fixtures_timing_workflow_unchanged'] = not subprocess.check_output(['git', 'diff', BASE, '--', 'works/src/git_harness/harnesses/antigravity/adapter.py', 'works/src/git_harness/harnesses/base.py', 'works/src/git_harness/harnesses/antigravity/native.py', 'works/src/git_harness/harnesses/antigravity/configuration.py', 'works/src/git_harness/defaults.py', 'works/tests/native/antigravity/hook.py', 'works/tests/native/antigravity/oracle.py', 'works/tests/native/antigravity/protocol.py', 'works/tests/native/antigravity/capsule.py', 'works/tests/native/test_antigravity.py', 'works/tests/support/acceptance.py', '.github'], cwd=ROOT)
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-origin-and-report-source-controls.json').write_text(json.dumps(checks, indent=2)+'\n')
