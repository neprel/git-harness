"""Provision public pinned artifacts only; never execute Codex. Run from works/."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

root = Path.cwd().parent
evidence = root / 'probes/TASK-011'
report = {'native_clients_executed': 0, 'source': '68b475727e567ebe82f32228a3c58c819d795403'}
commands = []
container = None

def run(argv, timeout=60):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    commands.append({'argv': argv, 'exit': result.returncode})
    if result.returncode:
        raise RuntimeError(result.stderr + result.stdout)
    return result.stdout.strip()

try:
    with tempfile.TemporaryDirectory(prefix='task011-provision-') as temporary:
        archive = Path(temporary) / 'works.tar'
        run(['git', '-C', str(root), 'archive', '--format=tar', '-o', str(archive), report['source'], 'works'])
        report['source_archive_sha256'] = hashlib.sha256(archive.read_bytes()).hexdigest()
        image = 'sha256:087d8647f2dc569041734600b4512933b59b700a84fbe6bc31f4f5a72aaa4404'
        container = run(['docker', 'create', '--platform', 'linux/arm64', '--init', '--cpus', '2', '--memory', '2g', '--pids-limit', '256', '--cap-drop', 'ALL', '--cap-add', 'SYS_PTRACE', '--security-opt', 'no-new-privileges', '--workdir', '/workspace/works', '--entrypoint', '/bin/sh', image, '-c', 'exec sleep infinity'])
        run(['docker', 'start', container])
        run(['docker', 'cp', str(archive), container + ':/tmp/works.tar'])
        run(['docker', 'exec', container, '/bin/sh', '-c', 'mkdir -p /workspace /tmp/provision-home && tar -xf /tmp/works.tar -C /workspace && rm /tmp/works.tar'])
        result = run(['docker', 'exec', container, 'env', '-i', 'HOME=/tmp/provision-home', 'PATH=/usr/local/bin:/usr/bin:/bin', 'uv', 'run', '--no-project', '--python', '/usr/local/bin/python', 'scripts/provision_native.py', '--destination', '/opt/native', '--client', 'codex'], timeout=400)
        (evidence / 'arm64-provision.stdout').write_text(result + '\n')
        manifest = run(['docker', 'exec', container, 'cat', '/opt/native/manifest.json'])
        (evidence / 'arm64-provision-manifest.json').write_text(manifest + '\n')
        run(['docker', 'network', 'disconnect', 'bridge', container])
        inspect = json.loads(run(['docker', 'inspect', container]))[0]
        assert not inspect['Mounts'] and not inspect['NetworkSettings']['Networks']
        report['mounts'] = inspect['Mounts']
        report['networks_after_provision'] = inspect['NetworkSettings']['Networks']
        report['local_image'] = run(['docker', 'commit', container], timeout=90)
        report['result'] = 'provisioned_without_client_execution'
except Exception as error:
    report['result'] = 'failed'
    report['error'] = str(error)
finally:
    if container:
        run(['docker', 'rm', '--force', container])
        report['container_removed'] = True
    (evidence / 'arm64-provision.json').write_text(json.dumps(report, indent=2) + '\n')
    (evidence / 'arm64-provision-commands.json').write_text(json.dumps(commands, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['result'].startswith('provisioned') else 1)
