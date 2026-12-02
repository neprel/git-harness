"""From works/: uv run --locked python ../probes/TASK-028/agy_fixture_budget_ledger.py.
Source-based watchdog proposal, not a new operation SLA or Native execution.
"""
import json
import sys
from pathlib import Path

from git_harness.defaults import DEFAULTS
from git_harness.validation import duration

root = Path(__file__).resolve().parents[2]
default = duration(DEFAULTS.timeout)
command = default + 5  # Existing actual call() wrapper for every CLI operation.
counts = {
    # Setup45 per Actor includes its config+prime CLI wrappers and owned launch.
    'checkpoint': dict(actors=2, main_waits=4, cli_outside_setup=5, worker_sends=0, history_reads=4, normal_exits=2, timer_wait=0, local_import=0),
    'delivery': dict(actors=1, main_waits=5, cli_outside_setup=8, worker_sends=2, history_reads=3, normal_exits=1, timer_wait=8, local_import=0),
    'full': dict(actors=2, main_waits=6, cli_outside_setup=10, worker_sends=2, history_reads=5, normal_exits=2, timer_wait=8, local_import=13),
}
result = {'public_default': default, 'existing_cli_wrapper': command, 'modes': {}}
for mode, value in counts.items():
    terms = {
        'setup_config_prime_owned_launch': value['actors'] * 45,
        'actual_cli_wrappers': value['cli_outside_setup'] * command,
        'fixed_main_observation_waits': value['main_waits'] * default,
        'worker_send_operations': value['worker_sends'] * default,
        'history_read_operations': value['history_reads'] * default,
        'normal_exit_observations': value['normal_exits'] * default,
        'first_timer_wait': value['timer_wait'],
        'local_import_operations': value['local_import'],
    }
    controller = sum(terms.values())
    result['modes'][mode] = {'counts': value, 'terms': terms, 'controller': controller, 'capsule': controller + default}
result['two_case_runner'] = result['modes']['checkpoint']['capsule'] + result['modes']['delivery']['capsule'] + default
sys.path.insert(0, str(root / 'works'))
from tests.support.acceptance import antigravity_timing
for mode, flags in [('checkpoint', {'checkpoint_only': True}), ('delivery', {'delivery_only': True}), ('full', {})]:
    actual = antigravity_timing(**flags)
    assert actual['controller'] == result['modes'][mode]['controller']
    assert actual['capsule'] == result['modes'][mode]['capsule']
result['selected_helper_matches_all_mode_ledgers'] = True
result['native_invocations'] = 0
print(json.dumps(result, indent=2))
(root / 'probes/TASK-028/agy-fixture-budget-ledger.json').write_text(json.dumps(result, indent=2)+'\n')
