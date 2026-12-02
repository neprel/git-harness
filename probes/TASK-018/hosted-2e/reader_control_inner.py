"""Actual Python-only private PTY inherited/duplicate-descriptor read control."""
import json
import os
import pty
import signal
import sys
import time
import tty
from pathlib import Path
from types import SimpleNamespace

import psutil

sys.path.insert(0, "/opt/reader")
from reader_observer import snapshot

master, slave = pty.openpty()
ack_read, ack_write = os.pipe()
tty.setraw(slave)
child = os.fork()
if child == 0:
    os.close(master)
    os.close(ack_read)
    os.dup2(slave, 0)
    alias = os.dup(slave)
    try:
        data = bytearray(1)
        assert os.readv(alias, [data]) == 1 and data == b"\r"
        os.write(ack_write, b"1")
        time.sleep(3)
    finally:
        os._exit(0)
try:
    os.close(ack_write)
    fixture = SimpleNamespace(pane=child, known={pid: psutil.Process(pid).create_time() for pid in (os.getpid(), child)})
    # Child has completed dup2 before the positive snapshot.
    end = time.monotonic() + 1
    while os.stat(f"/proc/{child}/fd/0").st_rdev != os.fstat(slave).st_rdev:
        assert time.monotonic() < end
        time.sleep(0.001)
    before = snapshot(fixture)
    start_ns = time.time_ns()
    assert os.write(master, b"\r") == 1
    assert os.read(ack_read, 1) == b"1"
    end_ns = time.time_ns()
    after = snapshot(fixture)
    assert not before["incomplete"] and not after["incomplete"]
    Path("/tmp/reader-control-meta.json").write_text(json.dumps({"snapshots": [before, after], "start_ns": start_ns, "end_ns": end_ns, "child": child, "parent": os.getpid()}))
finally:
    os.kill(child, signal.SIGTERM)
    os.waitpid(child, 0)
    for descriptor in (master, slave, ack_read):
        os.close(descriptor)
