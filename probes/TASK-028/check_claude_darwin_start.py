"""Ordinary Darwin ps lstart control for pinned Claude metadata source mapping."""

import datetime
import json
import os
import subprocess
import sys

import psutil

assert sys.platform == "darwin"
child = subprocess.Popen(
    [sys.executable, "-I", "-c", "import sys;print('ready',flush=True);sys.stdin.readline()"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
try:
    assert child.stdout.readline() == b"ready\n"
    process = psutil.Process(child.pid)
    before = process.create_time()
    result = subprocess.run(
        ["/bin/ps", "-o", "lstart=", "-p", str(child.pid)],
        env={**os.environ, "LC_ALL": "C", "TZ": "UTC"},
        capture_output=True,
        timeout=1,
        check=True,
    )
    assert 0 < len(result.stdout) < 256 and not result.stderr
    value = result.stdout.decode("ascii").strip()
    parsed = datetime.datetime.strptime(value, "%a %b %d %H:%M:%S %Y").replace(tzinfo=datetime.UTC)
    assert parsed.timestamp() == int(before)
    assert process.create_time() == before
    child.communicate(b"done\n", timeout=2)
    assert child.returncode == 0
finally:
    if child.poll() is None:
        child.kill()
        child.wait(timeout=2)
print(
    json.dumps(
        {
            "platform": sys.platform,
            "architecture": os.uname().machine,
            "ordinary_python_child": True,
            "system_ps_lstart_C_locale_UTC": True,
            "parsed_lstart_epoch_equals_truncated_psutil_birth": True,
            "birth_unchanged_across_observation": True,
            "normal_child_exit_zero": True,
            "native_client_invocations": 0,
            "scope": "OS observation only; actual Claude publication not executed",
        },
        indent=2,
    )
)
