"""Prerequisite checks only. Never execute Claude or another native client."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, '/workspace/works')
from tests.support.native_isolation import enable_loopback, verify_audit, verify_isolation
from tests.support.workspace import Workspace

output = Path('/evidence')
output.mkdir()
report = {'native_invocations': 0}
try:
    enable_loopback()
    report['isolation'] = verify_isolation()
    manifest = json.loads(Path('/opt/native/manifest.json').read_text())
    record = manifest['clients']['claude']
    assert record['version'] == '2.1.295'
    assert hashlib.sha256(Path(record['executable']).read_bytes()).hexdigest() == record['sha256']
    workspace = Workspace(Path('/tmp/composer-native0'))
    environment = workspace.environment
    environment['PATH'] = '/usr/local/bin:/usr/bin:/bin'
    report['tmux'] = shutil.which('tmux', path=environment['PATH'])
    assert report['tmux'], 'tmux absent from the verified image'
    report['audit'] = verify_audit(environment=environment, cwd=workspace.work, strace='/usr/bin/strace')
    report['client'] = {k: record[k] for k in ('version', 'sha256', 'architecture', 'elf_machine')}
    report['result'] = 'passed'
except Exception as error:
    report.update(result='failed', error=repr(error))
finally:
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['result'] == 'passed' else 1)
