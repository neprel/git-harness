"""Whole-source controls for existing Codex pre-cleanup diagnostic checkpoints."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = '66ea30d616872be8594c29fa2f71ca7192886f7f'
HELPERS = {'closed_controller_details': '14cdc2d6ca73558f0917884a34ce621d4e76d09eefd96a72786a7939e05addc2', 'controller_details': '0edeb0c36b342dd9cd27b6bb24c71089f09a144671bcd4e874df748b5c9a6673'}


def before(path):
    return subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT).decode()


def dump(text):
    return ast.dump(ast.parse(text), include_attributes=False)


def verify(path, replacements):
    expected = before(path)
    for old, new in replacements:
        assert expected.count(old) == 1, (path, old)
        expected = expected.replace(old, new)
    assert dump(expected) == dump((ROOT / path).read_text()), path


controller = 'works/tests/native/codex/controller.py'
verify(controller, [
    (f'checkpoint(OUT, "controller", "{stage}")',
     f'checkpoint(OUT, "controller", "{stage}", report=report)')
    for stage in ['before_cleanup_export', 'cleanup', 'after_cleanup_export']
])
path = 'works/tests/support/codex_progress.py'
text = (ROOT / path).read_text()
helpers = [n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name in HELPERS]
assert len(helpers) == 2
for node in helpers:
    assert hashlib.sha256(ast.get_source_segment(text, node).encode()).hexdigest() == HELPERS[node.name]
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(node))
    calls = {ast.unparse(n.func) for n in ast.walk(node) if isinstance(n, ast.Call)}
    assert calls <= {'type', 'value.get', 'len', 'set', 're.fullmatch', 'valid.append',
                     'counts.items', 'report.get', 're.match', 'kind.group', 're.findall',
                     'Path', 'int', 'closed_controller_details'}, calls
helper_text = '\n\n'.join(ast.get_source_segment(text, node) for node in helpers)
verify(path, [
    ('import os\n', 'import os\nimport re\n'),
    ('def checkpoint(output, scope, stage):', helper_text + '\n\ndef checkpoint(output, scope, stage, *, report=None):'),
    ('''            (output / FILES[scope]).write_text(
                json.dumps({"incomplete": True, "stage": stage}) + "\\n"
            )''', '''            value = {"incomplete": True, "stage": stage}
            if scope == "controller" and (details := controller_details(report)):
                value["prior"] = details
            encoded = json.dumps(value) + "\\n"
            assert len(encoded.encode()) <= LIMIT
            (output / FILES[scope]).write_text(encoded)'''),
    ('''                        case[scope] = {"incomplete": True, "stage": value["stage"]}''',
     '''                        case[scope] = {"incomplete": True, "stage": value["stage"]}
                        if scope == "controller" and (
                            details := closed_controller_details(value.get("prior"))
                        ):
                            case[scope]["prior"] = details'''),
])
unit = 'works/tests/unit/test_codex_progress.py'
old = ast.parse(before(unit))
new = ast.parse((ROOT / unit).read_text())
old_names = {n.name for n in old.body if isinstance(n, ast.FunctionDef)}
new.body = [n for n in new.body
            if not (isinstance(n, ast.FunctionDef) and n.name not in old_names)
            and not (isinstance(n, ast.Import) and len(n.names) == 1 and n.names[0].name == 'sys')]
assert ast.dump(old, include_attributes=False) == ast.dump(new, include_attributes=False)
paths = subprocess.check_output(['git', 'diff', BASE, '--name-only', '--', 'works', '.github', 'specs'], cwd=ROOT, text=True).splitlines()
assert set(paths) == {controller, path, unit}, paths
assert subprocess.check_output(['git', 'show', BASE + ':LICENSE'], cwd=ROOT) == subprocess.check_output(['git', 'show', 'HEAD:LICENSE'], cwd=ROOT)
print(json.dumps({'baseline': BASE, 'helper_source_SHA256': HELPERS, 'checks': {
    'whole_controller_only_existing_three_checkpoint_report_arguments': True,
    'original_cleanup_signals_identity_checks_waits_exports_and_final_success_oracles_exact': True,
    'pure_existing_state_projection_no_queries_threads_deadlines_owners_transcripts_or_messages': True,
    'original_checkpoint_optional_platform_stage_guard_and_bounded_reader_preserved': True,
    'original_progress_unit_oracles_unchanged_plus_new_counter_and_privacy_controls': True,
    'all_other_product_tests_runtime_capture_provider_capsule_pins_workflows_specs_deps_committed_root_LICENSE_exact': True,
}, 'Native_invocations': 0}, indent=2))
