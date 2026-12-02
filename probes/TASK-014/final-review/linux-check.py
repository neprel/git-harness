"""Offline portable correction checks in existing private Linux ARM Python image."""
import hashlib
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

product = Path.cwd()
probe = Path('/Users/neprel/W/Dev/N/git-harness/probes/TASK-014/final-review/linux')
probe.mkdir()
image = 'sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb'
commands = []
container = None
report = {'image': image, 'native_client_invocations': 0}
wheel = next((product / 'dist/task014-final-promotion').glob('*.whl'))
report['wheel_sha256'] = hashlib.sha256(wheel.read_bytes()).hexdigest()

def run(argv, timeout=30):
    result = subprocess.run(argv, text=True, capture_output=True, timeout=timeout)
    commands.append({'argv': argv, 'exit': result.returncode})
    if result.returncode:
        (probe / 'failed-command.stdout').write_text(result.stdout)
        (probe / 'failed-command.stderr').write_text(result.stderr)
        raise RuntimeError(f'command exit {result.returncode}; see failed-command logs')
    return result.stdout

try:
    with tempfile.TemporaryDirectory(prefix='task014-final-promotion-linux-') as temporary:
        archive = Path(temporary) / 'source.tar'
        with tarfile.open(archive, 'w') as tar:
            tracked = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', 'c5b61e8', '--', 'works', '.github/workflows'], cwd='/Users/neprel/W/Dev/N/git-harness', text=True).splitlines()
            for name in tracked:
                source = product.parent / name
                if source.is_file():
                    tar.add(source, arcname=name, recursive=False)
        report['source_archive_sha256'] = hashlib.sha256(archive.read_bytes()).hexdigest()
        container = run(['docker', 'create', '--network', 'none', '--init', '--cpus', '2',
                         '--memory', '2g', '--pids-limit', '256', '--cap-drop', 'ALL',
                         '--security-opt', 'no-new-privileges', '--workdir', '/workspace/works',
                         '--entrypoint', '/bin/sleep', image, 'infinity']).strip()
        run(['docker', 'start', container])
        run(['docker', 'cp', str(wheel), container + ':/tmp/' + wheel.name])
        run(['docker', 'cp', str(archive), container + ':/tmp/source.tar'])
        run(['docker', 'exec', container, 'tar', '--no-same-owner', '-xf', '/tmp/source.tar', '-C', '/workspace'])
        inspection = json.loads(run(['docker', 'inspect', container]))[0]
        assert inspection['Mounts'] == [] and inspection['HostConfig']['NetworkMode'] == 'none'
        command = ['docker', 'exec', container, 'env', '-i', 'HOME=/tmp/task014-v1-portable', 'UV_CACHE_DIR=/root/.cache/uv',
                   'PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin',
                   'UV_PYTHON_DOWNLOADS=never', 'uv', 'run', '--no-sync', '--offline', '--locked',
                   '--python', '/workspace/works/.venv/bin/python']
        install = command[:command.index('run')] + ['pip', 'install', '--offline', '--no-deps', '--python', '/workspace/works/.venv/bin/python', '/tmp/' + wheel.name]
        (probe / 'metadata-install.log').write_text(run(install, timeout=60))
        report['runtime'] = run(command + ['python', '-c', 'import sys,platform;print(sys.version);print(platform.machine())']).strip()
        result = run(command + ['pytest', '-q', '--tb=short'], timeout=150)
        (probe / 'full.log').write_text(result)
        run(command + ['coverage', 'json', '-o', '/tmp/task014-coverage.json'])
        run(['docker', 'cp', container + ':/tmp/task014-coverage.json', str(probe / 'coverage.json')])
        totals = json.loads((probe / 'coverage.json').read_text())['totals']
        report['actual_branch_coverage'] = 100 * totals['covered_branches'] / totals['num_branches']
        assert report['actual_branch_coverage'] >= 85
        report['metadata'] = run(command + ['python', '-c', 'from importlib.metadata import version;from git_harness import __version__;assert version("git-harness")==__version__=="1.0.0";print(__version__)']).strip()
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
