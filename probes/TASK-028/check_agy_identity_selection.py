"""Actual Mac bytes with modeled ancestry; verify exact guards without a client."""
import ast
import hashlib
import json
import os
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from git_harness.harnesses.antigravity import native, runtime
from git_harness.history import HistoryConflict

body = ast.parse(Path(native.__file__).read_text()).body
names = {'PIN', 'BINARY_SIZE', 'MAC_INTEL', 'SUPPORTED'}
declarations = [n for n in body if (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in n.targets)) or (isinstance(n, ast.If) and ast.unparse(n.test) == 'MAC_INTEL')]
selected = {}
for os_name, machine, size in [('linux', 'aarch64', 263738080), ('darwin', 'x86_64', 239817072)]:
    context = {'sys': SimpleNamespace(platform=os_name), 'platform': SimpleNamespace(machine=lambda: machine)}
    exec(compile(ast.Module(body=declarations, type_ignores=[]), str(native.__file__), 'exec'), context)
    assert context['SUPPORTED'] and context['BINARY_SIZE'] == size
    selected[os_name] = {k: context[k] for k in ('PIN', 'BINARY_SIZE', 'SUPPORTED')}
private = Path(Path('/tmp/task028-static-macos-pins-location').read_text())
binary = private / 'antigravity.data'
assert binary.stat().st_size == selected['darwin']['BINARY_SIZE']
real_digest = hashlib.file_digest
rows = []
with tempfile.TemporaryDirectory(prefix='task028-identity-data-') as temporary:
    home = Path(temporary).resolve()
    for case in ('valid', 'wrong_size', 'wrong_hash', 'foreign_uid'):
        calls = []
        def digest(*args):
            calls.append(True)
            return real_digest(*args)
        process = SimpleNamespace(exe=lambda: str(binary), parent=lambda: None,
                                  cwd=lambda: str(home), uids=lambda: SimpleNamespace(real=os.geteuid() + (case == 'foreign_uid')),
                                  environ=lambda: {'HOME': str(home)})
        with patch.object(native, 'SUPPORTED', True), patch.object(native, 'BINARY_SIZE', selected['darwin']['BINARY_SIZE'] + (case == 'wrong_size')), patch.object(native, 'PIN', '0' * 64 if case == 'wrong_hash' else selected['darwin']['PIN']), patch.object(runtime, '_process', lambda _: process), patch.object(runtime.hashlib, 'file_digest', digest):
            try:
                origin, cwd, actual_home, environment = runtime.native_parent()
            except HistoryConflict:
                accepted = False
            else:
                assert origin is process and cwd == home and actual_home == home
                accepted = True
        assert accepted == (case == 'valid')
        rows.append({'case': case, 'accepted': accepted, 'actual_file_hash_calls': len(calls)})
result = {'native_invocations': 0, 'scope': 'source/data model only; full prior hosted failure chain remains unproved',
          'selected': selected, 'actual_mac_data_cases': rows}
Path(__file__).with_name('agy-identity-data-controls.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result))
