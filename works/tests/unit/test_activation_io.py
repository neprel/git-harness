"""Real nonregular ownership metadata, guarded outside the reader process."""

import json
import os
import stat
import subprocess
import sys

import psutil
import pytest

from git_harness import session
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target


def run_bounded(source):
    child = subprocess.Popen(
        [sys.executable, "-c", source], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    try:
        stdout, stderr = child.communicate(timeout=3)
    finally:
        if child.poll() is None:
            child.kill()
            child.communicate()
    assert child.returncode == 0, stderr
    result = json.loads(stdout)
    return result


@pytest.mark.parametrize("filename", ["activation-intent.json", "owners.json"])
def test_real_fifo_returns_unknown_without_writer_or_repair(workspace, filename):
    target = Target(workspace.work / "agent.json", workspace.work)
    data = {"agent_id": "fixture", "harness": "fake", "fake": {"session_id": "A"}}
    target.path.write_text(json.dumps(data))
    before_descriptor = target.path.read_bytes()
    target.runtime_directory.mkdir(mode=0o700)
    path = target.runtime_directory / filename
    os.mkfifo(path, 0o600)
    before = path.lstat()
    operation = """
from types import SimpleNamespace
import psutil
from git_harness.harnesses.base import DiscoverResult,ProbeResult,Activity
from git_harness.session import NativeSession,RuntimeOwner
from git_harness.processes import ProcessIdentity
p=psutil.Process()
native=NativeSession('fake','A',t.launch_directory,
 owner=RuntimeOwner('',ProcessIdentity(p.pid,p.create_time())))
a=SimpleNamespace(name='fake',
 discover=lambda request:DiscoverResult(native,('synthetic SDK / actual Python process',)),
 probe=lambda request:ProbeResult(True,Activity.IDLE,'synthetic current SDK'))
report=check_registration(t,{'fake':a},0.5)
result={'available':report['available'],'status':report['status']}
"""
    source = f"""
import json,time
from pathlib import Path
from git_harness.session import Target,check_registration
t=Target(Path({str(target.path)!r}),Path({str(workspace.work)!r}))
started=time.monotonic()
{operation}
result['elapsed']=time.monotonic()-started
print(json.dumps(result))
"""
    result = run_bounded(source)
    assert result["available"] is True and result["status"] == "idle"
    assert result["elapsed"] < 2
    assert stat.S_ISFIFO(path.lstat().st_mode)
    assert (path.lstat().st_dev, path.lstat().st_ino) == (before.st_dev, before.st_ino)
    assert target.path.read_bytes() == before_descriptor


def test_regular_path_swapped_to_fifo_at_open_is_descriptor_checked(workspace):
    path = workspace.work / "metadata.json"
    path.write_bytes(b"{}")
    path.chmod(0o600)
    source = f"""
import json,os,time
from pathlib import Path
from git_harness.runtime import _private_read
p=Path({str(path)!r})
original=os.open
swapped=False
def swap(file,flags,*args,**kwargs):
 global swapped
 if Path(file)==p and not swapped:
  swapped=True;p.unlink();os.mkfifo(p,0o600)
 return original(file,flags,*args,**kwargs)
os.open=swap
started=time.monotonic()
try:
 _private_read(p);result={{'unexpected_success':True}}
except ValueError:
 result={{'refused':True}}
result['elapsed']=time.monotonic()-started
print(json.dumps(result))
"""
    assert run_bounded(source)["refused"]
    assert stat.S_ISFIFO(path.lstat().st_mode)


def test_legacy_plain_read_map_permissions_preserve_data_without_owner(workspace, fake_harness):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    target = Target(workspace.work / "agent.json", workspace.work)
    native = NativeSession("fake", "A", workspace.work, owner=owner, history_context="read-origin")
    original = session.register(target, native, fake_harness, 1)
    path = target.runtime_directory / "owners.json"
    path.parent.mkdir(mode=0o700)
    value = {
        "old digest": {
            "native_contexts": {
                "fake": {
                    "descriptor": original,
                    "launch_directory": str(workspace.work),
                    "history_context": native.history_context,
                    "owner": "unusable legacy proof",
                }
            }
        }
    }
    path.write_text(json.dumps(value))
    path.chmod(0o644)
    before = path.read_bytes()
    captured = session.native_session(target, original)
    assert captured.history_context == native.history_context and captured.owner is None
    assert session.register(target, native, fake_harness, 1) == original
    assert path.read_bytes() == before and stat.S_IMODE(path.stat().st_mode) == 0o644


def test_nonregular_registration_json_is_refused_before_read(workspace):
    path = workspace.work / "agent.json"
    os.mkfifo(path, 0o600)
    before = path.lstat()
    source = f"""
import json,time
from pathlib import Path
from git_harness.session import Target,check_registration
from git_harness.errors import GitHarnessError
t=Target(Path({str(path)!r}),Path({str(workspace.work)!r}))
started=time.monotonic()
try:
 check_registration(t,{{}},0.05);result={{'unexpected_success':True}}
except GitHarnessError as error:
 result={{'error':error.code,'exit':int(error.exit_code)}}
result['elapsed']=time.monotonic()-started
print(json.dumps(result))
"""
    result = run_bounded(source)
    assert result["error"] == "invalid_registration" and result["exit"] == 2
    after = path.lstat()
    assert stat.S_ISFIFO(after.st_mode) and after.st_ino == before.st_ino
    assert not (workspace.work / ".agent.json.runtime").exists()
