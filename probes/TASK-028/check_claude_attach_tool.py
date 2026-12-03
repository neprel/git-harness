"""Actual private ordinary attach: old unavailable absolute path versus PATH tool."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from tests.support.native_isolation import confinement_command  # noqa: E402
from tests.support.workspace import Workspace  # noqa: E402

assert not Path("/usr/bin/tmux").exists()
tool = shutil.which("tmux")
assert tool
baseline = subprocess.check_output(
    [
        "git",
        "show",
        "b4ca6aa01e87c448c9c7df4e55f79aa782fe1658:works/tests/native/claude/controller.py",
    ]
).decode()
script = r"""
import ast,errno,json,os,shlex,sys,time
from pathlib import Path
from types import MethodType,SimpleNamespace
import psutil
sys.path.insert(0,sys.argv[1])
from tests.native.claude import controller
from tests.support.native_isolation import verify_isolation
isolation=verify_isolation()
tree=ast.parse(Path(sys.argv[2]).read_text())
method=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='attach_client')
scope=dict(vars(controller))
exec(compile(ast.Module(body=[method],type_ignores=[]),'old-attach-method','exec'),scope)
old=scope['attach_client']
work=Path.cwd();results=[]
original_exec=os.execve
def exec_or_exit(path,args,environment):
 try:original_exec(path,args,environment)
 except OSError as error:
  # Keep an exec failure inside the ordinary child. Do not unwind copied
  # parent fixture cleanup/temporary-directory ownership in this counter.
  assert error.errno==errno.ENOENT and path=='/usr/bin/tmux'
  (work/'missing-exec').touch()
  os._exit(127)
os.execve=exec_or_exit
def alive(pid,birth):
 try:
  p=psutil.Process(pid)
  return p.create_time()==birth and p.status()!=psutil.STATUS_ZOMBIE
 except psutil.NoSuchProcess:return False
for label,attach in [('old_absolute',old),('resolved_PATH',controller.Scenario.attach_client)]:
 release=work/('release-'+label);ready=work/('ready-'+label)
 body=("import sys,time;from pathlib import Path;Path(sys.argv[1]).touch();"
       "end=time.monotonic()+10\n"
       "while not Path(sys.argv[2]).exists() and time.monotonic()<end:time.sleep(.01)\n"
       "assert Path(sys.argv[2]).exists()")
 command=shlex.join([sys.executable,'-I','-B','-c',body,str(ready),str(release)])
 output=work/('out-'+label);output.mkdir()
 case=SimpleNamespace(client=None,socket=str(work/(label+'.sock')),known={},state={},
                      output=output,deadline=time.monotonic()+10,
                      launch_started=time.monotonic()-controller.TIMING['startup']+3,
                      target=SimpleNamespace(launch_directory=work))
 case.remaining=MethodType(controller.Scenario.remaining,case)
 case.tmux=MethodType(controller.Scenario.tmux,case)
 case.track=MethodType(controller.Scenario.track,case)
 case.tmux('-f','/dev/null','new-session','-d','-s','only','-x','120','-y','40',
           '-c',str(work),'exec '+command,create=True)
 case.tmux('set-window-option','-t','only','remain-on-exit','on')
 for pid in case.tmux('display-message','-p','-t','only','#{pid} #{pane_pid}').split():
  case.track(int(pid))
 attached=False;failure=None;client_status=None
 try:
  try:attach(case);attached=True
  except RuntimeError as error:failure=type(error).__name__
  assert attached==(label=='resolved_PATH')
  if not attached:assert (work/'missing-exec').exists()
  release.touch()
  until=time.monotonic()+3
  while time.monotonic()<until:
   dead=case.tmux('display-message','-p','-t','only','#{pane_dead}:#{pane_dead_status}').strip()
   if dead=='1:0':break
   time.sleep(.01)
  assert dead=='1:0'
  if attached:
   client=case.client
   controller.Scenario.close_attached_client(case,time.monotonic()+3)
   client_status=client.status
   assert client_status==0
  else:
   if case.client is not None:
    case.client.close();case.client=None
   case.tmux('kill-server')
 finally:
  release.touch()
  if case.client is not None:
   case.client.close();case.client=None
  if case.socket is not None:
   try:case.tmux('kill-server')
   except RuntimeError:pass
 until=time.monotonic()+3
 while any(alive(pid,birth) for pid,birth in case.known.items()) and time.monotonic()<until:
  time.sleep(.01)
 assert not any(alive(pid,birth) for pid,birth in case.known.items())
 results.append({'mode':label,'attached_verified':attached,'caught_type':failure,
                 'ordinary_pane_exit':0,'attached_client_exit':client_status,
                 'all_known_ordinary_processes_inactive':True})
print(json.dumps({'same_existing_confinement':isolation,'controls':results,
 'native_client_invocations':0,'tmux_key_input_operations':0,'owner_config_changes':0,
 'old_exec_failure_normalized_to_child127_to_avoid_copied_parent_cleanup':True,
 'hosted_exact_Renderer_error_cause_established':False},indent=2))
"""
with tempfile.TemporaryDirectory(prefix="gh-at-", dir="/tmp") as temporary:
    root = Path(temporary).resolve()
    old_source = root / "old.data"
    old_source.write_text(baseline)
    old_source.chmod(0o600)
    workspace = Workspace(root / "case")
    workspace.environment.update(
        PATH=str(Path(tool).parent) + ":" + str(Path(sys.executable).parent) + ":/usr/bin:/bin",
        TERM="xterm-256color",
    )
    argv = [sys.executable, "-I", "-B", "-c", script, str(Path.cwd()), str(old_source)]
    result = subprocess.run(
        confinement_command("darwin", argv, {"sandbox-exec": shutil.which("sandbox-exec")}),
        env=workspace.environment,
        cwd=workspace.work,
        capture_output=True,
        text=True,
        timeout=25,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
print(json.dumps(report, indent=2))
