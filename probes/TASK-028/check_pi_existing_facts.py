"""Remove only observation projection and prove entire execution AST unchanged."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'b63c9c9f'
PATH = 'works/tests/native/pi/controller.py'
old = subprocess.check_output(['git', 'show', BASE + ':' + PATH], cwd=ROOT).decode()
source = (ROOT / PATH).read_text()
source = source.replace('''                facts = report.setdefault("failure_observation", {})
                for key, value in observation.items():
                    facts.setdefault(key, value)''', '                report.setdefault("failure_observation", observation)')
source = source.replace('report.setdefault("failure_observation", {}).setdefault("renderer_failed", True)', 'report.setdefault("failure_observation", {"renderer_failed": True})')
module = ast.parse(source)
report = next(n for n in module.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'report' for t in n.targets))
items = [(k, v) for k, v in zip(report.value.keys, report.value.values) if not isinstance(k, ast.Constant) or k.value != 'failure_observation']
assert len(items) + 1 == len(report.value.keys)
report.value.keys = [k for k, v in items]; report.value.values = [v for k, v in items]
view = next(n for n in module.body if isinstance(n, ast.ClassDef) and n.name == 'View')
pump = next(n for n in view.body if isinstance(n, ast.FunctionDef) and n.name == 'pump')
assert isinstance(pump.body[-3], ast.Assign) and pump.body[-3].targets[0].id == 'facts'
assert isinstance(pump.body[-1], ast.For) and len(ast.literal_eval(pump.body[-1].iter)) == 11
pump.body = pump.body[:-3]
state = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == 'state')
assert [n.targets[0].id for n in state.body[:2]] == ['facts', 'present']
assert isinstance(state.body[2], ast.Expr)
state.body = state.body[3:]
assert isinstance(state.body[0], ast.If) and isinstance(state.body[0].test, ast.UnaryOp) and state.body[0].test.operand.id == 'present'
state.body[0].test = ast.parse('not target.path.exists()', mode='eval').body
removed = [n for n in state.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) and isinstance(n.value.func.value, ast.Name) and n.value.func.value.id == 'facts']
assert len(removed) == 2
state.body = [n for n in state.body if n not in removed]
final = next(n for n in module.body if isinstance(n, ast.Try)).finalbody
assert isinstance(final[0], ast.Assign) and final[0].targets[0].id == 'failure_snapshot'
assert isinstance(final[-2], ast.If) and isinstance(final[-2].test, ast.Compare) and final[-2].test.left.id == 'failure_snapshot'
final.pop(0);final.pop(-2)
assert ast.dump(module, include_attributes=False) == ast.dump(ast.parse(old), include_attributes=False)
unchanged = subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', 'works/src', 'works/scripts', '.github/workflows', 'works/tests/support', 'works/tests/native/pi/capsule.py', 'works/tests/native/test_pi.py'], cwd=ROOT).decode().splitlines()
assert unchanged == []
print(json.dumps({'result':'passed','base':BASE,'whole_controller_execution_ast_restored':True,
    'only_existing_scalar_projection_renderer_merge_and_precleanup_snapshot_removed':True,
    'all_product_capsule_script_workflow_filter_bounds_unchanged':True,
    'no_added_native_query_read_clock_poll_gate_or_budget':True,'native_invocations':0},indent=2))
