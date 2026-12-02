"""Ordinary uv-launched timer: distinguish launcher from actual worker."""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import psutil
from git_harness.processes import ProcessIdentity, read_workers
from git_harness.session import NativeSession,RuntimeOwner,Target,register
from tests.support.fake_harness import FakeHarness

with tempfile.TemporaryDirectory(prefix="review-gc-uv-") as directory:
    root=Path(directory).resolve();target=Target(root/"agent.json",root)
    owner=RuntimeOwner("",ProcessIdentity(os.getpid(),psutil.Process().create_time()),"real-test-owner")
    register(target,NativeSession("fake","A",root,owner=owner),FakeHarness(),1)
    helper=root/"git-harness"
    helper.write_text("#!"+sys.executable+"\n"+
        "import time,sys\nfrom pathlib import Path\n"+
        "from git_harness.session import Target,read_registration,registered_owner\n"+
        "from git_harness.processes import WorkerSpec,worker,public_invocation\n"+
        "t=Target(Path(sys.argv[3]),Path(sys.argv[3]).parent)\n"+
        "data=read_registration(t);owner,_=registered_owner(t,data)\n"+
        "spec=WorkerSpec(t,'timers',owner,{'every':3600},public_invocation(tuple(sys.orig_argv)))\n"+
        "with worker(spec,lambda:None): time.sleep(60)\n")
    helper.chmod(0o700)
    command=[shutil.which("uv"),"run",str(helper),"timer","--target",str(target.path)]
    launcher=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    worker_pid=None
    try:
        deadline=time.monotonic()+5
        while time.monotonic()<deadline:
            rows=read_workers(target,"timers")
            if rows and rows[0]["status"]=="running":break
            if launcher.poll() is not None:raise AssertionError(launcher.communicate())
            time.sleep(.02)
        else:raise AssertionError("worker did not initialize")
        worker_pid=rows[0]["pid"]
        target.path.unlink()
        result=subprocess.run([sys.executable,"-m","git_harness","stop","--gc","--target",str(target.path)],capture_output=True,text=True,timeout=8)
        print(json.dumps({"uv_launcher_pid":launcher.pid,"actual_worker_pid":worker_pid,"distinct_launcher":launcher.pid!=worker_pid,"gc_exit":result.returncode,"stdout":result.stdout,"stderr":result.stderr,"remaining_records":read_workers(target,"timers")},indent=2))
        launcher.communicate(timeout=5)
    finally:
        # Only this probe's known launcher and actual worker, never discovered peers.
        for pid in [worker_pid,launcher.pid]:
            if pid is not None:
                try:psutil.Process(pid).terminate()
                except psutil.NoSuchProcess:pass
        try:launcher.communicate(timeout=5)
        except subprocess.TimeoutExpired:launcher.kill();launcher.communicate()
