"""From works/: uv run --locked python ../probes/TASK-028/check_agy_stop_observer_controls.py."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'c2f30e8b'
PATH = 'works/tests/native/antigravity/hook.py'
old = subprocess.check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT, text=True)
new = (ROOT / PATH).read_text()
block = '''            try:
                record.update(read_facts(native, Path(owner["cwd"])))
            except Exception as error:
                record["status_observation_error"] = type(error).__name__
'''
checks = {
    'whole_hook_exact_optional_enrichment_removal_only': old.count(block) == 1 and new == old.replace(block, ''),
    'product_controller_fresh_stop_counts_guards_helper_call_config_bounds_workflow_unchanged': not subprocess.check_output(['git', 'diff', BASE, '--', 'works/src', 'works/tests/native/antigravity/controller.py', 'works/tests/native/antigravity/oracle.py', 'works/tests/native/antigravity/capsule.py', 'works/tests/native/antigravity/protocol.py', 'works/tests/native/test_antigravity.py', 'works/tests/support', 'works/scripts', '.github'], cwd=ROOT),
    'native_invocations': 0,
}
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-stop-observer-source-controls.json').write_text(json.dumps(checks, indent=2)+'\n')
