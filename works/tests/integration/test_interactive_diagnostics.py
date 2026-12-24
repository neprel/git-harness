"""Real ordinary Python exec/PTY boundaries; never execute a native client."""

import errno
import os
import pty
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.cli import main
from git_harness.commands import run
from git_harness.harnesses.claude import launch
from git_harness.session import Target

pytestmark = pytest.mark.integration
SID = "10000000-0000-4000-8000-000000000001"


@pytest.mark.parametrize("harness", ["claude", "codex"])
def test_core_and_exec_helper_share_file_but_direct_and_child_fd2_keep_original_pty(
    tmp_path, harness
):
    helper = r"""
import os,subprocess,sys
from pathlib import Path
from git_harness.harnesses.claude import launch
target,cwd,sid=sys.argv[1:]
os.environ[launch.REGISTRATION]=target
def supervise(*args,**kwargs):
    print("HELPER_PY_WARNING",file=sys.stderr)
    assert os.isatty(2)
    os.write(2,b"HELPER_DIRECT_FD2\n")
    child="import os;assert os.isatty(2);os.write(2,b'CHILD_FD2\\n')"
    subprocess.run([sys.executable,"-I","-c",child],check=True)
    return 0
launch.supervisor.supervise=supervise
raise SystemExit(launch.main([target,cwd,str(Path(sys.executable).resolve()),sid,"new"]))
"""
    if harness == "codex":
        helper = helper.replace("harnesses.claude", "harnesses.codex")
        helper = helper.replace("launch.REGISTRATION", "launch.registration.REGISTRATION")
        helper = helper.replace("launch.supervisor.supervise=supervise", "launch.run=supervise")
        helper = helper.replace(
            '[target,cwd,str(Path(sys.executable).resolve()),sid,"new"]', "[target,cwd,sid]"
        )
        helper = helper.replace(
            'print("HELPER_PY_WARNING",file=sys.stderr)',
            "from git_harness.harnesses.codex.history import _warn_fields; "
            '_warn_fields({"HELPER_PY_WARNING":True},set())',
        )
    core = r"""
import os,subprocess,sys
from git_harness.cli import main
from git_harness.commands import run
project,helper,sid=sys.argv[1:]
before=os.fstat(2)
def interactive(target,*args,**kwargs):
    print("CORE_PY_WARNING",file=sys.stderr)
    now=os.fstat(2)
    assert (now.st_dev,now.st_ino)==(before.st_dev,before.st_ino) and os.isatty(2)
    os.write(2,b"CORE_DIRECT_FD2\n")
    command=[sys.executable,"-I","-c",helper,str(target.path),str(target.launch_directory),sid]
    return subprocess.run(command).returncode
run.interactive=interactive
raise SystemExit(main(["run","--target",project,"--harness","claude"]))
"""
    master, slave = pty.openpty()
    try:
        result = subprocess.run(
            [sys.executable, "-I", "-c", core, str(tmp_path), helper, SID],
            env={
                "PATH": os.environ["PATH"],
                "GIT_HARNESS_DIR": "selected",
                "GIT_HARNESS_FILE": "worker.json",
            },
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=slave,
        )
        os.set_blocking(master, False)
        terminal = bytearray()
        while True:
            try:
                chunk = os.read(master, 65536)
            except OSError as error:
                if error.errno not in {errno.EIO, errno.EAGAIN}:
                    raise
                break
            if not chunk:
                break
            terminal.extend(chunk)
        assert result.returncode == 0, terminal.decode(errors="replace")
        assert result.stdout == b""
        path = tmp_path / "selected/.worker.json.runtime/diagnostics.log"
        setup, separator, helper_log = path.read_text().partition("CORE_PY_WARNING\n")
        assert separator and "Claude: grant normal project trust" in setup
        assert "approve the project-local git-harness-tools" in setup
        assert "warning: Hooks use installed git-harness" in setup
        if harness == "claude":
            assert helper_log == "HELPER_PY_WARNING\n"
        else:
            assert (
                helper_log
                == "warning: Codex read_history: additional native field 'HELPER_PY_WARNING'\n"
            )
        assert (
            b"CORE_DIRECT_FD2" in terminal
            and b"HELPER_DIRECT_FD2" in terminal
            and b"CHILD_FD2" in terminal
        )
        assert b"PY_WARNING" not in terminal
        assert b"Claude: grant" not in terminal and b"Hooks use installed" not in terminal
    finally:
        if slave is not None:
            os.close(slave)
        os.close(master)


def test_print_only_suppresses_warning_and_creates_no_diagnostic_file(
    tmp_path, monkeypatch, capsys
):
    def prepare(*args, **kwargs):
        kwargs["warning"]("ordinary preview")
        return None, SimpleNamespace(
            migration=False, plan=SimpleNamespace(cwd=tmp_path, argv=("native",))
        )

    monkeypatch.setattr(run, "prepare", prepare)
    monkeypatch.setattr(run, "run_with_diagnostics", lambda *args: pytest.fail("preview capture"))
    assert main(["run", "--target", str(tmp_path), "--harness", "claude", "--print"]) == 0
    assert not capsys.readouterr().err
    assert not list(tmp_path.rglob("diagnostics.log"))


def test_core_open_failure_returns_one_before_native(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("GIT_HARNESS_DIR", ".harness")
    monkeypatch.setenv("GIT_HARNESS_FILE", "agent.json")
    target = Target(tmp_path / ".harness/agent.json", tmp_path)
    path = target.runtime_directory / "diagnostics.log"
    path.mkdir(parents=True)
    monkeypatch.setattr(run, "interactive", lambda *args, **kwargs: pytest.fail("Native spawn"))
    assert main(["run", "--target", str(tmp_path), "--harness", "claude", "--verbose"]) == 1
    assert str(path) in capsys.readouterr().err


def test_validated_claude_helper_open_failure_returns_one_before_native(
    tmp_path, monkeypatch, capsys
):
    target = Target(tmp_path / "chosen.json", tmp_path)
    path = target.runtime_directory / "diagnostics.log"
    path.mkdir(parents=True)
    monkeypatch.setenv(launch.REGISTRATION, str(target.path))
    monkeypatch.setattr(launch.supervisor, "supervise", lambda *args: pytest.fail("Native spawn"))
    arguments = [str(target.path), str(tmp_path), str(Path(sys.executable).resolve()), SID, "new"]
    assert launch.main(arguments) == 1
    assert str(path) in capsys.readouterr().err
