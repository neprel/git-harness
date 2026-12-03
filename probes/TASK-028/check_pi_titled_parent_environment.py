"""Ordinary Node/Python process observation; no Pi/SDK/client or private output."""
import ctypes
import json
import sys
import os
import subprocess
import tempfile
from pathlib import Path

import psutil

def same_parent_environment(pid):
    """Probe only: same kernel API as psutil, skip post-argv NUL padding."""
    capacity = os.sysconf("SC_ARG_MAX")
    assert 0 < capacity <= 4 * 1024 * 1024
    data = ctypes.create_string_buffer(capacity)
    size = ctypes.c_size_t(capacity)
    mib = (ctypes.c_int * 3)(1, 49, pid)
    libc = ctypes.CDLL(None, use_errno=True)
    call = libc.sysctl
    call.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_uint, ctypes.c_void_p,
                     ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p, ctypes.c_size_t]
    call.restype = ctypes.c_int
    if call(mib, 3, data, ctypes.byref(size), None, 0) != 0:
        raise OSError(ctypes.get_errno(), "same-parent sysctl failed")
    raw = data.raw[:size.value]
    argc = int.from_bytes(raw[:4], sys.byteorder, signed=True)
    assert 0 < argc <= len(raw)
    index = raw.index(b"\0", 4) + 1
    while index < len(raw) and raw[index] == 0:
        index += 1
    for _ in range(argc):
        index = raw.index(b"\0", index) + 1
    padding = 0
    while index < len(raw) and raw[index] == 0:
        index += 1
        padding += 1
    environment = {}
    while index < len(raw) and raw[index] != 0:
        end = raw.index(b"\0", index)
        name, separator, value = raw[index:end].partition(b"=")
        assert separator and name
        environment[os.fsdecode(name)] = os.fsdecode(value)
        index = end + 1
    return environment, padding


results = []
with tempfile.TemporaryDirectory(prefix="task028-node-env-") as directory:
    home = str(Path(directory).resolve())
    environment = {"PATH": os.environ["PATH"], "HOME": home, "TASK028_SENTINEL": "synthetic",
                   "PI_CODING_AGENT_DIR": "relative-profile",
                   "GIT_HARNESS_DIR": ".synthetic-harness", "GIT_HARNESS_FILE": "synthetic.json",
                   "GIT_HARNESS_HISTORY_MAX_SIZE": "512K",
                   "_GIT_HARNESS_PI_REGISTRATION": str(Path(home) / "synthetic-target")}
    for titled in (False, True):
        script = (
            ("process.title='pi';" if titled else "")
            + "console.log(JSON.stringify({ready:true,node:process.versions.node,"
            "homePresent:!!process.env.HOME,sentinel:process.env.TASK028_SENTINEL==='synthetic'}));"
            "process.stdin.once('data',()=>process.exit(0));"
        )
        child = subprocess.Popen(
            ["node", "-e", script], env=environment,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        try:
            ready = json.loads(child.stdout.readline())
            assert ready["ready"] and ready["homePresent"] and ready["sentinel"]
            process = psutil.Process(child.pid)
            captured = process.environ()
            arguments = process.cmdline()
            kernel, padding = same_parent_environment(child.pid)
            results.append({
                "titled": titled, "node": ready["node"],
                "same_kernel_HOME_matches": kernel.get("HOME") == home,
                "same_kernel_all_synthetic_environment_matches": kernel == environment,
                "same_kernel_sentinel_matches": kernel.get("TASK028_SENTINEL") == "synthetic",
                "post_argv_padding_skipped": padding,
                "native_node_HOME_present": ready["homePresent"],
                "psutil_HOME_present": "HOME" in captured,
                "psutil_HOME_matches": captured.get("HOME") == home,
                "psutil_sentinel_matches": captured.get("TASK028_SENTINEL") == "synthetic",
                "argument_count": len(arguments),
                "empty_arguments": arguments.count(""),
                "nonempty_title_only": tuple(a for a in arguments if a) == ("pi",),
            })
        finally:
            child.communicate("quit\n", timeout=5)
            assert child.returncode == 0
print(json.dumps({"platform": os.uname().sysname, "architecture": os.uname().machine,
                  "psutil": psutil.__version__, "observations": results,
                  "native_client_invocations": 0, "qualification": "ordinary local Node; not hosted Intel or actual Pi cause"}, indent=2))
