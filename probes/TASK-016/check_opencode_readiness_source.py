"""Whole-source/scope control for the approved read-only fixture readiness wait."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

ROOT=Path.cwd().parent
BASE='d7a87018509b19b7013d57f51a37d97c44d02dc6'
PATH='works/tests/native/opencode/send_controller.py'
current=(ROOT/PATH).read_text()
tree=ast.parse(current)
helper=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='wait_initial_idle')
assert hashlib.sha256(ast.get_source_segment(current,helper).encode()).hexdigest()=='44c029cb0f024bfe6220925f8df9bd415f3e61b3f88b894e35116d528a7d9afe'
calls={ast.unparse(n.func) for n in ast.walk(helper) if isinstance(n,ast.Call)}
assert calls=={'json.loads','TimeoutError','tuple','min','cli','format','Decimal','str','time.monotonic','isinstance','type','time.sleep','path.read_bytes'},calls
helper_text=ast.get_source_segment(current,helper)
expected=subprocess.check_output(['git','show',BASE+':'+PATH],cwd=ROOT).decode()
replacements=[
('from pathlib import Path\n','from decimal import Decimal\nfrom pathlib import Path\n'),
('def cli(args, environment):','def cli(args, environment, *, timeout=10):'),
('            timeout=10,','            timeout=timeout,'),
('def count():\n',helper_text+'\n\ndef count():\n'),
('def exercise(url, sid, target, environment):','def exercise(url, sid, target, environment, until):'),
('    data = read_registration(target)\n    binding(target, data)','    data = read_registration(target)\n    readiness = target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes()\n    binding(target, data)'),
('    check = cli(["check", "--target", str(target.path), "--json"], caller)','    check = wait_initial_idle(target, caller, until, data, sid, readiness)'),
('            exercise(url, sid, target, env)','            exercise(url, sid, target, env, start + 65)'),
]
for old,new in replacements:
    assert expected.count(old)==1,old
    expected=expected.replace(old,new)
assert ast.dump(ast.parse(expected),include_attributes=False)==ast.dump(tree,include_attributes=False)
tracked=subprocess.check_output(['git','diff',BASE,'--name-only','--','works','.github','specs'],cwd=ROOT,text=True).splitlines()
untracked=subprocess.check_output(['git','ls-files','--others','--exclude-standard','--','works','.github','specs'],cwd=ROOT,text=True).splitlines()
assert set(tracked+untracked)=={PATH,'works/tests/unit/test_opencode_readiness_fixture.py'},(tracked,untracked)
assert subprocess.check_output(['git','show',BASE+':LICENSE'],cwd=ROOT)==subprocess.check_output(['git','show','HEAD:LICENSE'],cwd=ROOT)
print(json.dumps({'baseline':BASE,'helper_source_sha256':'44c029cb0f024bfe6220925f8df9bd415f3e61b3f88b894e35116d528a7d9afe','checks':{
'whole_controller_matches_only_explicit_readiness_changes':True,
'original_check_assertion_MESSAGE_content_single_send_negative_checks_history_retirement_lifecycle_cleanup_and_other_operational_budgets_exact':True,
'only_existing_start_plus_65_passed_no_new_window_or_reset':True,
'helper_read_only_check_only_with_pinned_registration_owner_bytes_and_exact_IDs':True,
'CLI_default_ten_unchanged_optional_remaining_process_and_public_probe_clamp_only':True,
'all_other_product_tests_runtime_Claude_cycle_Native_pins_workflows_specs_locks_dependencies_committed_root_LICENSE_exact':True,
},'new_unit_sha256':hashlib.sha256((ROOT/'works/tests/unit/test_opencode_readiness_fixture.py').read_bytes()).hexdigest(),'Native_invocations':0},indent=2))
