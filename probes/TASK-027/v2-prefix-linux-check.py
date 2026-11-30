"""Offline portable correction checks in existing private Linux ARM Python image."""
import hashlib
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

product = Path.cwd()
probe = product.parent / 'probes/TASK-027/v2-prefix-linux'
probe.mkdir()
image = 'sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a'
commands = []
container = None
report = {'image': image, 'native_client_invocations': 0}
wheel = next((product / 'dist/task027-v2-prefix').glob('*.whl'))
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
    with tempfile.TemporaryDirectory(prefix='task027-v2-prefix-linux-') as temporary:
        archive = Path(temporary) / 'source.tar'
        with tarfile.open(archive, 'w') as tar:
            tracked = subprocess.check_output(['git', 'ls-files', 'works', '.github/workflows'], cwd=product.parent, text=True).splitlines()
            tracked += subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard', 'works/tests/native/claude/channel_capsule.py', 'works/tests/native/claude/channel_controller.py', 'works/tests/native/claude/channel_fixture.py', 'works/tests/native/claude/channel_tls.py', 'works/tests/native/claude/channel_trace.py', 'works/tests/native/claude/channel_strace.py', 'works/tests/unit/test_claude_channel_native_suite.py', 'works/tests/unit/test_claude_channel_native_proof.py', 'works/tests/fixtures/claude/channel-2.1.295-graph.json', 'works/tests/fixtures/claude/channel-2.1.295-shutdown.json', 'works/tests/fixtures/claude/channel-2.1.295-shutdown.trace'], cwd=product.parent, text=True).splitlines()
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
        command = ['docker', 'exec', container, 'env', '-i', 'HOME=/tmp/task027-portable', 'UV_CACHE_DIR=/root/.cache/uv',
                   'PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin',
                   'UV_PYTHON_DOWNLOADS=never', 'uv', 'run', '--no-sync', '--offline', '--locked',
                   '--python', '/workspace/works/.venv/bin/python']
        install = command[:command.index('run')] + ['pip', 'install', '--offline', '--no-deps', '--python', '/workspace/works/.venv/bin/python', '/tmp/' + wheel.name, '--reinstall-package', 'git-harness']
        (probe / 'metadata-install.log').write_text(run(install, timeout=60))
        report['runtime'] = run(command + ['python', '-c', 'import sys,platform;print(sys.version);print(platform.machine())']).strip()
        report['installed_runtime_files_verified'] = int(run(command + ['python', '-c', 'import pathlib,zipfile,git_harness;root=pathlib.Path(git_harness.__file__).parent;assert ".venv/lib/" in str(root);archive=zipfile.ZipFile("/tmp/git_harness-1.0.0-py3-none-any.whl");names=[n for n in archive.namelist() if n.startswith("git_harness/") and pathlib.Path(n).suffix in {".py",".ts"}];assert len(names)==95;assert all((root/n.removeprefix("git_harness/")).read_bytes()==archive.read(n) for n in names);print(len(names))']))
        result = run(command + ['pytest', '-q', '--tb=short'], timeout=150)
        (probe / 'full.log').write_text(result)
        run(command + ['coverage', 'json', '-o', '/tmp/task027-coverage.json'])
        run(['docker', 'cp', container + ':/tmp/task027-coverage.json', str(probe / 'coverage.json')])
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
