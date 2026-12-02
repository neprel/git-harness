"""Private installed Linux artifact parity/public API check; no native client."""

import ast
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

root = Path.cwd().parent
assert Path.cwd() == root / 'works'
dest = root / 'probes/TASK-012/final-review/linux-installed'
dest.mkdir()
image = 'sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb'
wheel = Path('/tmp/git-harness-review-TASK-012-final/works/dist/git_harness-0.1.0-py3-none-any.whl')
report = {'image':image, 'wheel_sha256':hashlib.sha256(wheel.read_bytes()).hexdigest(), 'native_invocations':0}
commands=[];container=None

def run(args, timeout=30):
    result=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
    commands.append({'argv':args,'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
    assert result.returncode==0, result.stderr
    return result.stdout.strip()

try:
    with zipfile.ZipFile(wheel) as package:
        hashes={n[len('git_harness/'):]:hashlib.sha256(package.read(n)).hexdigest() for n in package.namelist() if n.startswith('git_harness/') and n.endswith(('.py','.ts'))}
    assert len(hashes)==82
    tree=ast.parse((root/'probes/TASK-012/public-installed-check.py').read_text())
    payload=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='payload' for t in n.targets))
    code='''import hashlib,json,platform,sys
from pathlib import Path
import git_harness
assert sys.platform=='linux' and platform.machine()=='aarch64'
p=Path(git_harness.__file__).parent
assert 'site-packages' in str(p)
h=json.loads(Path('/tmp/runtime-hashes.json').read_text())
assert len(h)==82 and all(hashlib.sha256((p/n).read_bytes()).hexdigest()==d for n,d in h.items())
print(json.dumps({'runtime82_exact':True,'installed_origin':str(p),'platform':'linux/aarch64','native_invocations':0}))
'''+payload
    container=run(['docker','create','--network','none','--init','--cap-drop','ALL','--security-opt','no-new-privileges','--workdir','/tmp/private-installed','--entrypoint','/bin/sh',image,'-c','exec sleep infinity'])
    run(['docker','start',container]);info=json.loads(run(['docker','inspect',container]))[0]
    assert not info['Mounts'] and info['HostConfig']['NetworkMode']=='none'
    report.update(mounts=[],network='none')
    with tempfile.TemporaryDirectory(prefix='task012-installed-') as temporary:
        path=Path(temporary);(path/'runtime-hashes.json').write_text(json.dumps(hashes));(path/'check.py').write_text(code)
        for source,target in [(wheel,'/tmp/'+wheel.name),(path/'runtime-hashes.json','/tmp/runtime-hashes.json'),(path/'check.py','/tmp/check.py')]:run(['docker','cp',str(source),container+':'+target])
    run(['docker','exec',container,'mkdir','-p','/tmp/private-installed'])
    run(['docker','exec','--workdir','/workspace/works',container,'uv','pip','install','--python','/workspace/works/.venv/bin/python','--no-deps','--no-index','--reinstall','/tmp/'+wheel.name])
    report['installed_checks']=run(['docker','exec',container,'env','-i','HOME=/tmp/private-installed/home','PATH=/workspace/works/.venv/bin:/usr/bin:/bin','/workspace/works/.venv/bin/python','-I','-B','/tmp/check.py'])
    report['result']='passed'
except Exception as error:
    report.update(result='failed',error=repr(error))
finally:
    if container:
        run(['docker','rm','--force',container]);report['container_removed']=True
    (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n');(dest/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report.get('result')=='passed' else 1)
