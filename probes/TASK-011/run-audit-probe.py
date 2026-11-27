"""From works/: run a synthetic audit preflight, never a native client."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path.cwd().parent
EVIDENCE = ROOT / 'probes/TASK-011'
parser = argparse.ArgumentParser()
parser.add_argument('--architecture', choices=('amd64', 'arm64'), required=True)
parser.add_argument('--revision', required=True)
args = parser.parse_args()
args.revision = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', args.revision], text=True).strip()
image = json.loads((EVIDENCE / f'prerequisites-{args.architecture}-image.json').read_text())['image']
commands, container = [], None
prefix = args.architecture + '-audit'
report = {'source': args.revision, 'image': image, 'platform': 'linux/' + args.architecture,
          'native_clients_executed': 0}


def run(arguments, timeout=60, check=True):
    result = subprocess.run(arguments, capture_output=True, text=True, timeout=timeout)
    commands.append({'argv': arguments, 'exit': result.returncode})
    if check and result.returncode:
        raise RuntimeError(result.stderr)
    return result


try:
    with tempfile.TemporaryDirectory(prefix='task011-audit-snapshot-') as temporary:
        archive = Path(temporary) / 'works.tar'
        run(['git', '-C', str(ROOT), 'archive', '--format=tar', '-o', str(archive), args.revision, 'works'])
        report['source_archive_sha256'] = hashlib.sha256(archive.read_bytes()).hexdigest()
        script = EVIDENCE / 'isolation-probe.py'
        report['probe_script_sha256'] = hashlib.sha256(script.read_bytes()).hexdigest()
        container = run(['docker', 'create', '--platform', 'linux/' + args.architecture, '--init',
                         '--network', 'none', '--cpus', '2', '--memory', '2g', '--pids-limit', '256',
                         '--cap-drop', 'ALL', '--cap-add', 'SYS_PTRACE', '--security-opt', 'no-new-privileges',
                         '--workdir', '/workspace/works', '--entrypoint', '/bin/sh', image,
                         '-c', 'exec sleep infinity']).stdout.strip()
        run(['docker', 'start', container])
        run(['docker', 'cp', str(archive), f'{container}:/tmp/works.tar'])
        run(['docker', 'cp', str(script), f'{container}:/tmp/isolation-probe.py'])
        run(['docker', 'exec', container, '/bin/sh', '-c',
             'mkdir -p /workspace && tar -xf /tmp/works.tar -C /workspace && rm /tmp/works.tar'])
        inspection = json.loads(run(['docker', 'inspect', container]).stdout)[0]
        report.update(mounts=inspection['Mounts'], network_mode=inspection['HostConfig']['NetworkMode'],
                      cap_add=inspection['HostConfig']['CapAdd'])
        assert report['mounts'] == [] and report['network_mode'] == 'none'
        result = run(['docker', 'exec', container, '/usr/local/bin/python', '/tmp/isolation-probe.py'],
                     timeout=90, check=False)
        (EVIDENCE / (prefix + '-probe.json')).write_text(result.stdout)
        (EVIDENCE / (prefix + '-probe.stderr')).write_text(result.stderr)
        report.update(exit=result.returncode, result='passed' if result.returncode == 0 else 'unavailable')
finally:
    if container:
        run(['docker', 'rm', '--force', container])
        report['container_removed'] = True
    (EVIDENCE / (prefix + '-driver.json')).write_text(json.dumps(report, indent=2) + '\n')
    (EVIDENCE / (prefix + '-commands.json')).write_text(json.dumps(commands, indent=2) + '\n')
print(json.dumps(report, indent=2))
