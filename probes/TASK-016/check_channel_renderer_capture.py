"""Exact Renderer.tmux versus file capture with ordinary owned Python actors."""

import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import psutil

source = Path("tests/native/claude/channel_controller.py").read_bytes()
baseline = (
    Path(sys.argv[1]).read_bytes()
    if len(sys.argv) > 1
    else subprocess.check_output(
        ["git", "show", "23258c86:works/tests/native/claude/channel_controller.py"]
    )
)
assert (
    hashlib.sha256(baseline).hexdigest()
    == "2837aa033b546ccd5c4a45b89cabbeebd2955664788c30bedbba9c9d70fce9fd"
)


def method_from(data):
    cls = next(
        n for n in ast.parse(data).body if isinstance(n, ast.ClassDef) and n.name == "Renderer"
    )
    node = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "tmux")
    ns = {"subprocess": subprocess, "tempfile": tempfile}
    exec(compile(ast.Module(body=[node], type_ignores=[]), "exact-Renderer-tmux", "exec"), ns)
    return ns["tmux"]


legacy = method_from(baseline)
file_capture = method_from(source)

records = []
with tempfile.TemporaryDirectory(prefix="task016-renderer-counter-") as temporary:
    directory = Path(temporary)
    actor = directory / "tmux"
    actor.write_text(
        "#!"
        + sys.executable
        + "\n"
        + """
import os,time
mode=os.environ['COUNTER_MODE']
if mode=='held-pipe':
    pid=os.fork()
    if pid==0:
        time.sleep(60)
        os._exit(0)
    with open(os.environ['COUNTER_CHILD'],'w') as stream:stream.write(str(pid))
if mode=='stall':time.sleep(4)
if mode=='nonzero':
    os.write(2,b'controlled renderer error')
    os._exit(7)
os.write(1,b'controlled current frame\\n')
os._exit(0)
"""
    )
    actor.chmod(0o700)
    for method, function in [("legacy", legacy), ("file", file_capture)]:
        for mode in ("normal", "held-pipe", "nonzero", "stall"):
            childfile = directory / (method + "-" + mode + ".pid")
            environment = dict(
                os.environ,
                PATH=str(directory) + os.pathsep + os.environ["PATH"],
                COUNTER_MODE=mode,
                COUNTER_CHILD=str(childfile),
            )
            instance = SimpleNamespace(socket=directory / "unused", environment=environment)
            started = time.monotonic()
            error = None
            output = None
            try:
                output = function(instance, "capture-pane", "-p", "-t", "render")
            except (subprocess.TimeoutExpired, RuntimeError) as exception:
                error = type(exception).__name__
            finally:
                if childfile.exists():
                    child = psutil.Process(int(childfile.read_text()))
                    birth = child.create_time()
                    child.kill()
                    until = time.monotonic() + 5
                    while time.monotonic() < until:
                        if not psutil.pid_exists(child.pid):
                            break
                        if psutil.Process(child.pid).create_time() != birth:
                            break
                        time.sleep(0.01)
                    assert not psutil.pid_exists(child.pid), "owned counter descendant unreaped"
            elapsed = time.monotonic() - started
            if mode == "nonzero":
                assert error == "RuntimeError"
            elif mode == "stall" or method == "legacy" and mode == "held-pipe":
                assert error == "TimeoutExpired"
            else:
                assert error is None and output == "controlled current frame\n", (
                    method,
                    mode,
                    error,
                    repr(output),
                )
            records.append(
                {
                    "method": method,
                    "mode": mode,
                    "error_type": error,
                    "known_current_frame_equal": output == "controlled current frame\n",
                    "elapsed_seconds": elapsed,
                    "owned_descendant_absent": True,
                }
            )
print(
    json.dumps(
        {
            "exact_renderer_source_sha256": hashlib.sha256(source).hexdigest(),
            "original_timeout_seconds": 2,
            "file_capture_timeout_seconds": 2,
            "cases": records,
            "Native_invocations": 0,
            "historical_CI_cause_proved": False,
        },
        indent=2,
    )
)
