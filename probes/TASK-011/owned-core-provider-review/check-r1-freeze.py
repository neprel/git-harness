"""Offline verification of the exact corrected provider preflight; no native calls."""
import ast
import base64
import gzip
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[3]
folder = root / 'probes/TASK-011'
revision = '12e513b'
def blob(path):
    return subprocess.check_output(['git', 'show', revision + ':' + path], cwd=root)
def read(name):
    path = 'probes/TASK-011/' + name
    data = (root / path).read_bytes()
    assert data == blob(path), path
    return data
def sha(data):
    return hashlib.sha256(data).hexdigest()
meta = json.loads(read('owned-core-provider-capsule.json'))
mapping = {
    'controller': 'owned-core-provider-controller.py', 'exporter': 'owned-core-export.py',
    'protocol': 'owned-core-full-protocol.py', 'observer': 'startup-exception-observer.py',
    'generator': 'generate-owned-core-provider.py', 'driver': 'run-owned-core-full.py',
    'script': 'native-owned-core-provider.py', 'bootstrap_script': 'owned-core-provider-bootstrap.py',
}
for key, filename in mapping.items():
    data = read(filename)
    assert sha(data) == meta[key + '_sha256']
    compile(data, filename, 'exec')
script = read(mapping['script']).decode()
tree = ast.parse(script)
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        name = node.targets[0].id
        if name in {'archive', 'wheel'}:
            value = node.value
            if name == 'archive':
                value = value.args[0]
            data = base64.b64decode(ast.literal_eval(value.args[0]))
            if name == 'archive':
                data = gzip.decompress(data)
                assert data == subprocess.check_output(['git', 'archive', meta['source_revision'], 'works', '.github/workflows'], cwd=root)
            else:
                with zipfile.ZipFile(io.BytesIO(data)) as wheel:
                    files = [n for n in wheel.namelist() if n.startswith('git_harness/') and n.endswith(('.py', '.ts'))]
                    assert len(files) == 73
                    for filename in files:
                        expected = subprocess.check_output(['git', 'show', meta['source_revision'] + ':works/src/' + filename], cwd=root)
                        assert wheel.read(filename) == expected
            assert sha(data) == meta[name + '_sha256']
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == 'write_text':
        call = node.value
        if isinstance(call.func.value, ast.Call) and call.func.value.func.id == 'Path':
            filename = Path(ast.literal_eval(call.func.value.args[0])).name
            if filename in mapping.values():
                assert ast.literal_eval(call.args[0]).encode() == read(filename)
start = script.index("  try:\n   report['audited_root_invocations']+=1")
end = script.index("\n assert all(item['destination']", start)
bootstrap = read(mapping['bootstrap_script']).decode()
assert bootstrap == script[:start] + "  report['bootstrap_only_no_native']=True\n" + script[end:]
assert not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'run_audited_client' for n in ast.walk(ast.parse(bootstrap)))
manifest = json.loads(read('owned-core-provider-bootstrap-r1-files.json'))
assert len(manifest) == 15
for path, digest in manifest.items():
    data = (root / path).read_bytes()
    assert sha(data) == digest and data == blob(path), path
driver = json.loads(read('owned-core-provider-bootstrap-r1-driver.txt'))
assert driver['script_sha256'] == meta['bootstrap_script_sha256']
assert driver['driver_sha256'] == meta['driver_sha256']
assert driver['mounts'] == [] and driver['network'] == 'none'
assert driver['exit'] == driver['evidence_copy_exit'] == 0 and driver['container_removed']
report = json.loads(read('owned-core-provider-bootstrap-r1/report.json'))
assert report['result'] == 'passed' and report['audited_root_invocations'] == 0
assert report['native_provider_HTTP_attempts'] == report['provider_final_export'] == []
health = json.loads(report['observer_bootstrap']['stdout'])
assert health['product_files_exact'] == 73 and health['native_invocations'] == 0
assert health['automatic_pth_trace'] and health['synthetic_caught_exit'] == 5
assert report['bootstrap_health_record_archived_and_removed_from_actual_capture']
assert report['HTTP_requests_limit'] == 12 and report['native_views_limit'] == 4
assert [report[k] for k in ['main_requests_limit', 'controller_budget_seconds', 'audit_budget_seconds', 'outer_driver_budget_seconds']] == [6, 95, 103, 120]
print(json.dumps({'freeze': revision, 'result': 'passed', 'hashes_compile': 8, 'runtime_exact': 73, 'bootstrap_SHA_Git_files': len(manifest), 'bootstrap_no_native_exact': True, 'reviewer_native_Docker': 0, 'metadata': meta}, indent=2))
