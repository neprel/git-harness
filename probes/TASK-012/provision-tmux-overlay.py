"""Approved test-only Debian tmux overlay; never invoke a native client."""
import hashlib
import json
import subprocess
from pathlib import Path

root = Path.cwd().parent / 'probes/TASK-012'
base = json.loads((root / 'arm64-295-provision.json').read_text())['local_image']
commands = []
report = {'base_image': base, 'native_invocations': 0}
container = None


def run(argv, timeout=60):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    commands.append({'argv': argv, 'exit': result.returncode})
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout


try:
    container = run(['docker', 'create', '--platform', 'linux/arm64', '--network', 'bridge', '--entrypoint', '/bin/sh', base, '-c', 'exec sleep infinity']).strip()
    run(['docker', 'start', container])
    info = json.loads(run(['docker', 'inspect', container]))[0]
    assert info['Mounts'] == []
    report['mounts'] = []
    before = run(['docker', 'exec', container, '/usr/local/bin/python', '-c', "import hashlib,json;from pathlib import Path;m=json.loads(Path('/opt/native/manifest.json').read_text());c=m['clients']['claude'];assert c['version']=='2.1.295';assert hashlib.sha256(Path(c['executable']).read_bytes()).hexdigest()==c['sha256'];print(json.dumps(m,sort_keys=True))"])
    report['manifest_sha256_before'] = hashlib.sha256(before.encode()).hexdigest()
    update = run(['docker', 'exec', container, 'env', '-i', 'PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin', 'DEBIAN_FRONTEND=noninteractive', 'apt-get', 'update'], 180)
    (root / 'tmux-overlay-apt-update.log').write_text(update)
    install = run(['docker', 'exec', container, 'env', '-i', 'PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin', 'DEBIAN_FRONTEND=noninteractive', 'apt-get', 'install', '--yes', '--no-install-recommends', '--no-upgrade', 'tmux'], 180)
    (root / 'tmux-overlay-apt-install.log').write_text(install)
    report['packages'] = run(['docker', 'exec', container, 'dpkg-query', '-W', '-f=${Package} ${Version} ${Architecture}\n', 'tmux', 'libevent-core-2.1-7', 'libutempter0']).splitlines()
    after = run(['docker', 'exec', container, '/usr/local/bin/python', '-c', "import hashlib,json;from pathlib import Path;m=json.loads(Path('/opt/native/manifest.json').read_text());c=m['clients']['claude'];assert hashlib.sha256(Path(c['executable']).read_bytes()).hexdigest()==c['sha256'];print(json.dumps(m,sort_keys=True))"])
    assert before == after
    report['manifest_sha256_after'] = hashlib.sha256(after.encode()).hexdigest()
    run(['docker', 'network', 'disconnect', 'bridge', container])
    report['image'] = run(['docker', 'commit', container]).strip()
    report['result'] = 'provisioned_without_client_execution'
except Exception as error:
    report.update(result='failed', error=repr(error))
finally:
    if container:
        run(['docker', 'rm', '--force', container])
        report['container_removed'] = True
    (root / 'tmux-overlay.json').write_text(json.dumps(report, indent=2) + '\n')
    (root / 'tmux-overlay-commands.json').write_text(json.dumps(commands, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['result'] == 'provisioned_without_client_execution' else 1)
