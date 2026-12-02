import ast,inspect,textwrap
import pytest
from git_harness.harnesses.opencode import cold
node=ast.parse(textwrap.dedent(inspect.getsource(cold.metadata)))
changed=0
for item in ast.walk(node):
 if isinstance(item,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='timeout' for t in item.targets):
  item.value=ast.Constant(value=1.0);changed+=1
assert changed==1
scope=dict(cold.__dict__)
exec(compile(ast.fix_missing_locations(node),'review-in-memory-reset-allowance','exec'),scope)
cold.metadata=scope['metadata']
result=pytest.main(['--no-cov','-q','tests/unit/test_opencode_cold.py::test_cold_read_passes_remaining_budget_to_real_exclusive_wal_lock'])
assert result==1, f'mutation not rejected: {result}'
print('EXPECTED_RESET_ALLOWANCE_REFUSAL=PASS; product files unchanged; Native0')
