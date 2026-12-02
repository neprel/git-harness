"""From works/: uv run --locked python ../probes/TASK-028/size_agy_failure_schema.py.
Source-only conservative union; no client or saved private controller data.
"""
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
keys = set()
for relative in ('works/tests/native/antigravity/controller.py', 'works/tests/native/antigravity/oracle.py'):
    for node in ast.walk(ast.parse((ROOT / relative).read_text())):
        candidates = node.keys if isinstance(node, ast.Dict) else [node.slice] if isinstance(node, ast.Subscript) else []
        keys.update(x.value for x in candidates if isinstance(x, ast.Constant) and isinstance(x.value, str))
        if isinstance(node, ast.Call) and ((isinstance(node.func, ast.Name) and node.func.id == 'dict') or (isinstance(node.func, ast.Attribute) and node.func.attr == 'update')):
            keys.update(x.arg for x in node.keywords if x.arg)
keys.update('send_' + k for k in ('stage', 'error', 'started', 'reply_kind', 'budget_expired'))
keys.update('rpc_' + k for k in ('phase', 'status', 'content_type', 'error'))
keys.update('refusal_' + k for k in ('route', 'guard', 'bytes', 'main', 'aux', 'allowed', 'limit'))
keys.update('watcher_send_' + k for k in ('accepted', 'deferred', 'uncertain', 'unavailable', 'unsupported'))
keys.update(('w_stage', 'w_error', 'w_started', 'w_reply', 'w_budget', 'w_rpc_phase', 'w_http', 'w_media', 'w_rpc_error', 'provider_main_after_cleanup', 'provider_aux_after_cleanup', 'parent_ms', 'prepare_ms', 'lock_ms', 'lock_entered'))
keys = {key for key in keys if re.fullmatch('[a-z_]{1,48}', key)}
# Deliberately includes report-only keys/alternative branches, all with longer
# signed64 scalar spellings; this is sizing evidence, NOT a new runtime constraint.
integer = -(2**63)
facts = {
    'case': 'antigravity-checkpoint', 'error_type': 'E' * 64,
    'frames': [{'file': 'f' * 77 + '.py', 'line': integer, 'function': 'f' * 80} for _ in range(4)],
    'stage': 's' * 64, 'error_line': integer, 'controller_exit': integer, 'audited_exit': integer,
    'error_file': 'f' * 76 + '.py',
    'closing_worker': {'pid': integer, 'birth_matches': False, 'alive': False, 'status': 'sleeping'},
    'observation': {key: integer for key in sorted(keys)},
}
# failed_command is the existing only allowed string observation; longest is7.
facts['observation']['failed_command'] = 'message'
size = len((json.dumps(facts, separators=(',', ':')) + '\n').encode())
result = {
    'source_union_scalar_keys': len(keys), 'modeled_integer_digits_including_sign': len(str(integer)),
    'frames': 4, 'frame_file_chars': 80, 'frame_function_chars': 80,
    'all_branches_overapprox_record_bytes_including_newline': size,
    'proposed_failure_file_limit_bytes': 16 * 1024,
    'proposed_limit_exceeds_modeled_union': size <= 16 * 1024,
    'arbitrary_python_int_or_input_dict_has_finite_worst_case': False,
    'native_invocations': 0,
}
print(json.dumps(result, indent=2))
(ROOT / 'probes/TASK-028/agy-failure-schema-sizing.json').write_text(json.dumps(result, indent=2)+'\n')
