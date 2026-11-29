"""Exact wait transitions after real temporary descriptor publication; native facts fake."""
import json
import os
import subprocess
import tempfile
import types
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from git_harness.session import Target, atomic_json
root=Path(__file__).resolve().parents[3]
frozen=subprocess.check_output(['git','show','27fa263:probes/TASK-012/owned-native-controller.py'],cwd=root).decode()
module=types.ModuleType('review_ready');exec(compile(frozen,'<frozen publication controller>','exec'),module.__dict__)
with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'CLAUDE_CONFIG_DIR':tmp}):
 clock=[0.0];events=[];ready=object();directory=Path(tmp)
 with patch.object(module.time,'monotonic',lambda:clock[0]):
  scene=module.Scenario();scene.target=Target(directory/'agent.json',directory);scene.output=directory
  scene.screen=lambda:{'fields':['500','0','']}
  scene.pending_launch=lambda:events.append('verified-pending-proof-substitute') or True
  def sleep(seconds):
   clock[0]+=seconds
   atomic_json(scene.target.path,{'agent_id':'ready','harness':'claude','claude':{'session_id':'10000000-0000-4000-8000-000000000000'}})
  def view():
   assert scene.target.path.is_file();events.append('post-publication-view-substitute')
   return ready,NS(available=True,safe_terminal=True)
  scene.view=view
  with patch.object(module.time,'sleep',sleep),patch.object(module,'registered_owner',lambda *args:(NS(agent_id='ready'),True)):
   assert scene.wait_empty(startup=True) is ready
 assert events==['verified-pending-proof-substitute','post-publication-view-substitute'] and clock[0]==.15
 print(json.dumps({'freeze':'27fa263','result':'passed','real_temporary_publication':True,'elapsed_fake_seconds':clock[0],'events':events,'native_facts':'synthetic unit values only','native_invocations':0,'Git_read_subprocesses':1},indent=2))
