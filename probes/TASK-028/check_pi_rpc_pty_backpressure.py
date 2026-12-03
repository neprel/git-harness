"""Actual extension callbacks/actual Core exchange with ordinary Node/Python PTY."""
import errno
import json
import os
import pty
import select
import subprocess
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

SCRIPT=Path(__file__).with_name('pi_rpc_pty_actor.mjs')
rows=[]
for name,flood,concurrent,wrong in [('normal',False,False,False),('blocked-output',True,False,False),('concurrent-output-drain',True,True,False),('wrong-owner',False,False,True)]:
    with tempfile.TemporaryDirectory(prefix='gh-pi-pty-',dir='/tmp') as temporary:
        root=Path(temporary).resolve();master,slave=pty.openpty();tty.setraw(slave)
        child=subprocess.Popen(['node',str(SCRIPT),str(root)],stdin=slave,stdout=slave,stderr=slave,
                               cwd=root,env={'PATH':os.environ['PATH'],'NODE_NO_WARNINGS':'1'},start_new_session=True)
        os.close(slave);stop=threading.Event();drained=[0];thread=None
        def send(operation,**fields):
            os.write(master,(json.dumps({'operation':operation,**fields})+'\n').encode())
        def drain_once(timeout=0.02):
            if select.select([master],[],[],timeout)[0]:
                try:
                    data=os.read(master,65536)
                except OSError as error:
                    if error.errno==errno.EIO:return
                    raise
                drained[0]+=len(data)
        def drainer():
            while not stop.is_set():drain_once()
        def wait_file(name,*,drain=False):
            until=time.monotonic()+5
            while not (root/name).exists():
                assert child.poll() is None,'ordinary actor exited'
                assert time.monotonic()<until,'controlled actor marker timeout'
                if drain:drain_once()
                else:time.sleep(0.005)
        try:
            owner=RuntimeOwner('synthetic-owner',ProcessIdentity(child.pid,psutil.Process(child.pid).create_time()),'pi:11111111-1111-4111-8111-111111111111')
            send('setup',owner=asdict(owner));wait_file('ready')
            ready=json.loads((root/'ready').read_text());assert ready['stdoutTTY'] is True
            session=NativeSession('pi','11111111-1111-4111-8111-111111111111',root,{'socket':str(root/'socket/native.sock')},owner=replace(owner,agent_id='wrong-owner') if wrong else owner)
            if flood:send('flood');wait_file('output-start');time.sleep(0.05)
            if concurrent:
                thread=threading.Thread(target=drainer);thread.start()
            result=None;error_type=None;site=None
            try:
                result=protocol.exchange(session,'probe',2)
            except TimeoutError as error:
                error_type=type(error).__name__
                frames=traceback.extract_tb(error.__traceback__)
                site=next(({'file':Path(f.filename).name,'line':f.lineno} for f in reversed(frames) if f.filename.endswith('/harnesses/pi/protocol.py')),None)
            if name=='blocked-output':
                assert error_type=='TimeoutError' and result is None
            else:
                assert error_type is None and result['status']==('unknown' if wrong else 'current')
            if flood:wait_file('output-done',drain=not concurrent)
            send('quit')
            until=time.monotonic()+5
            while child.poll() is None:
                assert time.monotonic()<until,'ordinary actor cleanup timeout'
                if not concurrent:drain_once()
                else:time.sleep(0.005)
            assert child.returncode==0 and not (root/'socket').exists()
            rows.append({'case':name,'node':ready['node'],'stdout_is_pty':ready['stdoutTTY'],'error_type':error_type,'error_source':site,
                         'reply_status':result['status'] if result else None,'drained_synthetic_bytes':drained[0],
                         'normal_exit_zero':True,'actual_close_removed_owned_socket_directory':True,
                         'one_probe_attempt':True})
        finally:
            if child.poll() is None:child.kill();child.wait(timeout=5)
            stop.set()
            if thread:thread.join(timeout=2)
            os.close(master)
print(json.dumps({'platform':os.uname().sysname,'architecture':os.uname().machine,'psutil':psutil.__version__,
                  'observations':rows,'native_client_invocations':0,'qualification':'ordinary local Node host with synthetic SDK, actual extension callbacks and Core protocol; not hosted Pi causal/compatibility proof'},indent=2))
