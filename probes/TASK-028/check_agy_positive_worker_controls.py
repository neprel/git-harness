"""From works/: PYTHONPATH=. uv run --locked python ../probes/TASK-028/check_agy_positive_worker_controls.py.
Evaluate existing public argument lists and parse them; no execution, I/O or Native.
"""
import ast
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

from git_harness.cli import build_parser
from git_harness.defaults import DEFAULTS
from git_harness.validation import duration
from tests.native.antigravity import protocol as wire

ROOT = Path(__file__).resolve().parents[2]
BASE = '100ea597'
PATH = 'works/tests/native/antigravity/controller.py'
old = subprocess.check_output(['git', 'show', f'{BASE}:{PATH}'], cwd=ROOT, text=True)
new = (ROOT / PATH).read_text()
needle = '"--timeout",\n                            "3s",'
replacement = '"--timeout",\n                            DEFAULTS.timeout,'
checks = {'exact_two_positive_argument_substitutions_only': old.count(needle) == 2 and new == old.replace(needle, replacement)}
parser = build_parser()
arguments = {}
for call in ast.walk(ast.parse(new)):
    if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == 'call' and len(call.args) == 3 and isinstance(call.args[2], ast.List)):
        continue
    sequence = call.args[2]
    if not sequence.elts or not isinstance(sequence.elts[0], ast.Constant) or sequence.elts[0].value not in {'watcher', 'timer'}:
        continue
    values = eval(compile(ast.Expression(sequence), '<existing-positive-arguments>', 'eval'), {'DEFAULTS': DEFAULTS, 'wire': wire, 'str': str, 'root': Path('/unused-private-case'), 'target': SimpleNamespace(path=Path('/unused-private-target'))})
    assert values[0] not in arguments
    arguments[values[0]] = values
for name, options in (('watcher', ['--path', '*.watched']), ('timer', ['--every', '8s'])):
    positive = parser.parse_args(arguments[name])
    normal = parser.parse_args([name, *options])
    short = parser.parse_args([name, *options, '--timeout', '1ms'])
    checks[name + '_actual_positive_arguments_use_public_default'] = positive.timeout == normal.timeout == duration(DEFAULTS.timeout) == 15
    checks[name + '_explicit_short_timeout_still_preserved'] = short.timeout == .001
checks['product_config_hooks_defaults_negative_tests_workflows_and_other_fixtures_unchanged'] = not subprocess.check_output(['git', 'diff', BASE, '--', 'works/src', '.github', 'works/scripts', 'works/tests/unit', 'works/tests/support', 'works/tests/native/test_antigravity.py', 'works/tests/native/antigravity/capsule.py', 'works/tests/native/antigravity/hook.py', 'works/tests/native/antigravity/protocol.py'], cwd=ROOT)
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-positive-worker-source-controls.json').write_text(json.dumps(checks, indent=2)+'\n')
