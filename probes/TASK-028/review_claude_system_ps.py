"""Ordinary same-child system ps counter under unchanged confinement; no Native."""
import json
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import psutil
assert Path.cwd().name=="works" and sys.platform=="darwin"
sys.path.insert(0,str(Path.cwd()))
from tests.support.native_isolation import confinement_command
from tests.support.workspace import Workspace

cases=[]
for fixture in ("ordinary","channels"):
    with tempfile.TemporaryDirectory(prefix="review-system-ps-",dir="/tmp") as d:
        workspace=Workspace(Path(d).resolve()/"case")
        env=workspace.environment
        env.update(PATH=str(Path(sys.executable).parent)+":/usr/local/bin:/usr/bin:/bin",LC_ALL="C",TZ="UTC")
        child_code="""import json,os,subprocess,sys
print('ready',flush=True)
sys.stdin.readline()
try:
 result=subprocess.run(['/bin/ps','-o','lstart=','-p',str(os.getpid())],capture_output=True,timeout=1)
 fact={'spawn_permission_error':False,'returncode':result.returncode,'stderr_operation_not_permitted':b'Operation not permitted' in result.stderr}
except PermissionError as error:
 fact={'spawn_permission_error':error.errno==1,'returncode':None}
print(json.dumps(fact),flush=True)
sys.stdin.readline()
"""
        command=confinement_command("darwin",[sys.executable,"-I","-c",child_code],{"sandbox-exec":"/usr/bin/sandbox-exec"})
        child=subprocess.Popen(command,env=env,cwd=workspace.work,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            assert child.stdout.readline()==b"ready\n"
            process=psutil.Process(child.pid)
            birth=process.create_time()
            assert process.uids().real==os.getuid()
            argv=["/bin/ps","-o","lstart=","-p",str(child.pid)]
            outside=subprocess.run(argv,env=env,cwd=workspace.work,capture_output=True,timeout=1)
            assert outside.returncode==0 and outside.stdout.strip() and not outside.stderr
            child.stdin.write(b"query\n");child.stdin.flush()
            inside=json.loads(child.stdout.readline())
            assert inside["spawn_permission_error"] is True
            assert psutil.Process(child.pid).create_time()==birth
            child.communicate(b"done\n",timeout=2)
            assert child.returncode==0
            cases.append({"fixture":fixture,"ordinary_child_confined":True,"outside_system_ps_success":True,"inside_system_ps_spawn_EPERM":True,"known_sameUID_birth_unchanged":True,"child_exit_zero":True})
        finally:
            if child.poll() is None:
                child.kill();child.wait(timeout=2)
print(json.dumps({"cases":cases,"system_ps_root_setuid":Path('/bin/ps').stat().st_uid==0 and bool(Path('/bin/ps').stat().st_mode & stat.S_ISUID),"Native_invocations":0},indent=2))
