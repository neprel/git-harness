"""Freeze source/audit foundation and fake-only tmux smoke."""
import base64,gzip,hashlib,json,subprocess
from pathlib import Path
p=Path.cwd().parent/'probes/TASK-011';revision='34169514dd058f0918b389245ca83a86cc8a60e0'
archive=subprocess.check_output(['git','-C',str(Path.cwd().parent),'archive',revision,'works','.github/workflows'])
client=(p/'footer-tmux-smoke-client.py').read_text();controller=(p/'footer-tmux-smoke-controller.py').read_text()
for name,source in [('client',client),('controller',controller)]:compile(source,name,'exec')
s='import base64,gzip,hashlib,io,json,sys,tarfile\nfrom pathlib import Path\n'
s+='archive=gzip.decompress(base64.b64decode('+repr(base64.b64encode(gzip.compress(archive,mtime=0)).decode())+'))\n'
s+='assert hashlib.sha256(archive).hexdigest()=='+repr(hashlib.sha256(archive).hexdigest())+'\n'
s+="with tarfile.open(fileobj=io.BytesIO(archive)) as source:source.extractall('/workspace',filter='data')\n"
s+="Path('/tmp/footer-tmux-smoke-client.py').write_text("+repr(client)+')\n'
s+="Path('/tmp/footer-tmux-smoke-controller.py').write_text("+repr(controller)+')\n'
s+=r'''
import os,subprocess
sys.path[:0]=['/workspace/works']
from tests.support.native_isolation import enable_loopback,verify_isolation,verify_audit,run_audited_client
from tests.support.workspace import Workspace
out=Path('/evidence');out.mkdir()
report={'native_invocations':0}
try:
 enable_loopback();report['isolation']=verify_isolation()
 foundation=Path('/workspace/works/tests/support/native_isolation.py')
 report['foundation_sha256']=hashlib.sha256(foundation.read_bytes()).hexdigest()
 assert report['foundation_sha256']=='60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950'
 provision=json.loads(Path('/opt/task011-tmux/provision.json').read_text())
 report['tmux_sha256']=hashlib.sha256(Path('/usr/bin/tmux').read_bytes()).hexdigest()
 assert report['tmux_sha256']==provision['tmux_executable_sha256']=='39d32aa901e277eea6eb447eeab472c0cc850ef783711ed26ce3ffee4e3f9011'
 root=Path('/tmp/task011-tmux-workspace');root.mkdir();workspace=Workspace(root)
 env=workspace.environment;env.update(PATH='/usr/local/bin:/usr/bin:/bin',TERM='xterm-256color',LANG='C.UTF-8',LC_ALL='C.UTF-8')
 report['audit_control']=verify_audit(environment=env,cwd=workspace.work,strace='/usr/bin/strace')
 result=run_audited_client(['/usr/local/bin/python','-I','/tmp/footer-tmux-smoke-controller.py'],environment=env,cwd=workspace.work,trace=out/'tmux-smoke.trace',strace='/usr/bin/strace',timeout=15)
 (out/'tmux-smoke.stdout').write_bytes(result.stdout);(out/'tmux-smoke.stderr').write_bytes(result.stderr)
 report['controller']=json.loads((out/'tmux-smoke.json').read_text());assert result.returncode==0 and report['controller']['result']=='passed'
 report['result']='passed'
except Exception as error:
 import traceback
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
'''
compile(s,'footer-tmux-bootstrap.py','exec');(p/'footer-tmux-bootstrap.py').write_text(s)
print(json.dumps({'source_revision':revision,'archive_sha256':hashlib.sha256(archive).hexdigest(),'script_sha256':hashlib.sha256(s.encode()).hexdigest(),'controller_sha256':hashlib.sha256(controller.encode()).hexdigest(),'fake_client_sha256':hashlib.sha256(client.encode()).hexdigest()}))
