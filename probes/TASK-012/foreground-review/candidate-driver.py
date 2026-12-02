"""Copy frozen wheel and literal OS probe to private offline Docker; no native client."""
import hashlib,json,subprocess
from pathlib import Path
root=Path.cwd().parent;evidence=root/'probes/TASK-012';dest=evidence/'foreground-review/candidate';dest.mkdir()
image='sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a'
wheel=Path('/tmp/git-harness-review-TASK-012-foreground/works/dist/git_harness-0.1.0-py3-none-any.whl')
assert hashlib.sha256(wheel.read_bytes()).hexdigest()=='27611ebb2acb9aa750f8c8966529cb8e2e5e7cd377da196332b501ebc186ea26'
commands=[];container=None;report={'native_client_invocations':0,'image':image,'source_revision':'4268859','wheel_sha256':'27611ebb2acb9aa750f8c8966529cb8e2e5e7cd377da196332b501ebc186ea26'}
def run(args,timeout=30):
 r=subprocess.run(args,capture_output=True,text=True,timeout=timeout);commands.append({'argv':args,'exit':r.returncode,'stderr':r.stderr});assert r.returncode==0,r.stderr;return r.stdout
try:
 container=run(['docker','create','--network','none','--init','--cap-drop','ALL','--security-opt','no-new-privileges','--entrypoint','/bin/sh',image,'-c','exec sleep infinity']).strip()
 run(['docker','start',container]);v=json.loads(run(['docker','inspect',container]))[0];assert v['Mounts']==[] and v['HostConfig']['NetworkMode']=='none';report.update(mounts=[],network='none')
 run(['docker','cp',str(wheel),container+':/tmp/'+wheel.name]);run(['docker','cp',str(evidence/'foreground-review/pre-fix-repro.py'),container+':/tmp/foreground-os-repro.py'])
 python='/workspace/works/.venv/bin/python'
 run(['docker','exec',container,'env','-i','HOME=/tmp/os-repro','PATH=/usr/local/bin:/usr/bin:/bin','uv','--no-config','pip','install','--offline','--no-deps','--python',python,'/tmp/'+wheel.name])
 out=run(['docker','exec',container,'env','-i','HOME=/tmp/os-repro','PATH=/usr/local/bin:/usr/bin:/bin',python,'-I','-B','/tmp/foreground-os-repro.py'])
 (dest/'result.json').write_text(out)
 value=json.loads(out);assert value['actual_common_foreground'] is True and value['observer_tcgetpgrp_error']['errno']==25
 report['result']='literal_OS_candidate_passed'
finally:
 if container:run(['docker','rm','--force',container]);report['container_removed']=True
 (dest/'driver.json').write_text(json.dumps(report,indent=2)+'\n');(dest/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps(report,indent=2))
