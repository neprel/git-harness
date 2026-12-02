"""From works/: uv run --locked python ../probes/TASK-028/check_agy_shadow_timer_controls.py."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'bd23c4e7'


def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


path = 'works/src/git_harness/harnesses/antigravity/registration.py'
original = old(path)
metadata = '''            origin = runtime.context(result.session)
            target = Target(Path(origin["target"]), result.session.launch_directory)'''
replacement = metadata.replace('origin = runtime.context', 'context = runtime.context').replace('Path(origin[', 'Path(context[')
checks = {'whole_registration_exact_metadata_local_rename_only': original.count(metadata) == 1 and (ROOT / path).read_text() == original.replace(metadata, replacement)}
path = 'works/tests/native/antigravity/controller.py'
original = old(path)
late = '''                # Stop recurrence after the acknowledged first delivery, before
                # waiting for its rendered reply and fresh completion checkpoint.
                # The log schedules cleanup only; it cannot satisfy those checks.
                if not timer_stopped:
                    timer_stopped = stop_accepted_timer(actor, timer, caller, root / "timer.log")
'''
anchor = '                session, state = actor.current()\n'
expected = original.replace(late, '').replace(anchor, late.replace('if not timer_stopped:', 'if timer is not None and not timer_stopped:') + anchor, 1)
checks['whole_controller_exact_existing_guarded_cleanup_move_only'] = original.count(late) == 1 and (ROOT / path).read_text() == expected
checks['other_product_unchanged'] = subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', 'works/src'], cwd=ROOT, text=True).splitlines() == ['works/src/git_harness/harnesses/antigravity/registration.py']
checks['receipt_helper_runtime_quotas_reply_fresh_stop_hooks_interval_budgets_reports_workflows_unchanged'] = not subprocess.check_output(['git', 'diff', BASE, '--', 'works/tests/native/antigravity/hook.py', 'works/tests/native/antigravity/oracle.py', 'works/tests/native/antigravity/protocol.py', 'works/tests/native/antigravity/capsule.py', 'works/tests/native/test_antigravity.py', 'works/tests/support', 'works/scripts', '.github'], cwd=ROOT)
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-shadow-and-timer-source-controls.json').write_text(json.dumps(checks, indent=2)+'\n')
