"""From works/: PYTHONPATH=. uv run --locked python ../probes/TASK-028/check_agy_watcher_controls.py.
No native process or additional controller I/O. Retained records are copied only.
"""
import ast
import copy
import json
import subprocess
import tempfile
from pathlib import Path

from tests.native.antigravity.capsule import failure_summary
from tests.support.native_isolation import record_failure

ROOT = Path(__file__).resolve().parents[2]
BASE = 'c5f8ef37'


def original(path):
    return ast.parse(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True))


def dump(node):
    return ast.dump(node, include_attributes=False)


path = 'works/tests/native/antigravity/controller.py'
old = original(path)
new = ast.parse((ROOT / path).read_text())
old_functions = {x.name: x for x in old.body if isinstance(x, ast.FunctionDef)}


class ReverseFacts(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        if node.name in {'native_send_facts', 'watcher_log_facts'}:
            return None
        if node.name == 'call':
            # Separate pure-parser tests cover the changed fixed frame association.
            return old_functions['call']
        return self.generic_visit(node)

    def visit_Tuple(self, node):
        node.elts = [x for x in node.elts if not (isinstance(x, ast.Constant) and x.value == 'on_stop')]
        return self.generic_visit(node)

    def visit_Expr(self, node):
        text = ast.unparse(node)
        if text.startswith('observed.update(watcher_log_facts('):
            baseline_main = old_functions['main']
            statements = [x for x in ast.walk(baseline_main) if isinstance(x, ast.If)
                          and ast.unparse(x.test).startswith('log.is_file()')]
            assert len(statements) == 1
            return copy.deepcopy(statements[0].body[1:])
        if text.startswith("report['failure_observation'].update(") and "'core_events'" in text:
            return None
        return self.generic_visit(node)


checks = {'whole_controller_after_diagnostic_reversal': dump(old) == dump(ReverseFacts().visit(new))}
path = 'works/tests/native/antigravity/capsule.py'
old = original(path)
new = ast.parse((ROOT / path).read_text())


class ReverseSummary(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        return None if node.name == 'failure_summary' else self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id == 'failure_summary':
            return node.args[0]
        return self.generic_visit(node)


checks['whole_capsule_after_public_null_reversal'] = dump(old) == dump(ReverseSummary().visit(new))
checks['product_workflows_protocol_timing_and_common_cap_unchanged'] = not subprocess.check_output([
    'git', 'diff', BASE, '--', 'works/src', '.github', 'works/scripts',
    'works/tests/support', 'works/tests/native/antigravity/protocol.py',
    'works/tests/native/antigravity/hook.py'], cwd=ROOT)

records = json.loads((ROOT / 'probes/TASK-028/hosted-intel-agy-observe/macos-antigravity.json').read_text())['failure_facts']
sizes = []
with tempfile.TemporaryDirectory() as temporary:
    folder = Path(temporary) / 'evidence'
    folder.mkdir()
    for record in records:
        observation = copy.deepcopy(record['observation'])
        if 'watcher_errors' in observation:
            observation['w_diag_lines'] = observation.pop('watcher_errors')
            observation.update(w_cli_errors=999, w_cli_code=11, w_stage=12, w_error=99,
                               w_started=False, w_reply=3, w_budget=False,
                               w_rpc_phase=2, w_http=599, w_media=3, w_rpc_error=3)
        observation.update(idle_reply=False, core_events=999, pending_stop=False,
                           status_errors=999, checkpoint_errors=999)
        state = {k: v for k, v in record.items() if k not in {'case', 'observation'}}
        state['failure_observation'] = observation
        report = {'controller': state}
        exported = record_failure(folder, record['case'], failure_summary(report))
        assert all(exported['observation'][k] == v for k, v in observation.items() if v is not None)
        assert report['controller']['failure_observation'] == observation
        sizes.append(len(json.dumps(exported, separators=(',', ':')).encode()))
checks['retained_augmented_max_bytes'] = max(sizes)
checks['all_measured_values_preserved_within_2048'] = max(sizes) <= 2048
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k not in {'native_invocations'})
(ROOT / 'probes/TASK-028/agy-watcher-source-controls.json').write_text(json.dumps(checks, indent=2) + '\n')
