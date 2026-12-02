"""Real mock GET detects the exact scoped config observer's former counter blind spot."""
import ast
import json
import tempfile
import threading
import urllib.request
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace as NS
import psutil
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
from git_harness.processes import ProcessIdentity
from tests.support.offline_provider import Handler, offline_provider

folder = Path(__file__).parent
capsule = ast.parse((folder / 'native-owned-core-provider.py').read_text())
controller = ast.parse((folder / 'owned-core-provider-controller.py').read_text())
parse = next(n for n in ast.walk(capsule) if isinstance(n, ast.FunctionDef) and n.name == 'parse_request')
functions = [n for n in controller.body if isinstance(n, ast.FunctionDef) and n.name in {'provider_http_count', 'write_import'}]
assert len(functions) == 2
original_parse = Handler.parse_request
results = []
try:
    with tempfile.TemporaryDirectory(prefix='task011-provider-http-') as tmp:
        out = Path(tmp)
        attempts = []
        scope = {'original_parse': original_parse, 'http_attempts': attempts, 'state_lock': threading.Lock(), 'out': out, 'json': json}
        exec(compile(ast.Module(body=[parse], type_ignores=[]), '<exact capsule parse_request>', 'exec'), scope)
        Handler.parse_request = scope['parse_request']
        with offline_provider(steps=(), max_requests=1) as provider:
            for real_get in [False, True]:
                attempts.clear()
                (out / 'provider-http.json').write_text('[]\n')
                report = {'known_native': []}
                child = NS(pid=55, poll=lambda: 0)
                original_popen = lambda *args, **kwargs: child
                processes = NS(Popen=original_popen)
                marker = object()
                def write(request):
                    assert request is marker
                    processes.Popen(['/opt/native/codex', 'app-server', '--listen', 'unix:///tmp/gh-codex-import-fake/control.sock'], cwd=Path('/private/work'))
                    if real_get:
                        with urllib.request.urlopen(provider.url + '/models', timeout=2) as response:
                            assert response.status == 200
                            response.read()
                    return marker
                observe = {'import_config': NS(subprocess=processes), 'report': report, 'http_count': lambda: 0,
                           'identity': lambda pid: ProcessIdentity(pid, 25.0), 'asdict': asdict, 'psutil': psutil,
                           'ADAPTER': NS(write_history=write), 'ProcessIdentity': ProcessIdentity, 'process_alive': lambda x: False,
                           'CLIENT': Path('/opt/native/codex'), 'OUT': out, 'json': json}
                exec(compile(ast.Module(body=functions, type_ignores=[]), '<exact controller HTTP counter and write observer>', 'exec'), observe)
                try:
                    value = observe['write_import'](marker)
                except AssertionError:
                    assert real_get
                    assert 'native_import_config_no_provider_HTTP' not in report
                    outcome = 'real_GET_prevents_zero_HTTP_claim'
                else:
                    assert not real_get and value is marker and report['native_import_config_no_provider_HTTP']
                    outcome = 'no_HTTP_original_result_preserved'
                assert processes.Popen is original_popen
                assert len(provider.requests) == 0
                assert attempts == ([{'method': 'GET', 'path': '/models'}] if real_get else [])
                assert observe['provider_http_count']() == int(real_get)
                results.append({'real_GET': real_get, 'all_HTTP_attempts': list(attempts), 'old_model_counter': len(provider.requests), 'outcome': outcome})
            provider.assert_clean()
finally:
    Handler.parse_request = original_parse
print(json.dumps({'result': 'passed', 'native_invocations': 0, 'Docker_invocations': 0, 'actual_subprocesses': 0, 'exact_boundary_and_controller_cases': results}, indent=2))
