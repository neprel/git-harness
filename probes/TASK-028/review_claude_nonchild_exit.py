"""Ordinary Python grandchild status; no Native client or owner process."""
import json
import os
import select
import subprocess
import sys
import tempfile
from pathlib import Path

import psutil

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from tests.native.claude.channel_darwin import OriginalTimerExit

child = "import pathlib,sys,time; p=pathlib.Path(sys.argv[1]); print('ready',flush=True); " + "exec(\"while not p.exists(): time.sleep(.01)\"); raise SystemExit(int(sys.argv[2]))"
launcher = "import subprocess,sys,json; p=subprocess.Popen([sys.executable,'-I','-B','-c',sys.argv[1],*sys.argv[2:]],stdout=subprocess.PIPE); assert p.stdout.readline()==b'ready\\n'; print(json.dumps({'pid':p.pid}),flush=True); raise SystemExit(p.wait())"
results = []
for status in (0, 7):
    with tempfile.TemporaryDirectory(prefix="review-kqueue-", dir="/tmp") as temporary:
        release = Path(temporary) / "release"
        process = subprocess.Popen([sys.executable, "-I", "-B", "-c", launcher, child, str(release), str(status)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        observer = None
        try:
            assert select.select([process.stdout], [], [], 3)[0]
            record = json.loads(process.stdout.readline())
            record["created_at"] = psutil.Process(record["pid"]).create_time()
            assert psutil.Process(record["pid"]).ppid() == process.pid != os.getpid()
            observer = OriginalTimerExit(record)
            release.touch()
            process.communicate(timeout=3)
            assert process.returncode == status
            if status:
                try:
                    observer.observed()
                except AssertionError:
                    actual = "nonzero refused"
                else:
                    raise AssertionError("nonzero grandchild falsely accepted")
            else:
                assert observer.observed()["exit"] == 0
                actual = "zero positively observed"
            results.append({"ordinary_grandchild_exit":status,"observer_is_parent":False,"result":actual,"launcher_reaped":True})
        finally:
            release.touch()
            if observer is not None:
                observer.close()
            process.communicate(timeout=3)
print(json.dumps({"controls":results,"native_client_invocations":0},indent=2))
