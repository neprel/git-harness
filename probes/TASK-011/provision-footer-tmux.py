"""Connected disposable system-package provisioning only; no native clients."""
import hashlib,json,subprocess,sys
from pathlib import Path

root=Path.cwd().parent;p=root/'probes/TASK-011';out=p/(sys.argv[1] if len(sys.argv)>1 else 'footer-tmux-provision-first');out.mkdir()
base='sha256:51c96ebcd6ce9c4896da5e4f512bd94011758ab45a01e67f4f5610b93c2949ad'
report={'base_image':base,'native_invocations':0,'model_requests':0,'commands':[]};container=None

def run(argv,timeout=60,check=True):
 result=subprocess.run(argv,capture_output=True,text=True,timeout=timeout)
 report['commands'].append({'argv':argv,'exit':result.returncode})
 if check and result.returncode:raise RuntimeError(result.stdout+result.stderr)
 return result

try:
 image=json.loads(run(['docker','image','inspect',base]).stdout)[0]
 assert image['Architecture']=='arm64' and image['Os']=='linux';report['base_architecture']=image['Architecture']
 script=p/'provision-footer-tmux-inner.py';report['inner_sha256']=hashlib.sha256(script.read_bytes()).hexdigest()
 container=run(['docker','create','--platform','linux/arm64','--network','bridge','--init','--cpus','2','--memory','2g','--pids-limit','256','--security-opt','no-new-privileges','--workdir','/workspace/works','--entrypoint','/usr/local/bin/python',base,'-c','import time;time.sleep(600)']).stdout.strip()
 run(['docker','start',container]);run(['docker','cp',str(script),container+':/tmp/provision-footer-tmux-inner.py'])
 inspect=json.loads(run(['docker','inspect',container]).stdout)[0];assert inspect['Mounts']==[]
 report['mounts']=[];report['provision_network']='bridge'
 result=run(['docker','exec',container,'env','-i','HOME=/tmp','PATH=/usr/local/bin:/usr/bin:/bin','/usr/local/bin/python','/tmp/provision-footer-tmux-inner.py'],timeout=300,check=False)
 (out/'provision.stdout').write_text(result.stdout);(out/'provision.stderr').write_text(result.stderr)
 run(['docker','cp',container+':/evidence/.',str(out)],check=False)
 assert result.returncode==0
 inner=json.loads((out/'provision.json').read_text());assert inner['result']=='provisioned_without_native_or_tmux_execution'
 run(['docker','network','disconnect','bridge',container]);inspect=json.loads(run(['docker','inspect',container]).stdout)[0]
 assert not inspect['Mounts'] and not inspect['NetworkSettings']['Networks']
 report['networks_before_commit']=inspect['NetworkSettings']['Networks']
 report['result_image']=run(['docker','commit',container],timeout=90).stdout.strip()
 result_image=json.loads(run(['docker','image','inspect',report['result_image']]).stdout)[0]
 assert result_image['Architecture']=='arm64';report['result_architecture']=result_image['Architecture']
 report['result']='provisioned_without_native_or_tmux_execution'
except Exception as error:report.update(result='failed',error=repr(error))
finally:
 if container:run(['docker','rm','--force',container]);report['container_removed']=True
 (out/'driver.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='commands'},indent=2))
raise SystemExit(0 if report['result'].startswith('provisioned') else 1)
