"""Whole-source controls for the approved fixture-only Claude correction."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = '8e34453599f3ef3afd3090d1d0cbea028da386c3'


def original(path):
    return subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT).decode()


def tree(text):
    return ast.dump(ast.parse(text), include_attributes=False)


def verify(path, replacements):
    expected = original(path)
    for old, new in replacements:
        assert expected.count(old) == 1, (path, old)
        expected = expected.replace(old, new)
    assert tree(expected) == tree((ROOT / path).read_text()), path


for name in ('capsule', 'import_capsule'):
    verify('works/tests/native/claude/' + name + '.py', [
        ('                        "env": {"TASK012_USER_SETTING": "preserve"},',
         '                        "disabledMcpjsonServers": ["git-harness"],\n'
         '                        "env": {"TASK012_USER_SETTING": "preserve"},'),
        ('            assert configured["env"]["TASK012_USER_SETTING"] == "preserve"',
         '            assert configured["disabledMcpjsonServers"] == ["git-harness"]\n'
         '            assert configured["env"]["TASK012_USER_SETTING"] == "preserve"'),
    ])

controller = 'works/tests/native/claude/controller.py'
current = (ROOT / controller).read_text()
module = ast.parse(current)
scenario = next(n for n in module.body if isinstance(n, ast.ClassDef) and n.name == 'Scenario')
wait = next(n for n in scenario.body if isinstance(n, ast.FunctionDef) and n.name == 'wait_busy')
wait_text = ast.get_source_segment(current, wait)
expected_wait = '''def wait_busy(self, until, expected):
    while True:
        left = self.remaining(until - time.monotonic())
        native, state = self.view(timeout=min(TIMING["default"], left))
        self.remaining(until - time.monotonic())
        assert native.session_id == expected.session_id and native.owner == expected.owner
        if state.available is True and state.status == "busy" and not state.safe_terminal:
            return native, state
        time.sleep(min(0.05, self.remaining(until - time.monotonic())))
'''
assert tree(wait_text) == tree(expected_wait)
indented_wait = '\n'.join('    ' + line if line else '' for line in wait_text.splitlines())
verify(controller, [
    ('    def view(self, *, negative=False):', '    def view(self, *, negative=False, timeout=None):'),
    ('        diagnostic = {}\n        try:\n            state = _probe_observer.observe(',
     '        limit = 5 if negative else TIMING["default"]\n'
     '        if timeout is not None:\n            limit = min(limit, timeout)\n'
     '        diagnostic = {}\n        try:\n            state = _probe_observer.observe('),
    ('                lambda: self.adapter.probe(\n'
     '                    ProbeRequest(native, 5 if negative else TIMING["default"])\n'
     '                ),', '                lambda: self.adapter.probe(ProbeRequest(native, limit)),'),
    ('    def project_failed_metadata(self):', indented_wait + '\n\n    def project_failed_metadata(self):'),
    ('        native, busy = self.view()', '        native, busy = self.wait_busy(end, first)'),
])

# Restore only the added preservation seed/assert and the new two-case unit test.
path = 'works/tests/unit/test_claude_configuration.py'
unit = ast.parse((ROOT / path).read_text())
new_test = 'test_private_declined_mcp_survives_owned_and_public_config_without_starting_it'
assert sum(isinstance(n, ast.FunctionDef) and n.name == new_test for n in unit.body) == 1
unit.body = [n for n in unit.body if not (isinstance(n, ast.FunctionDef) and n.name == new_test)]
fn = next(n for n in unit.body if isinstance(n, ast.FunctionDef) and n.name == 'test_private_owned_hooks_preserve_user_settings_without_mcp')
removed = 0
for node in ast.walk(fn):
    if isinstance(node, ast.Dict):
        for index, key in list(enumerate(node.keys))[::-1]:
            if isinstance(key, ast.Constant) and key.value == 'disabledMcpjsonServers':
                del node.keys[index], node.values[index]
                removed += 1
assert removed == 1
matches = [n for n in fn.body if isinstance(n, ast.Assert) and ast.unparse(n.test) == "data['disabledMcpjsonServers'] == ['git-harness']"]
assert len(matches) == 1
fn.body.remove(matches[0])
assert ast.dump(unit, include_attributes=False) == tree(original(path))

expected = {controller, path, 'works/tests/native/claude/capsule.py',
            'works/tests/native/claude/import_capsule.py', 'works/tests/unit/test_claude_busy_fixture.py'}
tracked = subprocess.check_output(['git', 'diff', BASE, '--name-only', '--', 'works', '.github', 'specs'], cwd=ROOT, text=True).splitlines()
untracked = subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard', '--', 'works', '.github', 'specs'], cwd=ROOT, text=True).splitlines()
assert set(tracked + untracked) == expected, (tracked, untracked)
assert subprocess.check_output(['git', 'show', BASE + ':LICENSE'], cwd=ROOT) == subprocess.check_output(['git', 'show', 'HEAD:LICENSE'], cwd=ROOT)
print(json.dumps({'baseline': BASE, 'checks': {
    'ordinary_import_capsules_only_same_persisted_private_rejection_and_preservation_assert': True,
    'controller_only_same_end_verified_busy_wait_and_optional_probe_budget_clamp': True,
    'original_busy_predicate_MAIN_receipt_single_send_negative_send_release_and_hold_exact': True,
    'original_configuration_unit_oracles_preserved_plus_rejection_preservation': True,
    'all_other_tracked_product_tests_runtime_Channels_cycle_helper_argv_warnings_fd2_pins_workflows_specs_dependencies_exact': True,
    'committed_root_license_unchanged_owner_worktree_excluded': True,
}, 'new_busy_unit_sha256': hashlib.sha256((ROOT / 'works/tests/unit/test_claude_busy_fixture.py').read_bytes()).hexdigest(),
    'Native_invocations': 0}, indent=2))
