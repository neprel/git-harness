"""Only manager-coordinated affected selections; no overwrite/retry or acceptance change."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
mode = sys.argv[1]
assert mode in {'claude', 'agy', 'cycle'}
assert not (HERE / (mode + '-result.json')).exists()
source = json.loads((HERE / 'source.json').read_text())
scripts = json.loads((HERE / 'scripts.json').read_text())
for name, digest in scripts.items():
    assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
assert subprocess.check_output(['docker', 'image', 'inspect', source['image'], '--format', '{{.Id}}'], text=True).strip() == source['image_id']
argv = json.loads((HERE.parent / 'correction-A1/codex-result.json').read_text())['argv']
argv[argv.index('--name') + 1] = 'git-harness-task044-relay-' + mode
index = argv.index('git-harness-task044-a1:local')
argv[index] = source['image']
if mode == 'claude':
    argv = argv[:index + 1] + ['run', '--locked', '--offline', '--no-sync', 'python', '/tmp/task044-entry.py']
else:
    argv[argv.index('--client') + 1] = 'antigravity' if mode == 'agy' else 'codex'
    if mode == 'cycle':
        argv[argv.index('--suite') + 1] = 'cycle'
record = {'mode': mode, 'argv': argv, 'image_id': source['image_id'], 'source_manifest_sha256': hashlib.sha256((HERE / 'source.json').read_bytes()).hexdigest(), 'script_manifest_sha256': hashlib.sha256((HERE / 'scripts.json').read_bytes()).hexdigest(), 'diagnostic_only': mode == 'claude'}
container = subprocess.check_output(argv, text=True).strip()
record['container'] = container
try:
    if mode == 'claude':
        subprocess.run(['docker', 'cp', str(HERE / 'claude_capture_entry.py'), container + ':/tmp/task044-entry.py'], check=True)
    (HERE / 'active.json').write_text(json.dumps(record, indent=2) + '\n')
    with (HERE / (mode + '.log')).open('w') as log:
        result = subprocess.run(['docker', 'start', '--attach', container], stdout=log, stderr=subprocess.STDOUT)
    record['exit'] = result.returncode
    names = ['native-acceptance.json'] if mode != 'claude' else [
        'task044-claude-instrumentation.json', 'task044-claude-events.jsonl',
        'task044-claude-pane.jsonl', 'task044-claude-core.jsonl', 'task044-claude-report.json',
    ]
    record['copied'] = {}
    for name in names:
        target = HERE / (mode + '-' + name)
        assert not target.exists()
        record['copied'][name] = subprocess.run(['docker', 'cp', container + ':/tmp/' + name, str(target)], capture_output=True).returncode == 0
finally:
    subprocess.run(['docker', 'rm', '-f', container], check=True, stdout=subprocess.DEVNULL)
    record['removed'] = True
    (HERE / (mode + '-result.json')).write_text(json.dumps(record, indent=2) + '\n')
print(mode, record.get('exit'), record.get('copied'))
