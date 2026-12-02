"""Offline fixture policy reproductions, no tmux/Docker/native invocation."""
import subprocess
import types
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import psutil
folder=Path(__file__).resolve().parents[1]
frozen=subprocess.check_output(['git','show','e492a23:probes/TASK-012/owned-native-controller.py'],cwd=folder.parents[1]).decode()
module=types.ModuleType('review_owned_controller');exec(compile(frozen,'<frozen e492 controller>','exec'),module.__dict__)
with tempfile.TemporaryDirectory() as temporary:
 out=Path(temporary);calls=[]
 with patch.dict(module.os.environ,{'CLAUDE_CONFIG_DIR':str(out/'home')}):scenario=module.Scenario()
 def refuses_start(argv,**kwargs):
  calls.append(argv)
  assert argv[:2]==['tmux','-N'] and 'new-session' in argv
  return NS(returncode=1,stdout='',stderr='no server running (documented -N no-start behavior)')
 with patch.object(module.subprocess,'run',refuses_start):
  try:scenario.launch('fresh')
  except RuntimeError:pass
  else:raise AssertionError('expected documented no-server refusal')
 assert len(calls)==1
 clock=[90.0];gone=set();scenario.output=out;scenario.socket=None;scenario.deadline=90.0;scenario.known={pid:1.0 for pid in [1,2,3]}
 class Process:
  def __init__(self,pid):self.pid=pid
  def terminate(self):pass
  def kill(self):pass
  def wait(self,timeout):
   clock[0]+=timeout
   if timeout==.5:raise psutil.TimeoutExpired(timeout,pid=self.pid)
   gone.add(self.pid)
 with patch.object(module,'same_process',lambda pid,birth:pid not in gone),patch.object(module.psutil,'Process',Process),patch.object(module.time,'sleep',lambda seconds:clock.__setitem__(0,clock[0]+seconds)),patch.object(module.time,'monotonic',lambda:clock[0]):
  scenario.cleanup()
 assert clock[0]>scenario.deadline
 print(json.dumps({'native_Docker_tmux_invocations':0,'fresh_command_uses_forbidden_N_start':calls[0],'advertised_controller_deadline':90,'cleanup_started_at':90,'cleanup_ended_at':clock[0],'cleanup_consults_no_remaining_budget':True,'normal_audit_outer_caps_still_separate':True},indent=2))
