"""Offline focused review of TASK-014 Pi component; no native execution."""
import hashlib,json,subprocess,tempfile
from pathlib import Path
root=Path.cwd().parent;dest=root/'probes/TASK-014/missing-review/linux-r1';dest.mkdir()
import sys
revision=sys.argv[1];image='sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb'
commands=[];container=None;report={'revision':revision,'image':image,'native_client_invocations':0}
def run(args,log=None,timeout=180):
 r=subprocess.run(args,capture_output=True,text=True,timeout=timeout);commands.append({'argv':args,'exit':r.returncode,'stderr':r.stderr})
 if log:(dest/log).write_text(r.stdout+r.stderr)
 if r.returncode:raise RuntimeError(f'{args[:3]} exit{r.returncode}; log {log}')
 return r.stdout.strip()
try:
 report['revision']=run(['git','-C',str(root),'rev-parse',revision])
 with tempfile.TemporaryDirectory(prefix='task012-tmux-') as temp:
  archive=Path(temp)/'source.tar';run(['git','-C',str(root),'archive','-o',str(archive),report['revision'],'works','.github/workflows'])
  report['source_archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  container=run(['docker','create','--network','none','--init','--cpus','2','--memory','2g','--pids-limit','256','--cap-drop','ALL','--security-opt','no-new-privileges','--workdir','/workspace/works','--entrypoint','/bin/sh',image,'-c','exec sleep infinity'])
  run(['docker','start',container]);run(['docker','cp',str(archive),container+':/tmp/source.tar'])
  run(['docker','exec',container,'tar','-xf','/tmp/source.tar','-C','/workspace'])
  inspection=json.loads(run(['docker','inspect',container]))[0]
  report['mounts']=inspection['Mounts'];report['network']=inspection['HostConfig']['NetworkMode'];assert not report['mounts'] and report['network']=='none'
  command=['docker','exec',container,'env','-i','HOME=/tmp/task012-portable','PATH=/workspace/works/.venv/bin:/usr/local/bin:/usr/bin:/bin','UV_PYTHON_DOWNLOADS=never','uv','run','--no-sync','--offline','--locked','--python','/workspace/works/.venv/bin/python']
  report['runtime']=run(command+['python','-c','import sys,platform;print(sys.version);print(platform.machine())'])
  run(command+['pytest','-q','--tb=short','tests/unit/test_pi_native.py','tests/unit/test_pi_read_context.py','tests/unit/test_pi_registration.py','tests/unit/test_pi_managed.py','tests/integration/test_pi_cold_checkpoint.py','tests/integration/test_pi_import_selection.py','tests/integration/test_probe_selection.py','tests/unit/test_pi_storage.py','tests/integration/test_pi_public.py','--cov-fail-under=0','--junitxml=/tmp/junit.xml'],log='full.log')
  run(command+['coverage','json','--fail-under=0','-o','/tmp/coverage.json'])
  for name in ['junit.xml','coverage.json']:run(['docker','cp',container+':/tmp/'+name,str(dest/name)])
  coverage=json.loads((dest/'coverage.json').read_text())['totals'];report['actual_branch_coverage']=coverage['percent_branches_covered']
  run(command+['ruff','check','src','tests','scripts'],log='lint.log')
  report['result']='passed'
except Exception as error:report['error']=repr(error)
finally:
 if container:run(['docker','rm','--force',container]);report['container_removed']=True
 (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n');(dest/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report.get('result')=='passed' else 1)
