"""Ordinary Python coordination/FD closure controls, never a native client."""

import ctypes
import errno
import fcntl
import json
import os
import select
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

library = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
query = library.proc_pidfdinfo
query.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
query.restype = ctypes.c_int
inventory = library.proc_pidinfo
inventory.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
inventory.restype = ctypes.c_int

code = """import fcntl,json,os,sys
coordinator=open(sys.argv[1],'r+b')
writer=open(sys.argv[2],'r+b')
fcntl.flock(coordinator,fcntl.LOCK_EX)
fcntl.flock(writer,fcntl.LOCK_EX)
fcntl.flock(coordinator,fcntl.LOCK_UN)
print(json.dumps({'fd':writer.fileno()}),flush=True)
assert sys.stdin.readline()=='close\\n'
print('attempt',flush=True)
fcntl.flock(coordinator,fcntl.LOCK_EX)
fd=writer.fileno()
writer.close()
fcntl.flock(coordinator,fcntl.LOCK_UN)
print('closed',flush=True)
assert sys.stdin.readline()=='reuse\\n'
other=open(sys.argv[3],'r+b')
if other.fileno()!=fd:
 os.dup2(other.fileno(),fd)
fcntl.flock(other,fcntl.LOCK_EX)
print('reused',flush=True)
assert sys.stdin.readline()=='quit\\n'
"""


def line(child):
    assert select.select([child.stdout], [], [], 5)[0], "controlled child stalled"
    value = child.stdout.readline()
    assert value
    return value


def command(child, value):
    child.stdin.write(value.encode() + b"\n")
    child.stdin.flush()


def metadata(pid, fd):
    # Layout independently checked with full public ctypes structs in the flag
    # control. proc_fileinfo=24 bytes; vnode stat device at24 and inode at32.
    data = ctypes.create_string_buffer(176)
    result = query(pid, fd, 1, data, len(data))
    if result == 0:
        return ctypes.get_errno()
    assert result == len(data)
    return (
        struct.unpack_from("=I", data.raw, 0)[0],
        struct.unpack_from("=I", data.raw, 24)[0],
        struct.unpack_from("=Q", data.raw, 32)[0],
    )


with tempfile.TemporaryDirectory(prefix="gh-coordinated-fd-", dir="/tmp") as temporary:
    root = Path(temporary)
    paths = [root / name for name in ("coordinate", "writer", "other")]
    for path in paths:
        path.touch(mode=0o600)
    child = subprocess.Popen(
        [sys.executable, "-I", "-c", code, *map(str, paths)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        fd = json.loads(line(child))["fd"]
        # One known PID, 4096 entries plus an overflow sentinel; no census.
        data = ctypes.create_string_buffer(4097 * 8)
        count = inventory(child.pid, 1, 0, data, len(data))
        assert 0 < count < len(data) and count % 8 == 0
        descriptors = list(struct.iter_unpack("=iI", data.raw[:count]))
        assert (fd, 1) in descriptors  # PROX_FDTYPE_VNODE.
        info = paths[1].stat()
        with paths[0].open("rb") as coordinate:
            fcntl.flock(coordinate, fcntl.LOCK_EX | fcntl.LOCK_NB)
            command(child, "close")
            assert line(child) == b"attempt\n"
            assert not select.select([child.stdout], [], [], 0.1)[0]
            held = metadata(child.pid, fd)
            assert isinstance(held, tuple)
            assert held[0] & 0x4000 and held[1:] == (info.st_dev, info.st_ino)
            with paths[1].open("rb") as observer:
                try:
                    fcntl.flock(observer, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    pass
                else:
                    raise AssertionError("writer released before coordination")
        assert line(child) == b"closed\n"
        assert child.poll() is None
        assert metadata(child.pid, fd) == errno.EBADF
        command(child, "reuse")
        assert line(child) == b"reused\n"
        reused = metadata(child.pid, fd)
        assert isinstance(reused, tuple) and reused[0] & 0x4000
        assert reused[1:] != (info.st_dev, info.st_ino)
        child.communicate(b"quit\n", timeout=5)
        assert child.returncode == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)

print(
    json.dumps(
        {
            "platform": os.uname().sysname,
            "architecture": os.uname().machine,
            "known_pid_bounded_inventory_contains_writer": True,
            "coordinated_close_blocks_while_observer_holds_coordinator": True,
            "writer_conflict_and_candidate_inode_flag_present_before_close": True,
            "closed_fd_returns_EBADF_while_child_alive": True,
            "reused_fd_with_flag_has_different_inode": True,
            "normal_child_exit_zero": True,
            "native_client_invocations": 0,
            "scope": "controlled lifecycle only; not pinned native server ownership proof",
        },
        indent=2,
    )
)
