"""Source and original regression controls; run from works/, no native launch."""
import ast
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "works"))
from tests.unit import test_native_isolation as tests
BASE = '0bf87806'
CONTROLLER = 'works/tests/native/opencode/'


def old(name):
    return subprocess.check_output(['git', 'show', BASE + ':' + name], cwd=ROOT).decode()


def tree(value):
    return ast.dump(ast.parse(value), include_attributes=False)


paths = [CONTROLLER + 'cases_controller.py', CONTROLLER + 'cold_controller.py']
case = (ROOT / paths[0]).read_text()
cold = (ROOT / paths[1]).read_text()
assert tree(case.replace(' and "directory" in row', '')) == tree(old(paths[0]))
assert tree(cold.replace('                    and process.uids().real == os.getuid()\n', '')) == tree(old(paths[1]))
fixture_path = CONTROLLER + 'cases_fixture.ts'
fixture = (ROOT / fixture_path).read_text()
assert fixture.replace('const value = { pid: process.pid, directory: context.location?.directory, route:', 'const value = { route:') == old(fixture_path)
read_text = Path.read_text


def baseline(path, *args, **kwargs):
    relative = path.resolve().relative_to(ROOT).as_posix()
    return old(relative) if relative in paths else read_text(path, *args, **kwargs)


regressions = {}
for name, call in {
    'initial_pid_without_directory': tests.test_opencode_launch_waits_for_native_directory_then_preserves_exact_parent_assertion,
    'foreign_uid_exe_access': lambda: tests.test_opencode_cold_observer_filters_foreign_uid_but_keeps_owned_errors('owned'),
}.items():
    with patch.object(Path, 'read_text', baseline):
        try:
            call()
        except (AssertionError, pytest.fail.Exception):
            regressions[name] = 'fails_original_source'
        else:
            raise AssertionError('regression did not fail original source')
    call()
    regressions[name] += '_passes_corrected_source'
changed = subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', 'works/src', 'works/scripts', '.github/workflows'], cwd=ROOT).decode().splitlines()
assert changed == []
print(json.dumps({'result':'passed','base':BASE,'cases_controller_ast_restored':True,
    'cold_controller_ast_restored':True,'fixture_bytes_restored':True,
    'all_product_scripts_workflows_unchanged':True,'original_regressions':regressions,
    'native_invocations':0}, indent=2))
