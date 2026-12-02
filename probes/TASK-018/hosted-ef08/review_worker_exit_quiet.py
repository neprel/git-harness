"""Python-only audit-format control; no coding client or model."""
import json,subprocess
from pathlib import Path
image='sha256:ddb40b77d46e11b4bdfd255b71c33dfd57f43797c444108ddf9ac812fcd15fe0'
program='''import json,subprocess,sys
from pathlib import Path
result={}
for quiet in ('-qq','-q'):
 p=Path('/tmp/trace'+quiet)
 r=subprocess.run(['/usr/bin/strace','-ttt','-yy','-f',quiet,'-v','-e','trace=connect,sendto,sendmsg,sendmmsg,read,close,process','-e','raw=read','-s','0','-o',str(p),'--',sys.executable,'-I','-S','-c','import os;os._exit(0)'],capture_output=True,timeout=5)
 assert r.returncode==0
 raw=p.read_text()
 result[quiet]={'complete_zero_argument':sum('exit_group(0)' in s for s in raw.splitlines()),'terminal_zero_status':sum('+++ exited with 0 +++' in s for s in raw.splitlines())}
print(json.dumps({'native_invocations':0,'exact_audit_option_control':result,'raw_trace_exported':False}))
'''
container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--cap-add','SYS_PTRACE','--entrypoint','/workspace/works/.venv/bin/python',image,'-I','-B','-c',program],text=True).strip()
try:
 r=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=15)
 assert r.returncode==0,r.stderr
 value=json.loads(r.stdout)
finally:
 subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
 absent=subprocess.run(['docker','inspect',container],capture_output=True,text=True)
 assert absent.returncode==1 and 'no such object' in absent.stderr.lower()
value.update(container_absence_verified=True,image=image)
Path('/tmp/review-worker-exit-quiet.json').write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value))
