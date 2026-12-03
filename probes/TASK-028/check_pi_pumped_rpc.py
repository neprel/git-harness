"""Actual corrected controller pump + actual extension/Core, ordinary Node only."""
import ast
import contextlib
import errno
import importlib
import json
import os
import pty
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import tty
from dataclasses import asdict, replace
from pathlib import Path

import psutil
from git_harness.harnesses.pi import protocol
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

ACTOR=Path(__file__).with_name('pi_rpc_pty_actor.mjs')
CONTROLLER=Path(__file__).resolve().parents[2]/'works/tests/native/pi/controller.py'
parsed=ast.parse(CONTROLLER.read_text())
parts=[n for n in parsed.body if isinstance(n,ast.ClassDef) and n.name=='View' or isinstance(n,ast.FunctionDef) and n.name in {'phase_end','budget','_with_pty_pump','run_process'}]
child_probe="""import json,sys
from git_harness.harnesses.pi import protocol
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession,RuntimeOwner
x=json.loads(sys.argv[1]);o=x['owner'];p=o['process'];owner=RuntimeOwner(o['agent_id'],ProcessIdentity(p['pid'],p['created_at']),o['runtime_id'])
s=NativeSession('pi',x['sid'],__import__('pathlib').Path(x['root']),{'socket':x['socket']},owner=owner)
try:r=protocol.exchange(s,'probe',2);print(json.dumps({'status':r['status']}))
except TimeoutError:print(json.dumps({'error':'TimeoutError'}));raise SystemExit(5)
"""
rows=[]
for name,cli,pump,flood,wrong in [('RPC-no-pump',False,False,True,False),('RPC-with-actual-pump',False,True,True,False),('CLI-no-pump',True,False,True,False),('CLI-with-actual-pump',True,True,True,False),('wrong-owner-with-pump',False,True,False,True)]:
    with tempfile.TemporaryDirectory(prefix='gh-pi-pumped-',dir='/tmp') as temporary:
        root=Path(temporary).resolve();master,slave=pty.openpty();tty.setraw(slave)
        child=subprocess.Popen(['node',str(ACTOR),str(root)],stdin=slave,stdout=slave,stderr=slave,
                               cwd=root,env={'PATH':os.environ['PATH'],'NODE_NO_WARNINGS':'1'},start_new_session=True)
        os.close(slave);writes=[];calls=[];workers=[]
        class OwnedOS:
            def __getattr__(self,name):return getattr(os,name)
            def write(self,fd,data):writes.append(len(data));return os.write(fd,data)
        ns={'os':OwnedOS(),'sys':sys,'time':time,'threading':threading,'subprocess':subprocess,
            'Path':Path,'json':json,'suppress':contextlib.suppress,'OUT':root/'capture',
            'deadline':time.monotonic()+20,'cleanup_deadline':None,'views':[],
            'report':{'actions':[],'failure_observation':{},'forced_kill':False}}
        ns.update({name:importlib.import_module(name) for name in ('errno','fcntl','pty','re','select','signal','struct','termios')})
        ns['OUT'].mkdir(mode=0o700)
        exec(compile(ast.Module(body=parts,type_ignores=[]),str(CONTROLLER),'exec'),ns)
        view=ns['View'].__new__(ns['View']);view.name='ordinary';view.pid=child.pid;view.master=master
        view.output=bytearray();view.status=None;view.trust_at=None;view.trusted=True;view.record={}
        ns['views'].append(view)
        def send(operation,**fields):os.write(master,(json.dumps({'operation':operation,**fields})+'\n').encode())
        def wait_file(name,drain=False):
            until=time.monotonic()+5
            while not (root/name).exists():
                assert time.monotonic()<until,'controlled actor marker timeout'
                if drain:view.pump()
                else:time.sleep(0.005)
        try:
            owner=RuntimeOwner('synthetic-owner',ProcessIdentity(child.pid,psutil.Process(child.pid).create_time()),'pi:11111111-1111-4111-8111-111111111111')
            send('setup',owner=asdict(owner));wait_file('ready',True)
            ready=json.loads((root/'ready').read_text());assert ready['stdoutTTY']
            if wrong:owner=replace(owner,agent_id='wrong-owner')
            session=NativeSession('pi','11111111-1111-4111-8111-111111111111',root,{'socket':str(root/'socket/native.sock')},owner=owner)
            if flood:send('flood',chunks=16);wait_file('output-start');time.sleep(0.05)
            reply=None;error_type=None;error_site=None
            if cli:
                value={'owner':asdict(owner),'sid':session.session_id,'root':str(root),'socket':str(root/'socket/native.sock')}
                argv=[sys.executable,'-I','-c',child_probe,json.dumps(value)]
                def run(*arguments,**options):
                    calls.append('CLI');workers.append(threading.current_thread())
                    return subprocess.run(*arguments,**options)
                ns['subprocess']=type('ControlledSubprocess',(),{'run':staticmethod(run),'TimeoutExpired':subprocess.TimeoutExpired})
                completed=ns['run_process'](argv,timeout=3,capture_output=True,text=True) if pump else run(argv,timeout=3,capture_output=True,text=True)
                body=json.loads(completed.stdout)
                if pump:assert completed.returncode==0;reply=body['status']
                else:assert completed.returncode==5 and body['error']=='TimeoutError';error_type=body['error']
            else:
                def query():
                    calls.append('RPC');workers.append(threading.current_thread())
                    return protocol.exchange(session,'probe',2)
                try:
                    result=ns['_with_pty_pump'](query) if pump else query();reply=result['status']
                except TimeoutError as error:
                    error_type=type(error).__name__
                    error_site=next((f.lineno for f in reversed(traceback.extract_tb(error.__traceback__)) if f.filename.endswith('/harnesses/pi/protocol.py')),None)
                assert (reply==('unknown' if wrong else 'current')) if pump else (error_type=='TimeoutError' and error_site==137)
            assert len(calls)==1 and not writes
            assert not pump or all(not worker.is_alive() for worker in workers)
            if flood:wait_file('output-done',True)
            send('quit')
            until=time.monotonic()+5
            while view.status is None:
                assert time.monotonic()<until,'ordinary actor exit timeout'
                view.pump()
            child.returncode=os.waitstatus_to_exitcode(view.status)
            assert child.returncode==0 and not (root/'socket').exists()
            amount=len(view.output);view.close();assert view.master==-1
            assert (ns['OUT']/'ordinary-tui.bin').stat().st_size==amount and not writes
            rows.append({'case':name,'node':ready['node'],'reply_status':reply,'error_type':error_type,'error_source_line':error_site,
                         'one_exact_callback':True,'all_workers_joined':not pump or all(not worker.is_alive() for worker in workers),
                         'extra_pump_input_writes':len(writes),'synthetic_output_bytes':amount,'normal_exit_zero':True,
                         'actual_close_removed_owned_socket_directory':True,'actual_View_close_invalidated_descriptor':True})
        finally:
            if child.returncode is None:child.kill();child.wait(timeout=5)
            if view.master>=0:os.close(view.master)
print(json.dumps({'platform':os.uname().sysname,'architecture':os.uname().machine,'observations':rows,
                  'native_client_invocations':0,'qualification':'ordinary Node26 ARM synthetic SDK + actual extension/Core/controller; not actual Intel Pi causal/support proof'},indent=2))
