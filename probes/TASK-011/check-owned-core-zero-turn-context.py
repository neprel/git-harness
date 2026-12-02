"""Run exact corrected zero-turn block with bounded fakes; native/Docker0."""
import ast
import json
import textwrap
from pathlib import Path
from types import SimpleNamespace as NS
from git_harness.history import HistoryConflict

folder = Path(__file__).parent
source = (folder / 'owned-core-zero-turn-controller.py').read_text()
start = source.index('    cold_b = native_session(target_b, read_registration(target_b))')
end = source.index('\n    resumed = View(', start)
block = textwrap.dedent(source[start:end])
compiled = compile(block, '<exact zero-turn B cold-context block>', 'exec')
results = []
for case in ['expected_absence', 'unexpected_read_success', 'wrong_error', 'changed_context', 'unexpected_path', 'wrong_home', 'wrong_cwd']:
    native = NS(history_context='captured-exact', history_path=None, launch_directory=Path('/private/work/failed-sync'))
    if case == 'changed_context': native.history_context = 'changed'
    if case == 'unexpected_path': native.history_path = Path('/private/unexpected.jsonl')
    if case == 'wrong_cwd': native.launch_directory = Path('/private/wrong')
    calls = []
    def read(native, caller):
        calls.append('read')
        if case == 'unexpected_read_success': return NS(session=native)
        if case == 'wrong_error': raise HistoryConflict('different storage error')
        raise HistoryConflict('Codex history has no verified path or exact-session index entry')
    scope = {'native_session': lambda *args: native, 'target_b': object(), 'read_registration': lambda x: {},
             'read_context': NS(home=lambda x: Path('/private/wrong') if case == 'wrong_home' else Path('/private/home')),
             'HOME': Path('/private/home'), 'failed_cwd': Path('/private/work/failed-sync'),
             'b': NS(native=NS(history_context='captured-exact')), 'read_with_caller': read,
             'wrong': {'HOME': '/unrelated', 'CODEX_HOME': '/unrelated'}, 'HistoryConflict': HistoryConflict, 'report': {}}
    try:
        exec(compiled, scope)
    except AssertionError:
        assert case != 'expected_absence', case
        assert not scope['report'], case
        outcome = 'refused'
    else:
        assert case == 'expected_absence' and scope['report']['zero_turn_B_cold_history_absent_context_retained'] is True
        assert calls == ['read']
        outcome = 'expected_absence_with_context_retained'
    results.append({'case': case, 'outcome': outcome, 'read_calls': len(calls)})
# The accepted constructor, proof/pump and all remaining sequence statements stay identical.
old = ast.parse((folder / 'owned-core-observed-controller.py').read_text())
new = ast.parse(source)
for name in ['View', 'completed', 'uncertain_once', 'read_with_caller']:
    prior = next(n for n in old.body if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == name)
    current = next(n for n in new.body if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == name)
    assert ast.dump(prior) == ast.dump(current), name
print(json.dumps({'result': 'passed', 'native_invocations': 0, 'Docker_invocations': 0, 'exact_block_cases': results, 'accepted_view_and_delivery_helpers_unchanged': True}, indent=2))
