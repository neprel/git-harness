"""Reproduce exact fixture cleanup with ordinary Python children, never Codex.

From works/: uv run --locked python ../probes/TASK-028/review_codex_darwin_cleanup.py
"""

import ast
import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import psutil

from git_harness.processes import ProcessIdentity
from git_harness.session import process_alive

root = Path(__file__).resolve().parents[2]
source = subprocess.check_output(
    ["git", "show", "2bb4e1cd:works/tests/native/codex/controller.py"], cwd=root
).decode()
loop = next(
    node for node in ast.walk(ast.parse(source))
    if isinstance(node, ast.For) and isinstance(node.target, ast.Name)
    and node.target.id == "row" and isinstance(node.iter, ast.Name)
    and node.iter.id == "candidates"
)
rows = []
for mode in ("normal", "ignore-TERM", "wrong-birth"):
    code = "import signal,time\n"
    if mode == "ignore-TERM":
        code += "signal.signal(signal.SIGTERM,signal.SIG_IGN)\n"
    code += 'print("ready",flush=True)\ntime.sleep(30)\n'
    child = subprocess.Popen(
        [sys.executable, "-I", "-c", code], stdout=subprocess.PIPE, text=True
    )
    calls = []
    try:
        assert child.stdout.readline().strip() == "ready"
        actual = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        selected = ProcessIdentity(
            actual.pid, actual.created_at + (1 if mode == "wrong-birth" else 0)
        )
        report = {"forced_cleanup": []}

        class ObservedProcess:
            def __init__(self, pid):
                assert pid == actual.pid
                self.process = psutil.Process(pid)

            def create_time(self):
                return self.process.create_time()

            def terminate(self):
                calls.append("TERM")
                self.process.terminate()

            def kill(self):
                calls.append("KILL")
                self.process.kill()

            def wait(self, timeout):
                calls.append("wait" + str(timeout))
                return self.process.wait(timeout)

        scope = {
            "candidates": [asdict(selected)], "ProcessIdentity": ProcessIdentity,
            "process_alive": process_alive, "sys": SimpleNamespace(platform="darwin"),
            "psutil": SimpleNamespace(Process=ObservedProcess, TimeoutExpired=psutil.TimeoutExpired),
            "report": report,
        }
        exec(compile(ast.Module(body=[loop], type_ignores=[]), "<exact cleanup>", "exec"), scope)
        if mode == "wrong-birth":
            assert process_alive(actual) is True and calls == []
            assert report["forced_cleanup"] == []
        else:
            assert process_alive(actual) is False and len(report["forced_cleanup"]) == 1
            assert calls == (
                ["TERM", "wait1", "KILL", "wait1"] if mode == "ignore-TERM"
                else ["TERM", "wait1"]
            )
        rows.append({"case": mode, "fixed_actions": calls, "passed": True})
    finally:
        if child.poll() is None:
            child.terminate()
            child.wait(timeout=2)
print(json.dumps({"ordinary_cleanup_controls": rows, "native_client_invocations": 0}, indent=2))
