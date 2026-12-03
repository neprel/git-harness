"""Existing consume permits ready after30s; controlled output delay, no Native I/O."""
import ast
import json
from pathlib import Path

source = Path(__file__).with_name('check_claude_channel_startup_budget.py').read_text()
original = 'lambda raw, timeout: output.append(raw)'
assert source.count(original) == 1
source = source.replace(original, 'lambda raw, timeout: (clock.advance(8), output.append(raw))')
tree = ast.parse(source)
tree.body = [
    node for node in tree.body
    if isinstance(node, (ast.Import, ast.ImportFrom, ast.ClassDef))
    or isinstance(node, ast.FunctionDef) and node.name == 'consume_case'
]
namespace = {}
exec(compile(tree, '<existing-consume-output-budget-counter>', 'exec'), namespace)
result = namespace['consume_case'](32)
assert result['ready'] and result['status'] == 'EOF' and result['ended_at'] == 33
print(json.dumps({
    'counter': 'initialize14, existing response output8, initialized32, EOF33',
    'response_within_existing_15s_limit': True,
    'ready_after_proposed30s_wait': True,
    'actual_consume_result': result,
    'Native_process_socket_realclock_IO': 0,
    'scope': 'composition limit only; not hosted cause or mandatory larger startup cap',
}, indent=2))
