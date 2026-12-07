import json
import signal
import socket
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psutil

sys.path.insert(0, '/workspace/works')
from tests.support.native_isolation import _run_traced
from tests.support.workspace import Processes, Workspace

with tempfile.TemporaryDirectory(prefix='task032-tracer-exit-') as directory:
    base=Path(directory)
    (base/'workspace').mkdir()
    workspace=Workspace(base/'workspace')
    preflight=subprocess.run(['/usr/bin/strace','-f','-qq','-e','trace=connect','-s','0','-o',str(base/'preflight.trace'),sys.executable,'-I','-c','pass'],capture_output=True)
    assert preflight.returncode==0, preflight.stderr
    child="""import json,os,socket,sys
from pathlib import Path
import psutil
base=Path(sys.argv[1]); listener=socket.socket(socket.AF_UNIX)
listener.bind(str(base/'release.sock')); listener.listen(1)
print('tracee-out',flush=True); print('tracee-err',file=sys.stderr,flush=True)
(base/'held.json').write_text(json.dumps({'pid':os.getpid(),'birth':psutil.Process().create_time()}))
connection,_=listener.accept(); assert connection.recv(1)==b'x'; connection.close(); listener.close()
"""
    spawned=[]
    spawn=Processes.spawn
    def observed_spawn(self,argv,**kwargs):
        p=spawn(self,argv,**kwargs);spawned.append(p);return p
    Processes.spawn=observed_spawn
    def ended(identity):
        try:
            p=psutil.Process(identity['pid'])
            return p.create_time()!=identity['birth'] or p.status()==psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            return True
    with ThreadPoolExecutor(max_workers=1) as pool:
        result=pool.submit(_run_traced,[sys.executable,'-I','-c',child,str(base)],environment=workspace.environment,cwd=workspace.work,trace=base/'client.trace',strace='/usr/bin/strace')
        try:
            while not (base/'held.json').exists():
                if result.done(): result.result(); raise AssertionError('tracee readiness missing')
                time.sleep(.01)
            held=json.loads((base/'held.json').read_text())
            tracer=spawned[0]
            tracer.kill()
            assert tracer.wait()==-signal.SIGKILL
            facts={'actual_tracer_exited':True,'actual_tracer_status':tracer.returncode,'tracee_alive_after_tracer_exit':not ended(held),'helper_pending':not result.done(),'native_client_invocations':0}
            assert facts['tracee_alive_after_tracer_exit'] and facts['helper_pending']
            print(json.dumps(facts,sort_keys=True),flush=True)
        finally:
            if (base/'release.sock').exists() and not ended(json.loads((base/'held.json').read_text())):
                with socket.socket(socket.AF_UNIX) as release:
                    release.connect(str(base/'release.sock'));release.sendall(b'x')
        actual=result.result()
        assert actual.returncode==-signal.SIGKILL
        assert actual.stdout==b'tracee-out\n' and actual.stderr==b'tracee-err\n'
        facts.update(returned_status=actual.returncode,tracee_ended=ended(held),captured_stdout=True,captured_stderr=True,audit_file_present=(base/'client.trace').is_file(),historical_ci_cause='unknown; not inferred')
        assert facts['tracee_ended']
        print(json.dumps(facts,sort_keys=True),flush=True)
