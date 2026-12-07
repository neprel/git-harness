import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psutil

sys.path.insert(0, '/workspace/works')
from tests.support.native_isolation import _run_traced
from tests.support.workspace import Processes, Workspace

with tempfile.TemporaryDirectory(prefix='task032-root-control-') as directory:
    base=Path(directory)
    workspace=Workspace(base/'workspace') if (base/'workspace').mkdir() is None else None
    preflight=subprocess.run(['/usr/bin/strace','-f','-qq','-e','trace=connect','-s','0','-o',str(base/'preflight.trace'),sys.executable,'-I','-c','pass'],capture_output=True)
    assert preflight.returncode==0, preflight.stderr
    child="""import json,os,socket,sys
from pathlib import Path
import psutil
base=Path(sys.argv[1]); listener=socket.socket(socket.AF_UNIX)
listener.bind(str(base/'release.sock')); listener.listen(1)
(base/'held.json').write_text(json.dumps({'pid':os.getpid(),'birth':psutil.Process().create_time()}))
connection,_=listener.accept(); assert connection.recv(1)==b'x'; connection.close(); listener.close()
"""
    root="""import json,os,subprocess,sys,time
from pathlib import Path
import psutil
base=Path(sys.argv[1]); (base/'root.json').write_text(json.dumps({'pid':os.getpid(),'birth':psutil.Process().create_time()}))
subprocess.Popen([sys.executable,'-I','-c',sys.argv[2],str(base)])
while not (base/'held.json').exists(): time.sleep(.01)
raise SystemExit(7)
"""
    spawned=[]
    spawn=Processes.spawn
    def observed_spawn(self,argv,**kwargs):
        p=spawn(self,argv,**kwargs);spawned.append(p);return p
    Processes.spawn=observed_spawn
    def finished(identity):
        try:
            p=psutil.Process(identity['pid'])
            return p.create_time()!=identity['birth'] or p.status()==psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            return True
    with ThreadPoolExecutor(max_workers=1) as pool:
        result=pool.submit(_run_traced,[sys.executable,'-I','-c',root,str(base),child],environment=workspace.environment,cwd=workspace.work,trace=base/'client.trace',strace='/usr/bin/strace')
        try:
            while not (base/'held.json').exists():
                if result.done(): result.result(); raise AssertionError('no child readiness')
                time.sleep(.01)
            root_identity=json.loads((base/'root.json').read_text())
            held=json.loads((base/'held.json').read_text())
            while not finished(root_identity):
                if result.done(): result.result(); raise AssertionError('root result unexpectedly completed')
                time.sleep(.01)
            facts={'root_terminated_before_release':True,'remaining_child_alive':not finished(held),'tracer_still_alive':spawned[0].poll() is None,'helper_result_pending':not result.done(),'root_expected_exit':7,'native_client_invocations':0}
            assert all(facts[k] for k in ('remaining_child_alive','tracer_still_alive','helper_result_pending'))
        finally:
            if (base/'release.sock').exists():
                with socket.socket(socket.AF_UNIX) as release:
                    release.connect(str(base/'release.sock'));release.sendall(b'x')
        actual=result.result()
        assert actual.returncode==7
        facts.update(returned_root_exit=actual.returncode,tracer_exited=spawned[0].poll()==7,held_child_ended=finished(held),historical_ci_cause='unknown; not inferred')
        assert facts['tracer_exited'] and facts['held_child_ended']
        print(json.dumps(facts,sort_keys=True),flush=True)
