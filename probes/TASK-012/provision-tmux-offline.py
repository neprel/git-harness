"""Reuse authenticated TASK-011 Debian packages; no native/tmux execution."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

root = Path.cwd().parent / 'probes'
prior = json.loads((root / 'TASK-011/footer-tmux-infrastructure-verification.json').read_text())
expected = json.loads((root / 'TASK-011/footer-tmux-provision-second/provision.json').read_text())['deb_artifacts']
base = json.loads((root / 'TASK-012/arm64-295-provision.json').read_text())['local_image']
report = {'base_image': base, 'package_image': prior['fresh_final_image'], 'native_invocations': 0, 'tmux_invocations': 0, 'commands': []}
containers = []


def run(argv, timeout=60):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    report['commands'].append({'argv': argv, 'exit': result.returncode})
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout


def create(image):
    cid = run(['docker', 'create', '--platform', 'linux/arm64', '--network', 'none', '--entrypoint', '/bin/sh', image, '-c', 'exec sleep infinity']).strip()
    containers.append(cid)
    run(['docker', 'start', cid])
    info = json.loads(run(['docker', 'inspect', cid]))[0]
    assert info['Mounts'] == [] and info['HostConfig']['NetworkMode'] == 'none'
    return cid


snapshot = '''import hashlib,json;from pathlib import Path
m=json.loads(Path('/opt/native/manifest.json').read_text())
assert m['clients']['claude']['version']=='2.1.295'
a={name:hashlib.sha256(Path(row['executable']).read_bytes()).hexdigest() for name,row in m['clients'].items()}
assert a['claude']==m['clients']['claude']['sha256']
a['node']=hashlib.sha256((Path(m['node']['directory'])/'bin/node').read_bytes()).hexdigest()
a['manifest']=hashlib.sha256(Path('/opt/native/manifest.json').read_bytes()).hexdigest()
print(json.dumps(a,sort_keys=True))'''

try:
    donor, target = create(report['package_image']), create(base)
    source_os = run(['docker', 'exec', donor, 'cat', '/etc/os-release'])
    assert source_os == run(['docker', 'exec', target, 'cat', '/etc/os-release'])
    assert run(['docker', 'exec', target, 'dpkg', '--print-architecture']).strip() == 'arm64'
    report['os_release'] = source_os
    report['native_before'] = json.loads(run(['docker', 'exec', target, '/usr/local/bin/python', '-c', snapshot]))
    query = ['dpkg-query', '-W', '-f=${Package}\t${Version}\t${Architecture}\n']
    before = run(['docker', 'exec', target, *query])
    with tempfile.TemporaryDirectory(prefix='task012-tmux-') as temporary:
        run(['docker', 'cp', donor + ':/opt/task011-tmux/debs/.', temporary])
        paths = sorted(Path(temporary).glob('*.deb'))
        assert {p.name for p in paths} == {row['filename'] for row in expected}
        by_name = {row['filename']: row for row in expected}
        for path in paths:
            assert hashlib.sha256(path.read_bytes()).hexdigest() == by_name[path.name]['sha256']
        report['packages'] = [{key: row[key] for key in ('filename', 'package', 'version', 'architecture', 'sha256')} for row in expected]
        run(['docker', 'exec', target, 'mkdir', '/tmp/task012-debs'])
        for path in paths:
            run(['docker', 'cp', str(path), target + ':/tmp/task012-debs/' + path.name])
        install = run(['docker', 'exec', target, 'env', '-i', 'PATH=/usr/sbin:/usr/bin:/sbin:/bin', 'DEBIAN_FRONTEND=noninteractive', 'dpkg', '--install', *['/tmp/task012-debs/' + p.name for p in paths]])
        (root / 'TASK-012/tmux-offline-install.log').write_text(install)
    after = run(['docker', 'exec', target, *query])
    old = {line.split('\t')[0]: line for line in before.splitlines()}
    changed = [line for line in after.splitlines() if old.get(line.split('\t')[0]) != line]
    assert {line.split('\t')[0] for line in changed} <= {row['package'] for row in expected}
    assert 'tmux' in {line.split('\t')[0] for line in changed}
    report['changed_packages'] = changed
    report['native_after'] = json.loads(run(['docker', 'exec', target, '/usr/local/bin/python', '-c', snapshot]))
    assert report['native_before'] == report['native_after']
    run(['docker', 'exec', target, 'rm', '-r', '/tmp/task012-debs'])
    report['image'] = run(['docker', 'commit', target]).strip()
    report['result'] = 'provisioned_offline_without_native_or_tmux_execution'
except Exception as error:
    report.update(result='failed', error=repr(error))
finally:
    report['cleanup'] = []
    for cid in containers:
        run(['docker', 'rm', '--force', cid])
        report['cleanup'].append(cid)
    (root / 'TASK-012/tmux-offline-overlay.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['result'].startswith('provisioned') else 1)
