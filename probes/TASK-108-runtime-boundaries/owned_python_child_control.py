"""Exact owned parent/child with different Python images; no Native client or matcher."""

import ast
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import psutil

sys.path.insert(0, str(Path.cwd().resolve()))
from git_harness.harnesses.base import DiscoverRequest, DiscoverResult, LaunchPlan
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, process_alive
from tests.integration import test_run_command as run
from tests.support.history_harness import HistoryHarness

FRAME = str(Path(sys.argv[1]).absolute())
BASELINE = "--baseline" in sys.argv[2:]
Run = run.RunHarness
if BASELINE:
    source = subprocess.check_output(
        ["git", "show", "60fbf083:works/tests/integration/test_run_command.py"],
        text=True,
    )
    node = next(
        n
        for n in ast.parse(source).body
        if isinstance(n, ast.ClassDef) and n.name == "RunHarness"
    )
    scope = dict(vars(run))
    exec(compile(ast.Module(body=[node], type_ignores=[]), "<baseline>", "exec"), scope)
    Run = scope["RunHarness"]
CORE = """import json,subprocess,sys
child=subprocess.Popen(json.loads(sys.argv[1]),stdout=subprocess.PIPE)
assert child.stdout.readline()==b'ready\\n'
print(child.pid,flush=True)
try: sys.stdin.read(1)
finally: child.terminate();child.wait()
"""
with tempfile.TemporaryDirectory(prefix="gh-owned-child-") as directory:
    root = Path(directory).resolve()
    cwd = root / "work"
    cwd.mkdir()
    home = root / "home"
    home.mkdir()
    script = root / "native.py"
    script.write_text(
        "import threading;print('ready',flush=True);threading.Event().wait()"
    )
    target = Target(cwd / "agent.json", cwd)
    native = root / "native"
    native.mkdir()
    (native / "alpha").mkdir()
    config = native / "alpha" / "launch-request.json"
    env = {
        "HOME": str(home),
        "PATH": os.defpath,
        "GIT_HARNESS_MCP_TEST_ROOT": str(root),
    }
    argv = (sys.executable, str(script), str(config), "new-owned")
    core = subprocess.Popen(
        [FRAME, "-I", "-c", CORE, json.dumps(argv)],
        cwd=cwd,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        child = psutil.Process(int(core.stdout.readline()))
        parent = psutil.Process(core.pid)
        child_id = ProcessIdentity(child.pid, child.create_time())
        parent_id = ProcessIdentity(parent.pid, parent.create_time())
        assert not Path(child.exe()).samefile(parent.exe())
        assert child.ppid() == parent.pid and child.cmdline()[1:] == list(argv[1:])
        proxy = SimpleNamespace(**vars(psutil))
        proxy.Process = lambda pid=None: psutil.Process(
            core.pid if pid is None else pid
        )
        config.write_text(json.dumps({"harness": "alpha", "target": str(target.path)}))
        adapter = Run("alpha", root / "native", target)
        request = DiscoverRequest(
            cwd,
            env,
            registration_path=target.path,
            launch_process=child_id,
            timeout=0.1,
        )
        with patch.dict(
            adapter.discover.__func__.__globals__, PROGRAM=script, psutil=proxy
        ):
            positive = adapter.discover(request)
            from dataclasses import replace

            wrong_home = adapter.discover(
                replace(request, environment={**env, "HOME": str(root)})
            )
            wrong_sid = adapter.discover(replace(request, session_id="foreign"))
        path = Path("tests/support/mcp_program.py").resolve()
        raw = (
            subprocess.check_output(
                ["git", "show", "60fbf083:works/tests/support/mcp_program.py"],
                text=True,
            )
            if BASELINE
            else path.read_text()
        )
        tree = ast.parse(raw)
        node = next(n for n in tree.body if isinstance(n, ast.ClassDef))
        os_proxy = SimpleNamespace(**vars(os))
        os_proxy.getpid = lambda: core.pid
        namespace = dict(
            root=root,
            psutil=proxy,
            os=os_proxy,
            json=json,
            sys=sys,
            Path=Path,
            HistoryHarness=HistoryHarness,
            LaunchPlan=LaunchPlan,
            ProcessIdentity=ProcessIdentity,
            RuntimeOwner=RuntimeOwner,
            NativeSession=NativeSession,
            process_alive=process_alive,
        )
        exec(
            compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"),
            namespace,
        )
        managed = namespace["Harness"]("fake", root / "native")
        managed.launched = (argv, parent_id)
        config.write_text(
            json.dumps(
                {
                    "harness": "fake",
                    "target": str(target.path),
                    "native": str(root / "native"),
                }
            )
        )
        found = managed.discover(request)
        foreign = managed.discover(replace(request, session_id="foreign"))
        managed.launched = ((*argv, "wrong-entry"), parent_id)
        extra = managed.discover(request)
        managed.launched = (
            argv,
            ProcessIdentity(os.getpid(), psutil.Process().create_time()),
        )
        wrong_origin = managed.discover(request)
        results = {
            "actual_images_differ": True,
            "run_positive": isinstance(positive, DiscoverResult),
            "run_reason": getattr(positive, "reason", None),
            "run_wrong_home_refused": not isinstance(wrong_home, DiscoverResult),
            "run_wrong_sid_refused": not isinstance(wrong_sid, DiscoverResult),
            "mcp_positive": isinstance(found, DiscoverResult),
            "mcp_reason": getattr(found, "reason", None),
            "mcp_foreign_refused": not isinstance(foreign, DiscoverResult),
            "mcp_wrong_entry_refused": not isinstance(extra, DiscoverResult),
            "mcp_foreign_origin_refused": not isinstance(wrong_origin, DiscoverResult),
        }
        print(json.dumps(results, sort_keys=True))
        assert results["run_positive"] is not BASELINE
        assert results["mcp_positive"] is not BASELINE
        assert all(
            value is True for key, value in results.items() if key.endswith("refused")
        )
        if BASELINE:
            assert results["run_reason"].endswith("[image]")
            assert results["mcp_reason"].endswith("[image]")
    finally:
        core.communicate(input="x", timeout=3)
        assert core.returncode == 0
