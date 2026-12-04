"""Same Cycle current/receiving_idle, ordinary Node SDK host + real extension RPC."""
import ast
import contextlib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import psutil
from git_harness.harnesses.base import Activity,ProbeResult
from git_harness.harnesses.pi import protocol
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession,RuntimeOwner

sys.path.insert(0,str(Path.cwd()))
from tests.native import cycle_controller as cycle
BASE='c97eafea57e4e71efca99d17fbe1538362d1059e'
old=subprocess.check_output(['git','show',BASE+':works/tests/native/cycle_controller.py'])
old_class=next(n for n in ast.parse(old).body if isinstance(n,ast.ClassDef) and n.name=='Cycle')
pi_path=Path('tests/native/pi/controller.py')
accepted_helper=next(n for n in ast.parse(pi_path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='_with_pty_pump')
actor=Path(__file__).with_name('pi_rpc_pty_actor.mjs').resolve()
rows=[]
cases=[('original-cycle',False,True,False,False),('accepted-standalone-wrapper',True,True,False,False),('wrong-owner-with-wrapper',True,False,True,False),('corrected-cycle',False,True,False,True),('wrong-owner-corrected-cycle',False,False,True,True)]
for name,pumped,flood,wrong,actual in cases:
 with tempfile.TemporaryDirectory(prefix='gh-cycle-pi-probe-',dir='/tmp') as directory:
  root=Path(directory).resolve();node=shutil.which('node');assert node
  view=cycle.View([node,str(actor),str(root)],{'PATH':os.environ['PATH'],'TERM':'xterm-256color','NODE_NO_WARNINGS':'1'},root)
  calls=[];workers=[];writes=[];active=[False];real_write=os.write
  def send(operation,**values):real_write(view.master,(json.dumps({'operation':operation,**values})+'\n').encode())
  def wait_file(file,drain):
   until=time.monotonic()+5
   while not (root/file).exists():
    assert time.monotonic()<until,'ordinary actor marker timeout'
    if drain:view.pump()
    else:time.sleep(.005)
  def observed_write(fd,data):
   if active[0] and fd==view.master:writes.append(len(data))
   return real_write(fd,data)
  owner=RuntimeOwner('synthetic-owner',ProcessIdentity(view.pid,psutil.Process(view.pid).create_time()),'pi:11111111-1111-4111-8111-111111111111')
  try:
   send('setup',owner=asdict(owner));wait_file('ready',True)
   ready=json.loads((root/'ready').read_text());assert ready['stdoutTTY']
   selected=replace(owner,agent_id='wrong-owner') if wrong else owner
   session=NativeSession('pi','11111111-1111-4111-8111-111111111111',root,{'socket':str(root/'socket/native.sock')},owner=selected)
   case=cycle.Cycle.__new__(cycle.Cycle);case.view=view;case.target=SimpleNamespace(path=root/'controlled-descriptor.json')
   case.report={};case.timing={'default':15};case.deadline=time.monotonic()+30
   helper_ns={'threading':threading,'views':[view]}
   exec(compile(ast.Module(body=[accepted_helper],type_ignores=[]),'<accepted-Pi-pump>','exec'),helper_ns)
   def probe(request):
    calls.append(request);workers.append(threading.current_thread())
    assert request.session is session and request.registration_path==case.target.path and request.timeout==15
    try:reply=protocol.exchange(request.session,'probe',request.timeout)
    except TimeoutError:return ProbeResult(None,Activity.UNKNOWN,'ordinary RPC deadline')
    return ProbeResult(True,Activity.IDLE,'ordinary exact RPC') if reply['status']=='current' else ProbeResult(None,Activity.UNKNOWN,'ordinary wrong owner')
   def boundary(request):return helper_ns['_with_pty_pump'](probe,request) if pumped else probe(request)
   facts={'read_registration':lambda target:{'harness':'pi'},'registered_owner':lambda target,data:(selected,True),'native_session':lambda target,data,proof:session}
   with patch.multiple(cycle,**facts),patch.dict(cycle.HARNESSES,{'pi':SimpleNamespace(probe=boundary)}),patch.object(os,'write',observed_write):
    namespace=cycle.__dict__.copy();exec(compile(ast.Module(body=[old_class],type_ignores=[]),'<actual-cycle-baseline>','exec'),namespace)
    original=namespace['Cycle'].__new__(namespace['Cycle']);original.__dict__.update(case.__dict__)
    if flood:send('flood',chunks=16);wait_file('output-start',False);time.sleep(.05)
    active[0]=True
    try:
     invoked=case if actual else original
     result=invoked.current('pi')
    finally:active[0]=False
   assert len(calls)==1 and not writes
   assert (result is session) if (pumped or actual) and not wrong else result is None
   assert all(not worker.is_alive() for worker in workers if worker is not threading.current_thread())
   if flood:wait_file('output-done',True)
   send('quit');until=time.monotonic()+5
   while view.status is None:assert time.monotonic()<until;view.pump()
   assert view.status==0 and not (root/'socket').exists()
   amount=len(view.output);assert not view.close();view.master=-1
   rows.append({'case':name,'Node':ready['node'],'same_actual_Cycle_current_receiving_idle':True,'controlled_registration_and_adapter_boundary':True,'actual_Core_protocol_and_extension_snapshot_rpc':True,'returned_same_session':result is session,'last_probe':invoked.report.get('last_probe'),'callback_calls':len(calls),'callback_timeout_seconds':calls[0].timeout,'all_workers_joined':True,'pump_input_writes':len(writes),'synthetic_stdout_bytes':amount,'normal_actor_exit':0,'owned_socket_removed':True})
  finally:
   if view.master>=0:
    with contextlib.suppress(Exception):view.close()
print(json.dumps({'baseline':BASE,'baseline_controller_sha256':hashlib.sha256(old).hexdigest(),'actual_controller_sha256':hashlib.sha256(Path(cycle.__file__).read_bytes()).hexdigest(),'standalone_controller_sha256':hashlib.sha256(pi_path.read_bytes()).hexdigest(),'observations':rows,'Native_client_invocations':0,'qualification':'ordinary local Node26 ARM synthetic SDK, actual extension/Core RPC and actual Cycle/View methods; controlled descriptor/adapter facts, not Native Pi/hosted causal or platform acceptance proof'},indent=2))
