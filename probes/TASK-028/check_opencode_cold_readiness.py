"""Both actual fixture consumers: original regression and exact cold-only delta."""
import ast
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'works'))
from tests.unit import test_native_isolation as tests

BASE = '9c8bd34a'
OLD = '0bf87806'
PATHS = ['works/tests/native/opencode/cases_controller.py', 'works/tests/native/opencode/cold_controller.py']


def original(path, revision=BASE):
    return subprocess.check_output(['git', 'show', revision + ':' + path], cwd=ROOT).decode()


def dump(value):
    return ast.dump(ast.parse(value), include_attributes=False)


current = (ROOT / PATHS[1]).read_text()
assert dump(current.replace(' and "directory" in row', '')) == dump(original(PATHS[1]))
read_text = Path.read_text


def old_text(path, *args, **kwargs):
    relative = path.resolve().relative_to(ROOT).as_posix()
    return original(relative, OLD) if relative in PATHS else read_text(path, *args, **kwargs)


regressions = {}
for name, call in {
    'launch_case': tests.test_opencode_launch_waits_for_native_directory_then_preserves_exact_parent_assertion,
    'start_view': tests.test_opencode_cold_view_waits_for_native_directory_then_preserves_exact_parent_assertion,
}.items():
    with patch.object(Path, 'read_text', old_text):
        try:
            call()
        except AssertionError:
            regressions[name] = 'FAIL original pid-only consumer'
        else:
            raise AssertionError('original regression did not fail')
    call()
    regressions[name] += '; PASS corrected actual consumer'
changed = subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', 'works/src', 'works/scripts', '.github/workflows', 'works/tests/support', 'works/tests/native/test_opencode.py', 'works/tests/native/opencode/cases_controller.py', 'works/tests/native/opencode/cases_fixture.ts'], cwd=ROOT).decode().splitlines()
assert changed == ['works/src/git_harness/harnesses/opencode/plugin.ts']
print(json.dumps({'result':'passed','base':BASE,'cold_ast_restored_by_readiness_predicate_only':True,
    'both_original_consumer_regressions':regressions,'only_product_change_is_owned_location_lifecycle_plugin':True,'scripts_workflows_support_other_fixture_unchanged':True,'native_invocations':0},indent=2))
