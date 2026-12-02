"""Reuse ordinary attachment/client detach/forced cleanup with actual Python only."""
import json
import subprocess
from pathlib import Path

probe = Path.cwd().parent / "probes/TASK-018/hosted-2e"
image = json.loads((probe / "clear-close-image.json").read_text())["image"]
program = '''import json,os,sys,tempfile,time
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.native.claude.controller import Scenario
from tests.support.workspace import Workspace
records=[]
with tempfile.TemporaryDirectory(prefix='task018-attach-control-') as directory:
 root=Path(directory)
 for normal in (True,False,'legacy'):
  output=root/str(normal);output.mkdir()
  workspace=Workspace(output/'workspace');os.environ.update(workspace.environment)
  os.environ['PATH']=str(workspace.bin)+':'+str(Path(sys.executable).parent)+':/usr/local/bin:/usr/bin:/bin'
  os.chdir(workspace.work)
  os.environ['CLAUDE_CONFIG_DIR']=str(output/'home')
  sys.argv=['python-only-control',str(output)]
  case=Scenario();case.phase='python-only';case.socket=str(output/'sock')
  case.launch_started=time.monotonic()
  code='import time;time.sleep(60)'
  import shlex
  case.tmux('-f','/dev/null','new-session','-d','-s','only','-x','120','-y','40','exec '+shlex.join([sys.executable,'-I','-S','-c',code]),create=True)
  case.tmux('set-option','-g','status','off')
  case.tmux('set-window-option','-t','only','remain-on-exit','on')
  try:
   case.attach_client();case.screen()
   assert case.state['attached_clients'][0]['attached_verified']
   master,writer=case.client.master,case.client.renderer.writer
   renderdir=Path(case.client.renderer.temporary.name)
   if normal is True:
    case.close_attached_client(min(case.deadline,time.monotonic()+10));case.close_attached_client(case.deadline);case.state['result']='passed'
   elif normal=='legacy':
    case.tmux('kill-server');case.socket=None;case.state['result']='passed'
   case.cleanup()
   assert case.state['known_remaining']==[]
   assert case.client is None and not renderdir.exists()
   assert case.state['cleanup_budget_exhausted'] is False
   if normal is True:
    assert case.state['result']=='passed' and not case.state['forced_cleanup']
   else:
    assert case.state['result']=='failed' and case.state['forced_cleanup']
   for fd in (master,writer):
    try:os.fstat(fd)
    except OSError:pass
    else:raise AssertionError('owned descriptor still open')
   records.append({'case':str(normal),'result':case.state['result'],'forced_cleanup':case.state['forced_cleanup'],'normal_client_close_idempotent':normal is True,'attached_verified':True,'known_remaining':[],'fds_closed':True,'renderdir_removed':True,'cleanup_budget_exhausted':False})
  finally:
   if case.client is not None:case.cleanup()
print(json.dumps({'native_invocations':0,'cases':records}))
'''
container = subprocess.check_output(["docker", "create", "--init", "--network", "none", "--cap-drop", "ALL", "--workdir", "/workspace/works", "--entrypoint", "/workspace/works/.venv/bin/python", image, "-I", "-B", "-c", program], text=True).strip()
try:
    result = subprocess.run(["docker", "start", "--attach", container], capture_output=True, text=True, timeout=30)
    Path("/tmp/review-clear-close-control.log").write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stderr
    record = json.loads(result.stdout)
finally:
    subprocess.run(["docker", "rm", "--force", container], capture_output=True, check=True)
    absent = subprocess.run(["docker", "inspect", container], capture_output=True, text=True)
    assert absent.returncode == 1 and "no such object" in absent.stderr.lower()
record["container_absence_verified"] = True
Path("/tmp/review-clear-close-control.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record))
