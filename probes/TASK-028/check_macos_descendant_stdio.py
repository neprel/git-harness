"""Ordinary detached stdio-holder control, not historical native-run diagnosis."""

import json
import os
import select
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import psutil

assert Path.cwd().name == "works"
assert sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from tests.support.native_isolation import run_audited_client  # noqa: E402
from tests.support.workspace import Processes, Workspace  # noqa: E402

with tempfile.TemporaryDirectory(prefix="task028-stdio-", dir="/tmp") as temporary:
    workspace = Workspace(Path(temporary))
    identity_file = workspace.work / "holder.json"
    release = workspace.work / "release"
    holder = """import json,os,psutil,sys,time
from pathlib import Path
Path(sys.argv[1]).write_text(json.dumps({'pid':os.getpid(),'birth':psutil.Process().create_time()}))
print('holder-ready',flush=True)
end=time.monotonic()+15
while not Path(sys.argv[2]).exists() and time.monotonic()<end:time.sleep(.01)
assert Path(sys.argv[2]).exists()
"""
    root = """import subprocess,sys,time
from pathlib import Path
subprocess.Popen([sys.executable,'-I','-c',sys.argv[1],sys.argv[2],sys.argv[3]],start_new_session=True)
end=time.monotonic()+3
while not Path(sys.argv[2]).exists() and time.monotonic()<end:time.sleep(.01)
assert Path(sys.argv[2]).exists()
print('root-complete',flush=True)
"""
    spawned, before, after = [], [], []
    original_spawn, original_close = Processes.spawn, Processes.close

    def spawn(self, *args, **kwargs):
        process = original_spawn(self, *args, **kwargs)
        spawned.append(process)
        # Controlled barrier: exercise capture only after the root really exits.
        assert process.wait(timeout=3) == 0
        return process

    def close(self):
        before.append([process.poll() for process in self.children])
        try:
            return original_close(self)
        finally:
            after.append([process.poll() for process in self.children])

    failure = None
    result = None
    try:
        with (
            patch("tests.support.native_isolation.verify_isolation", lambda: {}),
            patch.object(Processes, "spawn", spawn),
            patch.object(Processes, "close", close),
        ):
            result = run_audited_client(
                [sys.executable, "-I", "-c", root, holder, str(identity_file), str(release)],
                environment=workspace.environment,
                cwd=workspace.work,
                trace=workspace.work / "unused",
                strace=None,
                timeout=0.2,
            )
    except subprocess.TimeoutExpired as error:
        failure = error
    finally:
        identity = json.loads(identity_file.read_text())
        process = psutil.Process(identity["pid"])
        assert process.create_time() == identity["birth"]
        holder_alive = process.status() != psutil.STATUS_ZOMBIE
        os_group = process.pid == os.getpgid(process.pid)
        assert os_group
        assert process.pid != spawned[0].pid
        queue = select.kqueue()
        try:
            queue.control(
                [
                    select.kevent(
                        process.pid,
                        filter=select.KQ_FILTER_PROC,
                        flags=select.KQ_EV_ADD | select.KQ_EV_ENABLE | select.KQ_EV_ONESHOT,
                        fflags=select.KQ_NOTE_EXIT | 0x04000000,
                    )
                ],
                0,
                0,
            )
            release.touch()
            events = queue.control(None, 1, 2)
            assert len(events) == 1 and events[0].ident == process.pid
            assert events[0].fflags & 0x04000000
            assert os.waitstatus_to_exitcode(events[0].data) == 0
        finally:
            queue.close()
            release.touch()
        process.wait(timeout=2)
    assert before == after == [[0]] and len(spawned) == 1
    print(
        json.dumps(
            {
                "ordinary_python_only": True,
                "network_policy_unmeasured_test_stub": True,
                "root_exit_before_cleanup": before[0][0],
                "root_exit_after_cleanup": after[0][0],
                "holder_separate_group": os_group,
                "holder_alive_after_root_cleanup": holder_alive,
                "initial_capture_timeout_seconds": 0.2,
                "surfaced_timeout_seconds": failure.timeout if failure else None,
                "capture_returned_root_result": result is not None,
                "root_complete_output_captured": (
                    b"root-complete" in result.stdout if result is not None else None
                ),
                "controlled_holder_released_exit_zero": True,
                "native_client_invocations": 0,
                "scope": "stdio holder mechanism only; no historical Native cause/cleanup claim",
            },
            indent=2,
        )
    )
