"""Exercise private Claude wiring from a clean wheel; no native client process."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path.cwd().parent
wheel, = Path('dist').resolve().glob('*.whl')
uv = shutil.which('uv')
assert uv
report = {'wheel_sha256': hashlib.sha256(wheel.read_bytes()).hexdigest(), 'native_client_invocations': 0}
payload = r'''
import json, platform, shlex, subprocess, sys
from pathlib import Path
from git_harness.harnesses.base import Capability, ConfigureRequest
from git_harness.harnesses.claude import configuration, launch
from git_harness.harnesses.claude.adapter import Adapter
from git_harness.invocation import installed_invocation
import git_harness
assert 'site-packages' in git_harness.__file__
verified=sys.platform=='linux' and platform.machine()=='aarch64'
expected=frozenset({Capability.DISCOVER,Capability.PROBE,Capability.LAUNCH,Capability.READ_HISTORY,Capability.WRITE_HISTORY,Capability.CONFIGURE})
assert Adapter.capabilities.supported==(expected if verified else frozenset())
assert Adapter.capabilities.tested_versions==(('2.1.295',) if verified else ())
assert Capability.SEND not in Adapter.capabilities.supported
cwd=Path.cwd().resolve()
path=cwd/'.claude/settings.json';path.parent.mkdir()
user={'type':'command','command':'user-owned-command'}
path.write_text(json.dumps({'model':'user-choice','hooks':{'SessionStart':[{'matcher':'startup','hooks':[user]}]}}))
env={'HOME':str(cwd/'private-home'),'PATH':'/usr/bin:/bin'}
req=ConfigureRequest(cwd,cwd,env,installed_invocation())
adapter=Adapter();adapter.configure(req)
data=json.loads(path.read_text())
assert data['model']=='user-choice' and data['hooks']['SessionStart'][0]['hooks']==[user]
before=path.read_bytes(),path.stat().st_mtime_ns
adapter.configure(req)
assert (path.read_bytes(),path.stat().st_mtime_ns)==before
sid='10000000-0000-4000-8000-000000000000'
target=cwd/'chosen-file.json';target.write_text('{"agent_id":"newer"}')
original=target.read_bytes()
for event in ('SessionStart','SessionEnd'):
 command=data['hooks'][event][-1]['hooks'][0]['command']
 result=subprocess.run(shlex.split(command)[1:],input=json.dumps({'hook_event_name':event,'session_id':sid,'cwd':str(cwd)}),env=env,capture_output=True,text=True,timeout=5)
 assert result.returncode==0 and result.stdout=='' and target.read_bytes()==original
# Invalid installed helper mode exits before any platform/native work.
argv=launch.helper_argv(target,cwd,Path('/unexecuted-client'),sid,'invalid-mode')
result=subprocess.run(argv,env=env,capture_output=True,text=True,timeout=5)
assert result.returncode==1 and result.stdout=='' and 'unverified' in result.stderr and 'Traceback' not in result.stderr
assert target.read_bytes()==original
print(json.dumps({'installed_origin':git_harness.__file__,'checks':8,'public_support_unchanged':True,'native_client_invocations':0}))
'''
with tempfile.TemporaryDirectory(prefix='task012-owned-installed-') as temporary:
    private = Path(temporary)
    env = {'HOME': str(private/'home'), 'PATH':'/usr/bin:/bin', 'UV_CACHE_DIR':os.environ.get('UV_CACHE_DIR',str(Path.home()/'.cache/uv')), 'UV_PYTHON_DOWNLOADS':'never'}
    Path(env['HOME']).mkdir()
    python = private/'venv/bin/python'
    for args in ([uv,'--no-config','venv','--python',sys.executable,str(private/'venv')], [uv,'--no-config','pip','install','--offline','--python',str(python),str(wheel)]):
        result=subprocess.run(args,env=env,capture_output=True,text=True,timeout=120)
        assert result.returncode==0,result.stderr
    result=subprocess.run([str(python),'-I','-B','-c',payload],cwd=private,env=env,capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stderr
    report.update(json.loads(result.stdout))
report['temporary_install_removed']=True
print(json.dumps(report,indent=2))
