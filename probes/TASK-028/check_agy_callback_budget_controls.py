"""From works/: uv run --locked python ../probes/TASK-028/check_agy_callback_budget_controls.py."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = '6ba03c8f'
PATH = 'works/src/git_harness/harnesses/antigravity/registration.py'
old = subprocess.check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT)
new = (ROOT / PATH).read_bytes()
needle = b'min(duration(DEFAULTS.timeout), 1.0)'
checks = {
    'exact_two_internal_caps_only': old.count(needle) == 2 and new == old.replace(needle, b'min(duration(DEFAULTS.timeout), 3.0)'),
    'other_product_files_unchanged': subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', 'works/src'], cwd=ROOT).decode().splitlines() == [PATH],
    'external_envelopes_configuration_defaults_native_protocol_and_fixtures_unchanged': not subprocess.check_output(['git', 'diff', BASE, '--', '.github', 'works/scripts', 'works/tests/native', 'works/tests/support', 'works/src/git_harness/defaults.py'], cwd=ROOT),
    'native_invocations': 0,
}
print(json.dumps(checks, indent=2))
assert all(value for key, value in checks.items() if key != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-callback-budget-source-controls.json').write_text(json.dumps(checks, indent=2)+'\n')
