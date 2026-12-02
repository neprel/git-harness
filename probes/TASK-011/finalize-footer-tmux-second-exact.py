"""Remove provisioning scratch evidence before committing a fresh test image."""
import hashlib,json,subprocess,sys
from pathlib import Path

p=Path.cwd().parent/'probes/TASK-011';out=p/(sys.argv[1] if len(sys.argv)>1 else 'footer-tmux-finalize');out.mkdir()
previous=json.loads((p/'footer-tmux-provision-second/driver.json').read_text());base=previous['result_image']
report={'base_image':base,'original_base_image':previous['base_image'],'native_invocations':0,'tmux_invocations':0,'commands':[]};container=None

def run(argv,timeout=60):
 result=subprocess.run(argv,capture_output=True,text=True,timeout=timeout)
 report['commands'].append({'argv':argv,'exit':result.returncode})
 assert result.returncode==0,result.stderr
 return result.stdout

try:
 container=run(['docker','create','--platform','linux/arm64','--network','none','--init','--cpus','2','--memory','2g','--pids-limit','256','--cap-drop','ALL','--cap-add','SYS_PTRACE','--security-opt','no-new-privileges','--entrypoint','/usr/local/bin/python',base,'-c','import time;time.sleep(300)']).strip()
 run(['docker','start',container])
 code="""import hashlib,json,shutil
from pathlib import Path
report=json.loads(Path('/evidence/provision.json').read_text())
assert report['native_before']==report['native_after']
assert hashlib.sha256(Path('/usr/bin/tmux').read_bytes()).hexdigest()==report['tmux_executable_sha256']
Path('/opt/task011-tmux/provision.json').write_bytes(Path('/evidence/provision.json').read_bytes())
shutil.rmtree('/evidence')
shutil.rmtree('/tmp/task011-tmux-debs')
Path('/tmp/provision-footer-tmux-inner.py').unlink()
assert not Path('/evidence').exists()
print(json.dumps({'scratch_removed':True,'tmux_sha256':report['tmux_executable_sha256'],'native_invocations':0,'tmux_invocations':0}))
"""
 compile(code,'image-scratch-cleanup','exec')
 report['cleanup']=json.loads(run(['docker','exec',container,'/usr/local/bin/python','-c',code]))
 inspect=json.loads(run(['docker','inspect',container]))[0]
 assert inspect['Mounts']==[] and inspect['HostConfig']['NetworkMode']=='none'
 report.update(network='none',mounts=[])
 report['result_image']=run(['docker','commit',container],timeout=90).strip()
 image=json.loads(run(['docker','image','inspect',report['result_image']]))[0]
 assert image['Architecture']=='arm64' and image['Os']=='linux';report['architecture']='arm64'
 report['result']='fresh_test_image_without_native_or_tmux_execution'
except Exception as error:report.update(result='failed',error=repr(error))
finally:
 if container:run(['docker','rm','--force',container]);report['container_removed']=True
 (out/'driver.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='commands'},indent=2))
raise SystemExit(0 if report['result'].startswith('fresh') else 1)
