"""Real nonregular ownership metadata, guarded outside the reader process."""

import json
import os
import stat
import subprocess
import sys

import psutil
import pytest

from git_harness import activation, session
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target


def run_bounded(source):
    child = subprocess.Popen(
        [sys.executable, "-c", source], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    timed_out = False
    try:
        try:
            stdout, stderr = child.communicate(timeout=2)
        except subprocess.TimeoutExpired:
            timed_out = True
            child.kill()
            stdout, stderr = child.communicate(timeout=2)
    finally:
        if child.poll() is None:
            child.kill()
            child.communicate(timeout=2)
    assert not timed_out, "metadata reader blocked beyond its external two-second guard"
    assert child.returncode == 0, stderr
    result = json.loads(stdout)
    assert result["elapsed"] < 0.5  # Measured inside the child, after imports.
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
    operation = (
        "recover(t,{},0.05); result={'unexpected_success':True}"
        if filename == "activation-intent.json"
        else (
            "r=check_registration(t,{},0.05); result={'available':r['available'],"
            "'status':r['status'],'agent_id':r['agent_id']}"
        )
    )
    source = f"""
import json,time
from pathlib import Path
from git_harness.session import Target,check_registration,mutation_lock
from git_harness.activation import recover
from git_harness.errors import GitHarnessError
t=Target(Path({str(target.path)!r}),Path({str(target.launch_directory)!r}))
started=time.monotonic()
try:
 {operation}
except GitHarnessError as error:
 result={{'error':error.code,'exit':int(error.exit_code)}}
 if {filename!r}=='activation-intent.json':
  with mutation_lock(t,0):pass
result['elapsed']=time.monotonic()-started
print(json.dumps(result))
"""
    result = run_bounded(source)
    if filename == "activation-intent.json":
        assert result["error"] == "uncertain_owner" and result["exit"] == 5
    else:
        assert result["available"] is None and result["status"] == "unknown"
        assert result["agent_id"] == "fixture"
        assert {p.name for p in target.runtime_directory.iterdir()} == {filename}
    after = path.lstat()
    assert stat.S_ISFIFO(after.st_mode)
    assert (after.st_dev, after.st_ino, stat.S_IMODE(after.st_mode)) == (
        before.st_dev,
        before.st_ino,
        0o600,
    )
    assert target.path.read_bytes() == before_descriptor


def test_regular_path_swapped_to_fifo_at_open_is_descriptor_checked(workspace):
    path = workspace.work / "metadata.json"
    path.write_bytes(b"{}")
    path.chmod(0o600)
    source = f"""
import json,os,time
from pathlib import Path
from git_harness.activation import _private_read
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


def test_legacy_plain_owner_map_permissions_remain_supported(workspace, fake_harness):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "legacy")
    target = Target(workspace.work / "agent.json", workspace.work)
    native = NativeSession("fake", "A", workspace.work, owner=owner)
    original = session.register(target, native, fake_harness, 1)
    path = target.runtime_directory / "owners.json"
    path.chmod(0o644)
    assert session.registered_owner(target, original)[1] is True
    assert session.register(target, native, fake_harness, 1) == original
    assert not activation.known_enrollments(target)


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
