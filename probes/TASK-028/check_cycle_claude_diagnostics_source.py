"""Restore entire baseline source after removing only optional same-capture facts."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = '9fde28fce5b1299e494697689642314b7c1ae03c'

def baseline(path):
    return subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT)

def dump(node):
    return ast.dump(node, include_attributes=False)

def trees(path):
    return ast.parse(baseline(path)), ast.parse((ROOT / path).read_text())

def function(tree, name):
    return next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name)

path = 'works/tests/native/cycle_controller.py'
old, new = trees(path)
extra = [node for node in new.body if isinstance(node, ast.ImportFrom) and node.module == 'tests.native.cycle_observation']
assert len(extra) == 1 and [(item.name, item.asname) for item in extra[0].names] == [('empty_input_facts', None)]
new.body.remove(extra[0])
extra = [node for node in new.body if isinstance(node, ast.Import) and [item.name for item in node.names] == ['re']]
assert len(extra) == 1
new.body.remove(extra[0])
frame = function(new, 'frame')
optional = [node for node in frame.body if isinstance(node, ast.With) and 'controlled_view(safe, self.env)' in ast.unparse(node)]
assert len(optional) == 1 and ast.unparse(optional[0].items[0].context_expr) == 'suppress(Exception)'
assert not any(isinstance(n, ast.Call) and ast.unparse(n.func).startswith('self.view.') for n in ast.walk(optional[0]))
frame.body.remove(optional[0])
empty = function(new, 'claude_empty_input')
assert isinstance(empty.body[0], ast.If)
short = empty.body[0].body.pop(0)
assert isinstance(short, ast.With) and 'empty_input_facts(frame, None)' in ast.unparse(short)
optional = [node for node in empty.body if isinstance(node, ast.With)]
assert len(optional) == 1 and 'empty_input_facts(frame, (x, y))' in ast.unparse(optional[0])
empty.body.remove(optional[0])
assert dump(old) == dump(new)
checks = {'whole_controller_restores_only_optional_imports_and_three_diagnostic_blocks': True,
          'exact_empty_guard_shortcircuit_cursor_query_return_and_Pi_helper_unchanged': True,
          'all_captures_inputs_queries_waits_budgets_oracles_and_cleanup_unchanged': True}

path = 'works/tests/native/test_cross_harness_cycle.py'
old, new = trees(path)
method = function(new, 'record_cycle_failure')
optional = [node for node in method.body if isinstance(node, ast.Expr) and 'last_current_error' in ast.unparse(node)]
assert len(optional) == 1
method.body.remove(optional[0])
assert dump(old) == dump(new)
checks['whole_capsule_restores_only_five_existing_state_fields_projection'] = True

path = 'works/tests/support/native_isolation.py'
old, new = trees(path)
method = function(new, 'record_failure')
optional = [node for node in method.body if isinstance(node, ast.If) and (ast.unparse(node.test) == "case == 'shared-cycle'" or 'and \'cycle_details\' in facts' in ast.unparse(node.test))]
assert len(optional) == 2
for node in optional:
    method.body.remove(node)
assert dump(old) == dump(new)
checks['whole_generic_publisher_restores_only_optional_cycle_details_and_explicit_oversize_fallback'] = True

allowed = {'works/tests/native/cycle_observation.py', 'works/tests/native/cycle_controller.py', 'works/tests/native/test_cross_harness_cycle.py', 'works/tests/support/native_isolation.py'}
paths = subprocess.check_output(['git', 'diff', BASE, 'HEAD', '--name-only', '--', 'works/src', 'works/tests/native', 'works/tests/support', 'works/scripts', '.github', 'specs/current', 'works/pyproject.toml', 'works/uv.lock'], cwd=ROOT, text=True).splitlines()
assert set(paths) == allowed, paths
for path in ('works/tests/native/claude/controller.py', 'works/tests/native/pi/controller.py', 'works/tests/native/cycle_profiles.py', 'works/tests/native/cycle_protocol.py', 'works/tests/native/cycle_provider.py', 'works/tests/native/cycle_wire.json', 'works/tests/support/acceptance.py', '.github/workflows/_native-acceptance.yml'):
    assert baseline(path) == (ROOT / path).read_bytes(), path
checks['entire_runtime_standalone_helper_profiles_pins_protocol_provider_wire_timings_runner_workflow_specs_dependencies_exact'] = True
pure = ast.parse((ROOT / 'works/tests/native/cycle_observation.py').read_text())
assert [ast.unparse(node) for node in pure.body if isinstance(node, (ast.Import, ast.ImportFrom))] == ['import hashlib', 'import re']
assert not any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(function(pure, 'closed_cycle_details')))
checks['collector_can_compile_closed_validator_only_with_re_no_producer_fixture_product_imports'] = True
assert baseline('LICENSE') == subprocess.check_output(['git', 'show', 'HEAD:LICENSE'], cwd=ROOT)
checks['committed_root_LICENSE_unchanged_from_baseline'] = True
print(json.dumps({'baseline': BASE, 'checks': checks, 'Native_invocations': 0, 'new_terminal_inputs': 0, 'new_capture_or_cursor_queries': 0, 'new_deadlines': 0}, indent=2))
