"""Owned stdlib Framework parent/child controls; no Native client or version gate."""

import ast
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd().resolve()))

import psutil

from git_harness.harnesses.base import DiscoverRequest, DiscoverResult
from git_harness.harnesses.codex import read_context as codex_context
from git_harness.processes import ProcessIdentity
from git_harness.session import Target, native_session, process_alive, read_registration
from tests.integration import test_run_command
from tests.native.claude import controller

WORK = Path.cwd().resolve()
FRAME = Path(sys.argv[1]).absolute()
BASELINE = "--baseline" in sys.argv[2:]
WAIT = "import sys,threading;print('ready',flush=True);threading.Event().wait()"
CORE = """import json,subprocess,sys
argv=json.loads(sys.argv[1])
child=subprocess.Popen(argv,stdout=subprocess.PIPE,executable=sys.argv[2] or None)
assert child.stdout.readline()==b'ready\\n'
print(child.pid,flush=True)
try: sys.stdin.read(1)
finally: child.terminate();child.wait()
"""


def owned(argv, cwd, env, executable=None):
    parent = subprocess.Popen(
        [str(FRAME), "-I", "-c", CORE, json.dumps(argv), executable or ""],
        cwd=cwd,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    child_pid = int(parent.stdout.readline())
    return parent, psutil.Process(parent.pid), psutil.Process(child_pid)


def close(parent):
    parent.communicate(input="x", timeout=3)
    assert parent.returncode == 0


def proxy(core):
    return SimpleNamespace(
        Process=lambda pid=None: psutil.Process(core.pid if pid is None else pid),
        Error=psutil.Error,
        NoSuchProcess=psutil.NoSuchProcess,
    )


def function(path, name, namespace):
    raw = path.read_text()
    if BASELINE:
        relative = path.relative_to(WORK.parent)
        raw = subprocess.check_output(
            ["git", "show", "a48f9fdd:" + str(relative)], cwd=WORK, text=True
        )
    tree = ast.parse(raw)
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), namespace)
    return namespace[name]


with tempfile.TemporaryDirectory(prefix="gh-framework-proof-") as directory:
    root = Path(directory).resolve()
    cwd = root / "work"
    cwd.mkdir()
    home = root / "home"
    home.mkdir()
    profile = root / "claude"
    profile.mkdir()
    codex = root / "codex"
    codex.mkdir()
    binary = root / "bin"
    binary.mkdir()
    client = binary / "claude"
    client.write_text("owned fixture executable")
    client.chmod(0o700)
    env = {
        "HOME": str(home),
        "CLAUDE_CONFIG_DIR": str(profile),
        "CODEX_HOME": str(codex),
        "PATH": str(binary) + os.pathsep + os.defpath,
    }
    target = Target(cwd / "selected.json", cwd)
    prefix = (str(FRAME), "-I", "-c", WAIT)
    sid = "10000000-0000-4000-8000-000000000001"
    results = {}
    argv = [*prefix, str(target.path), str(cwd), str(client), sid, "new"]
    parent, core, child = owned(argv, cwd, env)
    try:
        identity = ProcessIdentity(core.pid, core.create_time())
        assert child.ppid() == core.pid and child.uids().real == os.geteuid()
        assert Path(child.cwd()).resolve() == cwd and child.cmdline()[1:] == argv[1:]
        assert Path(child.exe()).samefile(core.exe())
        with (
            patch.object(controller, "installed_invocation", lambda **kw: prefix),
            patch.dict(os.environ, env, clear=True),
        ):
            capture = function(
                WORK / "tests/native/claude/controller.py",
                "captured_launch",
                dict(vars(controller)),
            )
            results["claude"] = capture(target, identity, profile) == ProcessIdentity(
                child.pid, child.create_time()
            )
        results["framework_image_differs_from_launcher"] = not Path(core.exe()).samefile(FRAME)
        frame_image = core.exe()
    finally:
        close(parent)
    argv = [*prefix, str(target.path), str(cwd), ""]
    parent, core, child = owned(argv, cwd, env)
    try:
        namespace = dict(
            os=os,
            psutil=psutil,
            Path=Path,
            ProcessIdentity=ProcessIdentity,
            process_alive=process_alive,
            installed_invocation=lambda **kw: prefix,
            read_registration=read_registration,
            native_session=native_session,
            read_context=codex_context,
        )
        capture = function(WORK / "tests/native/codex/controller.py", "captured_launch", namespace)
        results["codex"] = capture(
            target, ProcessIdentity(core.pid, core.create_time())
        ) == ProcessIdentity(child.pid, child.create_time())
    finally:
        close(parent)
    script = cwd / "native.py"
    script.write_text("import sys;print('ready',flush=True);sys.stdin.read(1)")
    harness = test_run_command.RunHarness("alpha", root / "native", target)
    if BASELINE:
        from types import MethodType

        harness.discover = MethodType(
            function(
                WORK / "tests/integration/test_run_command.py",
                "discover",
                dict(vars(test_run_command)),
            ),
            harness,
        )
    config = harness.root / "launch-request.json"
    config.write_text(json.dumps({"target": str(target.path), "harness": "alpha"}))
    argv = [str(FRAME), str(script), str(config), "alpha-new"]
    parent, core, child = owned(argv, cwd, env)
    try:
        with (
            patch.object(test_run_command, "psutil", proxy(core)),
            patch.object(test_run_command, "sys", SimpleNamespace(executable=str(FRAME))),
            patch.object(test_run_command, "PROGRAM", script),
        ):
            found = harness.discover(
                DiscoverRequest(
                    cwd,
                    env,
                    registration_path=target.path,
                    launch_process=ProcessIdentity(child.pid, child.create_time()),
                    timeout=1,
                )
            )
            results["run_discovery"] = isinstance(found, DiscoverResult)
        namespace = dict(
            psutil=proxy(core),
            Path=Path,
            ProcessIdentity=ProcessIdentity,
            process_alive=process_alive,
            os=os,
            sys=SimpleNamespace(executable=str(FRAME)),
            target=target,
            env=env,
            runtime_environment=lambda identity: psutil.Process(identity.pid).environ(),
        )
        current = function(WORK / "tests/native/pi/controller.py", "current_process", namespace)
        view = SimpleNamespace(
            pid=child.pid, birth=child.create_time(), status=None, record={"argv": argv}
        )
        try:
            current(view)
        except AssertionError:
            results["pi_current"] = False
        else:
            results["pi_current"] = True
    finally:
        close(parent)
    # Same real runtime image does not authorize a forged argv0.
    expected = [str(FRAME), str(script), str(config), "alpha-new"]
    forged = ["/fixture/foreign-python", *expected[1:]]
    parent, core, child = owned(forged, cwd, env, frame_image)
    try:
        assert Path(child.exe()).samefile(core.exe()) and child.cmdline()[0] == forged[0]
        harness.observed = None
        with (
            patch.object(test_run_command, "psutil", proxy(core)),
            patch.object(test_run_command, "sys", SimpleNamespace(executable=str(FRAME))),
            patch.object(test_run_command, "PROGRAM", script),
        ):
            found = harness.discover(
                DiscoverRequest(
                    cwd,
                    env,
                    registration_path=target.path,
                    launch_process=ProcessIdentity(child.pid, child.create_time()),
                    timeout=1,
                )
            )
            results["foreign_argv0_refused_run"] = not isinstance(found, DiscoverResult)
        namespace = dict(
            psutil=proxy(core),
            Path=Path,
            ProcessIdentity=ProcessIdentity,
            process_alive=process_alive,
            os=os,
            sys=SimpleNamespace(executable=str(FRAME)),
            target=target,
            env=env,
            runtime_environment=lambda identity: psutil.Process(identity.pid).environ(),
        )
        current = function(WORK / "tests/native/pi/controller.py", "current_process", namespace)
        view = SimpleNamespace(
            pid=child.pid, birth=child.create_time(), status=None, record={"argv": expected}
        )
        try:
            current(view)
        except AssertionError:
            results["foreign_argv0_refused_pi"] = True
        else:
            results["foreign_argv0_refused_pi"] = False
    finally:
        close(parent)
    print(json.dumps(results, sort_keys=True))
    positives = {"claude", "codex", "run_discovery", "pi_current"}
    assert all(
        value == (not BASELINE if key in positives else True) for key, value in results.items()
    ), results
