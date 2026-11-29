"""Offline portable correction checks in existing private Linux ARM Python image."""
import hashlib
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

product = Path.cwd()
probe = Path('/Users/neprel/W/Dev/N/git-harness/probes/TASK-025/reviewer/linux')
image = 'sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb'
commands = []
container = None
report = {'image': image, 'native_client_invocations': 0}

def run(argv, timeout=30):
    result = subprocess.run(argv, text=True, capture_output=True, timeout=timeout)
    commands.append({'argv': argv, 'exit': result.returncode})
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout

try:
    with tempfile.TemporaryDirectory(prefix='task025-linux-') as temporary:
        archive = Path(temporary) / 'source.tar'
        with tarfile.open(archive, 'w') as tar:
            for name in ('src', 'tests', 'pyproject.toml', 'uv.lock'):
                tar.add(product / name, arcname='works/' + name,
                        filter=lambda item: None if '__pycache__' in item.name or item.name.endswith('.pyc') else item)
        report['source_archive_sha256'] = hashlib.sha256(archive.read_bytes()).hexdigest()
        container = run(['docker', 'create', '--network', 'none', '--init', '--cpus', '2',
                         '--memory', '2g', '--pids-limit', '256', '--cap-drop', 'ALL',
                         '--security-opt', 'no-new-privileges', '--workdir', '/workspace/works',
                         '--entrypoint', '/bin/sleep', image, 'infinity']).strip()
        run(['docker', 'start', container])
        run(['docker', 'cp', str(archive), container + ':/tmp/source.tar'])
        run(['docker', 'exec', container, 'tar', '--no-same-owner', '-xf', '/tmp/source.tar', '-C', '/workspace'])
        inspection = json.loads(run(['docker', 'inspect', container]))[0]
        assert inspection['Mounts'] == [] and inspection['HostConfig']['NetworkMode'] == 'none'
        command = ['docker', 'exec', container, 'env', '-i', 'HOME=/tmp/task025-portable',
                   'PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin',
                   'UV_PYTHON_DOWNLOADS=never', 'uv', 'run', '--no-sync', '--offline', '--locked',
                   '--python', '/workspace/works/.venv/bin/python']
        report['runtime'] = run(command + ['python', '-c', 'import sys,platform;print(sys.version);print(platform.machine())']).strip()
        result = run(command + ['pytest', '-q', '--no-cov',
                     'tests/integration/test_claude_finalization.py',
                     'tests/unit/test_claude_supervisor.py', 'tests/unit/test_claude_launch.py',
                     'tests/integration/test_claude_materialization.py'], timeout=90)
        (probe / 'linux-focused.log').write_text(result)
        report['result'] = 'passed'
except Exception as error:
    report['error'] = repr(error)
finally:
    if container:
        run(['docker', 'rm', '--force', container])
        report['container_removed'] = True
    (probe / 'linux-report.json').write_text(json.dumps(report, indent=2) + '\n')
    (probe / 'linux-commands.json').write_text(json.dumps(commands, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report.get('result') == 'passed' else 1)
