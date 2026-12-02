"""From works/: uv run --locked python ../probes/TASK-028/check_agy_owned_fixture_controls.py."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = '11bb182e'


def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


path = 'works/tests/native/antigravity/hook.py'
block = '''        with Path(native.exe()).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == owner["sha256"]
'''
previous = old(path)
checks = {'whole_observer_exact_redundant_test_hash_removal_only': previous.count(block) == 1 and (ROOT / path).read_text() == previous.replace('import hashlib\n', '', 1).replace(block, '')}
path = 'works/tests/support/acceptance.py'
a, b = ast.parse(old(path)), ast.parse((ROOT / path).read_text())
# The ledger changes only this existing pure timing helper, not selectors/maps.
a.body = [n for n in a.body if not isinstance(n, ast.FunctionDef) or n.name != 'antigravity_timing']
b.body = [n for n in b.body if not isinstance(n, ast.FunctionDef) or n.name != 'antigravity_timing']
checks['entire_acceptance_module_except_selected_timing_helper_unchanged'] = ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)
path = '.github/workflows/_native-acceptance.yml'
a, b = json.loads(old(path)), json.loads((ROOT / path).read_text())
a['jobs']['macos-antigravity']['timeout-minutes'] = 20
checks['workflow_only_selected_mac_job_bound_to_existing_linux20'] = a == b and b['jobs']['native-acceptance']['timeout-minutes'] == 20
checks['all_product_bytes_unchanged'] = not subprocess.check_output(['git', 'diff', BASE, '--', 'works/src'], cwd=ROOT)
checks['capsule_full_pin_actor_origin_fresh_stop_product_hooks_protocol_quotas_interval_cli_negative_budgets_runner_selector_unchanged'] = not subprocess.check_output(['git', 'diff', BASE, '--', 'works/tests/native/antigravity/capsule.py', 'works/tests/native/antigravity/controller.py', 'works/tests/native/antigravity/oracle.py', 'works/tests/native/antigravity/protocol.py', 'works/tests/native/test_antigravity.py', 'works/scripts/run_native.py', 'works/tests/support/native_isolation.py', 'works/tests/support/provisioning.py', 'works/tests/native/antigravity/pin-macos-x64.json', 'works/tests/unit/test_provisioning.py', 'works/tests/unit/test_antigravity_native.py', 'works/tests/unit/test_antigravity_registration.py'], cwd=ROOT)
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-owned-observer-source-controls.json').write_text(json.dumps(checks, indent=2)+'\n')
