"""Exact test-only config-child observation: no native/Docker or result replacement."""
import ast
import json
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace as NS
import psutil
from git_harness.processes import ProcessIdentity
from git_harness.history import HistoryConflict

folder = Path(__file__).parent
old = ast.parse((folder / 'owned-core-zero-turn-controller.py').read_text())
new = ast.parse((folder / 'owned-core-provider-controller.py').read_text())
for prior in old.body:
    if isinstance(prior, (ast.FunctionDef, ast.ClassDef)):
        current = next(n for n in new.body if type(n) is type(prior) and n.name == prior.name)
        assert ast.dump(prior) == ast.dump(current), prior.name
observer = next(n for n in new.body if isinstance(n, ast.FunctionDef) and n.name == 'write_import')
code = compile(ast.Module(body=[observer], type_ignores=[]), '<exact config-child observer>', 'exec')
results = []
for mode in ['success', 'no_child', 'two_children', 'alive', 'nonzero_exit', 'unknown_identity', 'extra_HTTP', 'original_error']:
    report = {'known_native': []}
    spawned = []
    counts = [5]
    class Child:
        def __init__(self): self.pid = 55 + len(spawned)
        def poll(self): return None if mode == 'alive' else (5 if mode == 'nonzero_exit' else 0)
    def original(*args, **kwargs):
        child = Child();spawned.append(child);return child
    processes = NS(Popen=original)
    marker = object()
    failure = HistoryConflict('original product query failure')
    def write(request):
        assert request is marker
        for _ in range(0 if mode == 'no_child' else (2 if mode == 'two_children' else 1)):
            processes.Popen(['/opt/native/codex', 'app-server', '--listen', 'unix:///tmp/gh-codex-import-fake/control.sock'], cwd=Path('/private/work'))
        if mode == 'original_error': raise failure
        if mode == 'extra_HTTP': counts[0] += 1
        return marker
    def identity(pid):
        if mode == 'unknown_identity': raise psutil.NoSuchProcess(pid)
        return ProcessIdentity(pid, 25.0)
    scope = {'import_config': NS(subprocess=processes), 'report': report, 'http_count': lambda: counts[0], 'provider_http_count': lambda: counts[0],
             'identity': identity, 'asdict': asdict, 'psutil': psutil, 'ADAPTER': NS(write_history=write),
             'ProcessIdentity': ProcessIdentity, 'process_alive': lambda x: mode == 'alive', 'CLIENT': Path('/opt/native/codex')}
    exec(code, scope)
    try:
        value = scope['write_import'](marker)
    except HistoryConflict as error:
        assert mode == 'original_error' and error is failure
        outcome = 'original_error_preserved'
    except AssertionError:
        assert mode not in ['success', 'original_error']
        outcome = 'refused'
    else:
        assert mode == 'success' and value is marker
        assert report['native_import_config_no_provider_HTTP'] is True
        outcome = 'same_real_product_result'
    assert processes.Popen is original
    assert len(report['native_import_config_children']) == len(spawned)
    results.append({'case': mode, 'outcome': outcome, 'recorded_children': len(spawned)})
print(json.dumps({'result': 'passed', 'native_invocations': 0, 'Docker_invocations': 0, 'all_existing_helpers_AST_identical': True, 'exact_observation_cases': results}, indent=2))
