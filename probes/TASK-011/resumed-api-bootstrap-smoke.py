"""Offline package setup only. Native commands and sockets are forbidden on import."""
import hashlib,json,os,subprocess,sys
from pathlib import Path

out=Path('/evidence');out.mkdir()
report={'scope':'offline bootstrap/import only','native_client_invocations':0}
try:
    wheel=Path('/tmp/git_harness-0.1.0-py3-none-any.whl')
    report['wheel_sha256']=hashlib.sha256(wheel.read_bytes()).hexdigest()
    installed=Path('/tmp/task011-installed')
    for command in [
        ['uv','venv','--offline','--python','/workspace/works/.venv/bin/python',str(installed)],
        ['uv','pip','install','--offline','--no-deps','--python',str(installed/'bin/python'),str(wheel)],
    ]:
        result=subprocess.run(command,capture_output=True,text=True,timeout=30)
        report.setdefault('setup',[]).append({'argv':command,'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
        assert result.returncode==0
    sites=next((installed/'lib').glob('python*/site-packages'))
    cached=next(Path('/workspace/works/.venv/lib').glob('python*/site-packages'))
    (sites/'fixture-cached-dependencies.pth').write_text(str(cached)+'\n')
    code=r'''
import hashlib,importlib.metadata,json,os,socket,subprocess,sys
from pathlib import Path

def forbidden(*args,**kwargs):raise AssertionError('bootstrap import attempted native execution or socket creation')
metadata_processes=[]
class ForbiddenProcess(subprocess.Popen):
 def __init__(self,args,*positional,**kwargs):
  if not (isinstance(args,list) and len(args)==3 and args[:2]==['file','-b'] and Path(args[2]).resolve()==Path(sys.executable).resolve() and not kwargs.get('shell')):forbidden()
  metadata_processes.append(args)
  super().__init__(args,*positional,**kwargs)
class ForbiddenSocket(socket.socket):
 def __init__(self,*args,**kwargs):forbidden()
subprocess.Popen=ForbiddenProcess
socket.socket=ForbiddenSocket
os.execve=forbidden
from git_harness.harnesses.codex import api
import git_harness
root=Path(git_harness.__file__).parent
assert root.is_relative_to('/tmp/task011-installed')
files={str(p.relative_to(root.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and p.suffix in {'.py','.ts'}}
print(json.dumps({'module':str(api.__file__),'runtime_files':files,'packages':{n:importlib.metadata.version(n) for n in ['psutil','watchdog','unique-namer','croniter']},'native_client_invocations':0,'socket_creations':0,'allowed_readonly_python_metadata_processes':metadata_processes}))
'''
    result=subprocess.run([str(installed/'bin/python'),'-I','-c',code],capture_output=True,text=True,timeout=15)
    report['import_exit']=result.returncode;report['import_stderr']=result.stderr
    assert result.returncode==0
    report['import']=json.loads(result.stdout)
    report['manifest']=json.loads(Path('/opt/native/manifest.json').read_text())
    report['ps_sha256']=hashlib.sha256(Path('/usr/bin/ps').read_bytes()).hexdigest()
    report['result']='passed'
except Exception as error:
    import traceback
    report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:(out/'bootstrap.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
raise SystemExit(0 if report['result']=='passed' else 1)
