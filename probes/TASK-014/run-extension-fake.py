"""Finite source/fake execution in pinned Node; never execute Pi or its SDK."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path.cwd().parent
probe = root / 'probes/TASK-014'
destination = probe / (sys.argv[1] if len(sys.argv) == 2 else 'extension-fake-result')
destination.mkdir()
image = 'sha256:71f4d26ace0d143ebcf215e6f4721783cfb5abfe5755c9f2fe1f6b8b47b7cb50'
commands = []
container = None
report = {'image': image, 'pi_launches': 0, 'model_calls': 0, 'native_claim': False}

def run(argv, timeout=30, check=True):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    commands.append({'argv': argv, 'exit': result.returncode})
    if check and result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result

try:
    with tempfile.TemporaryDirectory(prefix='gh-pi-source-') as temporary:
        stage = Path(temporary)
        template = root / 'works/src/git_harness/harnesses/pi/extension.ts'
        source = template.read_text()
        transformed = source.replace('"@earendil-works/pi-coding-agent"', '"./fake-sdk.mts"').replace(
            '__GIT_HARNESS_HELPER__', json.dumps(['/usr/local/bin/python', '/tmp/extension-fake-helper.py']))
        (stage / 'extension-candidate.mts').write_text(transformed)
        (stage / 'fake-sdk.mts').write_text(
            'export type ExtensionAPI=any; export type ExtensionContext=any;\n'
            'export const VERSION="0.80.6"; export const getAgentDir=()=>"/tmp/fake-profile";\n')
        for name in ('extension-fake.mjs', 'extension-fake-helper.py'):
            (stage / name).write_bytes((probe / name).read_bytes())
        report['source_sha256'] = hashlib.sha256(template.read_bytes()).hexdigest()
        report['files'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in stage.iterdir()}
        container = run(['docker', 'create', '--platform', 'linux/arm64', '--network', 'none',
                         '--init', '--memory', '1g', '--cpus', '2', '--pids-limit', '32',
                         '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
                         '--workdir', '/tmp', '--entrypoint', '/bin/sleep', image, 'infinity']).stdout.strip()
        run(['docker', 'start', container])
        inspection = json.loads(run(['docker', 'inspect', container]).stdout)[0]
        assert inspection['Mounts'] == [] and inspection['HostConfig']['NetworkMode'] == 'none'
        run(['docker', 'cp', str(stage) + '/.', container + ':/tmp'])
        bootstrap = (
            "import hashlib,json,os\nfrom pathlib import Path\n"
            "m=json.loads(Path('/opt/native/manifest.json').read_text())\n"
            "node=Path(m['node']['directory'])/'bin/node'\n"
            "assert hashlib.sha256(node.read_bytes()).hexdigest()=='79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f'\n"
            "os.execve(str(node),[str(node),'--experimental-strip-types','/tmp/extension-fake.mjs'],"
            "{'HOME':'/tmp','PATH':'/usr/local/bin:/usr/bin:/bin'})\n"
        )
        result = run(['docker', 'exec', container, '/usr/local/bin/python', '-c', bootstrap], check=False)
        (destination / 'stdout').write_text(result.stdout)
        (destination / 'stderr').write_text(result.stderr)
        report['exit'] = result.returncode
        for name in ('fake-result.json', 'fake-helper-calls.jsonl'):
            run(['docker', 'cp', container + ':/tmp/' + name, str(destination / name)], check=False)
except Exception as error:
    report['error'] = repr(error)
finally:
    if container:
        run(['docker', 'rm', '--force', container])
        report['container_removed'] = True
    (destination / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    (destination / 'commands.json').write_text(json.dumps(commands, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(report.get('exit', 1))
