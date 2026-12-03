"""Ordinary private tmux under the existing sandbox; no Native harness or key input."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

assert Path.cwd().name == "works" and sys.platform == "darwin"
use_launch = sys.argv[1:] == ["--launch"]
assert not sys.argv[1:] or use_launch
sys.path.insert(0, str(Path.cwd()))
from tests.support.native_isolation import confinement_command  # noqa: E402
from tests.support.workspace import Workspace  # noqa: E402

tmux = shutil.which("tmux")
sandbox = shutil.which("sandbox-exec")
assert tmux and sandbox
script = r"""
import json,shlex,socket,sys,time
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,sys.argv[1])
from tests.native.claude.controller import Scenario
from tests.support.native_isolation import verify_isolation
from git_harness.session import Target
work=Path.cwd()
isolation=verify_isolation()
case=SimpleNamespace(socket=str(work/'short.sock'),remaining=lambda maximum:maximum)
call=lambda *args,**kw:Scenario.tmux(case,*args,**kw)
release=work/'release'
ready=work/'ready'
child=("from pathlib import Path;import sys,time;Path(sys.argv[1]).touch();"
       "end=time.monotonic()+10\n"
       "while not Path(sys.argv[2]).exists() and time.monotonic()<end:time.sleep(.01)\n"
       "assert Path(sys.argv[2]).exists()")
command=shlex.join([sys.executable,'-I','-B','-c',child,str(ready),str(release)])
started=False
try:
 if sys.argv[2]=='1':
  case.target=Target(work/'owned-recipient.json',work)
  case.output=work/('deep-evidence-'*12)
  case.output.mkdir()
  case.attach_client=lambda:None
  case.onboard=lambda:None
  def launch_call(*args,**kwargs):
   if 'new-session' in args:
    assert 'git_harness run' in args[-1] and '--timeout 15s' in args[-1]
    args=(*args[:-1],command) # Execute ONLY the ordinary Python control.
   assert not any('git_harness run' in str(value) for value in args)
   return Scenario.tmux(case,*args,**kwargs)
  case.tmux=launch_call
  Scenario.launch(case,'fresh')
  assert Path(case.socket)==work/'fresh.sock'
 else:call('new-session','-d','-s','control',command,create=True)
 started=True
 name='only' if sys.argv[2]=='1' else 'control'
 call('set-window-option','-t',name,'remain-on-exit','on')
 call('has-session','-t',name)
 until=time.monotonic()+3
 while not ready.exists() and time.monotonic()<until:time.sleep(.01)
 assert ready.exists()
 release.touch()
 until=time.monotonic()+3
 while time.monotonic()<until:
  dead=call('display-message','-p','-t',name,'#{pane_dead}:#{pane_dead_status}').strip()
  if dead=='1:0':break
  time.sleep(.01)
 assert dead=='1:0'
finally:
 release.touch()
 if started:call('kill-server')
try:call('has-session','-t',name)
except RuntimeError:stopped=True
else:raise AssertionError('private tmux server remained active')
long=[]
for length in (113,123):
 parent=work/('x'*(length-len(str(work).encode())-2-len('fresh.sock')))
 parent.mkdir()
 path=parent/'fresh.sock'
 assert len(str(path).encode())==length
 case.socket=str(path)
 with socket.socket(socket.AF_UNIX) as listener:
  try:listener.bind(str(path))
  except OSError as error:kernel_refused='too long' in str(error).lower()
  else:raise AssertionError('oversized Unix socket unexpectedly bound')
 try:call('new-session','-d','-s','control','/usr/bin/true',create=True)
 except RuntimeError as error:
  tmux_refused='too long' in str(error).lower()
 else:raise AssertionError('oversized tmux socket unexpectedly started')
 assert kernel_refused and tmux_refused
 long.append({'bytes':length,'Unix_socket_refused':kernel_refused,'actual_controller_tmux_refused_as_too_long':tmux_refused})
report={'basic_private_tmux':True,'ordinary_pane_exit':0,'private_server_stopped':stopped,
 'same_existing_confinement':isolation,'oversized_paths':long,'native_client_invocations':0,
 'tmux_key_input_operations':0,'host_or_owner_config_changes':0}
if sys.argv[2]=='1':
 report.update(actual_launch_with_deep_evidence_root=True,
               Core_command_intercepted_no_Native=True)
print(json.dumps(report,indent=2))
"""
with tempfile.TemporaryDirectory(prefix="gh-tp-", dir="/tmp") as temporary:
    workspace = Workspace(Path(temporary).resolve() / "case")
    workspace.environment.update(
        PATH=str(Path(tmux).parent) + ":" + str(Path(sys.executable).parent) + ":/usr/bin:/bin",
        TERM="xterm-256color",
        LANG="C.UTF-8",
        LC_ALL="C.UTF-8",
    )
    argv = [sys.executable, "-I", "-B", "-c", script, str(Path.cwd()), "1" if use_launch else "0"]
    result = subprocess.run(
        confinement_command("darwin", argv, {"sandbox-exec": sandbox}),
        env=workspace.environment,
        cwd=workspace.work,
        capture_output=True,
        text=True,
        timeout=25,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["ordinary_pane_exit"] == 0 and report["private_server_stopped"]
print(json.dumps(report, indent=2))
