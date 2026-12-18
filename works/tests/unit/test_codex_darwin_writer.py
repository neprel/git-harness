"""Pinned-coordinator observation controls; ordinary Python, no native client."""

import ctypes
import errno
import select
import stat
import subprocess
import sys
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.errors import GitHarnessError
from git_harness.harnesses.codex import api, runtime
from git_harness.processes import ProcessIdentity
from git_harness.runtime import Budget


@pytest.fixture
def metadata(monkeypatch, tmp_path, fake_clock):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    path = tmp_path / "writer"
    path.touch()
    state = SimpleNamespace(
        info=path.stat(),
        identity=ProcessIdentity(1234, 12.0),
        flags=0x4000,
        mode=stat.S_IFREG | 0o600,
        kind=1,
        inventory_size=8,
        metadata_size=176,
        error=errno.EACCES,
        device_delta=0,
        inode_delta=0,
        calls=[],
    )

    def inventory(pid, flavor, argument, entries, capacity):
        assert (pid, flavor, argument, capacity) == (1234, 1, 0, 4097 * 8)
        entries[0].fd, entries[0].kind = 17, state.kind
        state.calls.append("inventory")
        ctypes.set_errno(state.error)
        return state.inventory_size

    def query(pid, fd, flavor, pointer, capacity):
        assert (pid, fd, flavor, capacity) == (1234, 17, 1, 176)
        value = pointer._obj
        value.file.flags = state.flags
        value.vnode.stat.mode = state.mode
        value.vnode.stat.dev = state.info.st_dev + state.device_delta
        value.vnode.stat.ino = state.info.st_ino + state.inode_delta
        state.calls.append("metadata")
        ctypes.set_errno(state.error)
        return state.metadata_size

    def library(path, *, use_errno):
        assert path == "/usr/lib/libproc.dylib" and use_errno
        return SimpleNamespace(proc_pidinfo=inventory, proc_pidfdinfo=query)

    monkeypatch.setattr(ctypes, "CDLL", library)
    monkeypatch.setattr(runtime, "process_alive", lambda process: process == state.identity)
    return state


def observed(state, timeout=1):
    return runtime._darwin_fd_owned(state.info, state.identity, Budget(timeout))


def test_exact_known_pid_inode_and_successful_lock_flag(metadata):
    assert observed(metadata) is True
    assert metadata.calls == ["inventory", "metadata"]


@pytest.mark.parametrize(
    "field,value",
    [("flags", 0), ("mode", stat.S_IFDIR), ("kind", 2), ("inode_delta", 1), ("device_delta", 1)],
)
def test_incomplete_writer_match_is_not_positive(metadata, field, value):
    setattr(metadata, field, value)
    assert observed(metadata) is False


@pytest.mark.parametrize("size", [7, 4097 * 8, 4097 * 8 + 8])
def test_oversized_or_malformed_inventory_refuses(metadata, size):
    metadata.inventory_size = size
    with pytest.raises(api.APIError, match="bounded"):
        observed(metadata)
    assert metadata.calls == ["inventory"]


@pytest.mark.parametrize("operation", ["inventory", "metadata"])
def test_permission_error_refuses(metadata, operation):
    setattr(metadata, operation + "_size", 0)
    with pytest.raises(OSError) as error:
        observed(metadata)
    assert error.value.errno == errno.EACCES


@pytest.mark.parametrize("error", [errno.EBADF, errno.ENOENT])
def test_closed_unrelated_descriptor_does_not_establish_owner(metadata, error):
    metadata.metadata_size, metadata.error = 0, error
    assert observed(metadata) is False


def test_partial_metadata_refuses(metadata):
    metadata.metadata_size = 175
    with pytest.raises(api.APIError, match="incomplete"):
        observed(metadata)


@pytest.mark.parametrize("alive", [False, None])
def test_unknown_or_changed_process_lifetime_refuses(metadata, monkeypatch, alive):
    results = iter([True, alive])
    monkeypatch.setattr(runtime, "process_alive", lambda process: next(results))
    with pytest.raises(api.APIError, match="changed"):
        observed(metadata)


def test_dead_candidate_or_expired_budget_precedes_fd_lookup(metadata, monkeypatch):
    with pytest.raises(GitHarnessError, match="time budget"):
        observed(metadata, 0)
    monkeypatch.setattr(runtime, "process_alive", lambda process: False)
    with pytest.raises(api.APIError, match="unverified"):
        observed(metadata)
    assert metadata.calls == []


@pytest.mark.darwin_kernel
def test_real_coordinated_python_holder_close_and_fd_reuse(
    processes, tmp_path, monkeypatch, fake_clock
):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    import fcntl

    paths = [tmp_path / name for name in ("coordinate", "writer", "other")]
    for path in paths:
        path.touch()
    code = """import fcntl,os,sys
coordinator=open(sys.argv[1],'rb')
writer=open(sys.argv[2],'rb')
fcntl.flock(coordinator,fcntl.LOCK_EX)
fcntl.flock(writer,fcntl.LOCK_EX)
fcntl.flock(coordinator,fcntl.LOCK_UN)
print('ready',flush=True)
assert sys.stdin.readline()=='close\\n'
print('attempt',flush=True)
fcntl.flock(coordinator,fcntl.LOCK_EX)
fd=writer.fileno()
writer.close()
fcntl.flock(coordinator,fcntl.LOCK_UN)
print('closed',flush=True)
assert sys.stdin.readline()=='reuse\\n'
other=open(sys.argv[3],'rb')
if other.fileno()!=fd:os.dup2(other.fileno(),fd)
fcntl.flock(other,fcntl.LOCK_EX)
print('reused',flush=True)
assert sys.stdin.readline()=='quit\\n'
"""
    child = processes.spawn(
        [sys.executable, "-I", "-c", code, *map(str, paths)], stdin=subprocess.PIPE
    )

    def line():
        assert select.select([child.stdout], [], [])[0]
        return child.stdout.readline()

    def command(value):
        child.stdin.write(value.encode() + b"\n")
        child.stdin.flush()

    assert line() == b"ready\n"
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    info = paths[1].stat()
    with paths[0].open("rb") as coordinator:
        fcntl.flock(coordinator, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert runtime._darwin_fd_owned(info, identity, Budget(1)) is True
        command("close")
        assert line() == b"attempt\n"
        assert not select.select([child.stdout], [], [], 0)[0]
        assert runtime._darwin_fd_owned(info, identity, Budget(1)) is True
    assert line() == b"closed\n"
    assert child.poll() is None
    assert runtime._darwin_fd_owned(info, identity, Budget(1)) is False
    command("reuse")
    assert line() == b"reused\n"
    assert runtime._darwin_fd_owned(info, identity, Budget(1)) is False
    child.communicate(b"quit\n")
    assert child.returncode == 0
