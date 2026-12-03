"""Ordinary controlled Python FD flags; reject sticky bits as lock ownership."""

import ctypes
import fcntl
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


class FileInfo(ctypes.Structure):
    _fields_ = [
        ("flags", ctypes.c_uint32),
        ("status", ctypes.c_uint32),
        ("offset", ctypes.c_int64),
        ("type", ctypes.c_int32),
        ("guard", ctypes.c_uint32),
    ]


class VStat(ctypes.Structure):
    _fields_ = [
        ("dev", ctypes.c_uint32),
        ("mode", ctypes.c_uint16),
        ("nlink", ctypes.c_uint16),
        ("ino", ctypes.c_uint64),
        ("uid", ctypes.c_uint32),
        ("gid", ctypes.c_uint32),
        ("times", ctypes.c_int64 * 8),
        ("size", ctypes.c_int64),
        ("blocks", ctypes.c_int64),
        ("blksize", ctypes.c_int32),
        ("flags", ctypes.c_uint32),
        ("gen", ctypes.c_uint32),
        ("rdev", ctypes.c_uint32),
        ("spare", ctypes.c_int64 * 2),
    ]


class VInfo(ctypes.Structure):
    _fields_ = [
        ("stat", VStat),
        ("type", ctypes.c_int),
        ("pad", ctypes.c_int),
        ("fsid", ctypes.c_int32 * 2),
    ]


class FDInfo(ctypes.Structure):
    _fields_ = [("file", FileInfo), ("vnode", VInfo)]


assert (ctypes.sizeof(FileInfo), ctypes.sizeof(VStat), ctypes.sizeof(FDInfo)) == (24, 136, 176)
query = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True).proc_pidfdinfo
query.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
query.restype = ctypes.c_int
code = """import fcntl,json,sys
with open(sys.argv[1],'r+b') as stream:
 print(json.dumps({'fd':stream.fileno()}),flush=True)
 for line in sys.stdin:
  command=line.strip()
  if command=='quit':break
  fcntl.flock(stream,fcntl.LOCK_EX if command=='lock' else fcntl.LOCK_UN)
  print('ack',flush=True)
"""
rows = []
with tempfile.TemporaryDirectory(prefix="gh-flock-flag-", dir="/tmp") as temporary:
    path = Path(temporary) / "synthetic.lock"
    path.touch(mode=0o600)
    child = subprocess.Popen(
        [sys.executable, "-I", "-c", code, str(path)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        fd = json.loads(child.stdout.readline())["fd"]

        def command(value):
            child.stdin.write(value + "\n")
            child.stdin.flush()
            assert child.stdout.readline() == "ack\n"

        def observe(phase, candidate_holds):
            info = FDInfo()
            size = query(child.pid, fd, 1, ctypes.byref(info), ctypes.sizeof(info))
            assert size == ctypes.sizeof(info)
            actual = path.stat()
            assert (info.vnode.stat.dev, info.vnode.stat.ino) == (actual.st_dev, actual.st_ino)
            with path.open("r+b") as observer:
                try:
                    fcntl.flock(observer, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    held = False
                except BlockingIOError:
                    held = True
            rows.append(
                {
                    "phase": phase,
                    "candidate_FD_same_device_inode": True,
                    "candidate_FD_WASLOCKED": bool(info.file.flags & 0x4000),
                    "global_conflicting_lock_present": held,
                    "candidate_is_current_holder_by_controlled_sequence": candidate_holds,
                }
            )

        observe("initial", False)
        command("lock")
        observe("candidate-locked", True)
        command("unlock")
        observe("candidate-unlocked-open", False)
        with path.open("r+b") as different:
            fcntl.flock(different, fcntl.LOCK_EX | fcntl.LOCK_NB)
            observe("different-process-holds-after-candidate-unlock", False)
        child.communicate("quit\n", timeout=5)
        assert child.returncode == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)
assert [r["candidate_FD_WASLOCKED"] for r in rows] == [False, True, True, True]
assert [r["global_conflicting_lock_present"] for r in rows] == [False, True, False, True]
print(
    json.dumps(
        {
            "platform": os.uname().sysname,
            "architecture": os.uname().machine,
            "vnode_fdinfo_bytes": ctypes.sizeof(FDInfo),
            "observations": rows,
            "conclusion": (
                "FWASLOCKED plus same inode plus global conflict "
                "does NOT identify current owner"
            ),
            "normal_child_exit_zero": True,
            "native_client_invocations": 0,
        },
        indent=2,
    )
)
