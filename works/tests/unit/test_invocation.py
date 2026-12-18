"""Stable direct callbacks and separately guarded private owned invocations."""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import venv
from pathlib import Path

import pytest

from git_harness import __version__
from git_harness.errors import GitHarnessError
from git_harness.invocation import (
    installed_invocation,
    python_interpreter_path,
    same_executable,
    verify_invocation,
)


@pytest.mark.parametrize(
    "name", ["python", "python3", "python3.13", "python.exe", "pythonw.exe", "pypy3", "PYTHON3.EXE"]
)
def test_python_callback_path_recognizes_missing_installations_without_execution(tmp_path, name):
    path = tmp_path / "old installation" / name
    assert not path.exists()
    assert python_interpreter_path(str(path))


@pytest.mark.parametrize(
    "value",
    [None, 3, {}, "", "python", "bin/python", "/bin/echo", "/tmp/python-tool", "/x\0/python"],
)
def test_python_callback_path_refuses_non_python_or_invalid_locations(value):
    assert not python_interpreter_path(value)


def test_optional_executable_identity_remains_strict(workspace):
    current = installed_invocation(module="git_harness")[0]
    alias = workspace.root / "python"
    alias.symlink_to(current)
    other = workspace.executable("other-python", "raise AssertionError('must not execute')")
    assert same_executable(str(alias), current)
    assert not same_executable(str(other), current)
    assert not same_executable("python", current)
    assert not same_executable(str(workspace.root / "absent"), current)
    assert not same_executable(None, current)
    assert not same_executable("/x\0/python", current)

    from git_harness.harnesses.antigravity import configuration

    command = shlex.join((str(alias), "-I", "-B", "-m", configuration.ENTRY, "--completed-turn"))
    assert configuration.managed_arguments(command, current) == ["--completed-turn"]
    assert configuration.managed_arguments(command, str(other)) is None


@pytest.mark.parametrize("harness", ["codex", "claude", "opencode", "pi", "antigravity"])
def test_generated_callback_runs_after_same_location_package_upgrade(workspace, harness):
    """Real direct entry, copied installation, unchanged command across an upgrade."""
    import psutil

    import git_harness
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest

    install = workspace.root / "installed callback with spaces"
    venv.EnvBuilder(with_pip=False, symlinks=os.name != "nt").create(install)
    python = install / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    site = next(install.glob("lib/python*/site-packages"))
    package = site / "git_harness"
    shutil.copytree(
        Path(git_harness.__file__).parent, package, ignore=shutil.ignore_patterns("__pycache__")
    )
    # Reuse the already installed dependency; no package download or owner install.
    (site / "dependencies.pth").write_text(str(Path(psutil.__file__).parent.parent) + "\n")
    metadata = site / "git_harness-compat.dist-info"
    metadata.mkdir()
    (metadata / "METADATA").write_text("Name: git-harness\nVersion: 1.0.3\n")
    executable = (str(python), "-I", "-B", "-m", "git_harness")
    request = ConfigureRequest(workspace.work, workspace.work, workspace.environment, executable)
    HARNESSES[harness].configure(request)
    payload = b"{}"
    # No actual Claude Native parent/PID publication exists in this installation
    # fixture. Both releases must reach the same identity error, not version admission.
    expected = {"codex": 5, "claude": 1, "opencode": 0, "pi": 1, "antigravity": 0}[harness]
    if harness in {"codex", "claude"}:
        path = workspace.work / (
            ".codex/hooks.json" if harness == "codex" else ".claude/settings.json"
        )
        command = json.loads(path.read_text())["hooks"]["SessionStart"][-1]["hooks"][0]["command"]
        argv = shlex.split(command)[1:]  # Native shell's exec preserves this same argv.
        if harness == "claude":
            payload = json.dumps(
                {
                    "hook_event_name": "SessionStart",
                    "session_id": "10000000-0000-4000-8000-000000000000",
                    "cwd": str(workspace.work),
                }
            ).encode()
    elif harness == "antigravity":
        path = workspace.work / ".agents/git-harness-antigravity-settings.json"
        argv = shlex.split(json.loads(path.read_text())["statusLine"]["command"])[1:]
    else:
        path = workspace.work / (
            ".pi/extensions/git-harness.ts"
            if harness == "pi"
            else ".opencode/plugins/git-harness/tui.ts"
        )
        name = "helper" if harness == "pi" else "prepare"
        match = re.search(r"const " + name + r": [^=]+ = (\[[^\n]+\])", path.read_text())
        assert match
        argv = json.loads(match[1]) + (["prepare"] if harness == "pi" else [])
    assert argv[:4] == [str(python), "-I", "-B", "-m"]
    assert "-c" not in argv and all("\n" not in arg for arg in argv)
    frozen = path.read_bytes()
    before = []
    for upgraded in (False, True):
        if upgraded:
            version = package / "__init__.py"
            value = re.sub(
                r'__version__\s*=\s*"[^"]+"',
                '__version__ = "future-compatible-release"',
                version.read_text(),
            )
            version.write_text(value)
            (package / "invocation.py").write_text(
                (package / "invocation.py").read_text() + "\n# compatible installation update\n"
            )
            (metadata / "METADATA").write_text(
                "Name: git-harness\nVersion: future-compatible-release\n"
            )
        audit = subprocess.run(
            [
                str(python),
                "-I",
                "-B",
                "-c",
                "import git_harness; print(git_harness.__file__); print(git_harness.__version__)",
            ],
            capture_output=True,
            text=True,
            env=workspace.environment,
            cwd=workspace.work,
        )
        assert audit.returncode == 0 and not audit.stderr
        assert Path(audit.stdout.splitlines()[0]).resolve() == package / "__init__.py"
        assert ("future-compatible-release" in audit.stdout) is upgraded
        result = subprocess.run(
            argv, input=payload, cwd=workspace.work, env=workspace.environment, capture_output=True
        )
        assert result.returncode == expected, result.stderr
        assert b"installation_changed" not in result.stderr and b"Traceback" not in result.stderr
        if harness == "claude":
            assert result.stderr == (
                b"git-harness: Claude lifecycle hook input or native identity is unverified\n"
            )
        before.append((result.returncode, result.stdout))
        assert path.read_bytes() == frozen
    assert before[0] == before[1]
    # Codex/Claude/Pi exercise real essential-data refusal; positive Native context
    # remains independently required. OpenCode/Antigravity perform their supported
    # prepare/delegation operation without Native execution.
    assert not (workspace.work / ".harness/agent.json").exists()


@pytest.mark.parametrize(
    "case", ["codex", "claude", "claude-mcp", "antigravity-stop", "antigravity-status"]
)
@pytest.mark.parametrize("program", ["echo", "non-python", "relative-python", "custom"])
def test_selective_config_matches_only_absolute_python_callback_signature(
    workspace, monkeypatch, case, program
):
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest

    if program == "echo":
        executable = "/bin/echo"
    elif program == "relative-python":
        executable = "bin/python"
    else:
        executable = str(
            workspace.executable(
                "python" if program == "custom" else "python-tool",
                "raise AssertionError('must not execute')",
            )
        )
    # TASK-060 supersedes TASK-052's same-file ownership expectation for this
    # exact Python-shaped direct callback. No candidate execution is permitted.
    relocated = program == "custom"
    harness = case.split("-")[0]
    module = {
        "codex": "git_harness.harnesses.codex.registration",
        "claude": "git_harness.harnesses.claude.hooks",
        "claude-mcp": "git_harness.harnesses.claude.channel_server",
        "antigravity-stop": "git_harness.harnesses.antigravity.registration",
        "antigravity-status": "git_harness.harnesses.antigravity.registration",
    }[case]
    args = ["-I", "-B", "-m", module]
    if case == "antigravity-stop":
        args += ["--completed-turn"]
    elif case == "antigravity-status":
        args += ["--delegate", "fixture-original"]
    command = shlex.join([executable, *args])
    entry = {"type": "command", "command": command, "timeout": 3}
    if case == "claude-mcp":
        file = workspace.work / ".mcp.json"
        original = {
            "mcpServers": {"git-harness": {"type": "stdio", "command": executable, "args": args}},
            "unrelated": "keep",
        }
    elif case == "antigravity-stop":
        file = workspace.work / ".agents/hooks.json"
        original = {"git-harness": {"Stop": [entry]}, "unrelated": "keep"}
    elif case == "antigravity-status":
        file = workspace.work / ".agents/git-harness-antigravity-settings.json"
        original = {
            "statusLine": {
                "type": "command",
                "command": command,
                "enabled": True,
                "keep": "literal",
            },
            "unrelated": "keep",
        }
    else:
        file = workspace.work / (
            ".codex/hooks.json" if harness == "codex" else ".claude/settings.json"
        )
        original = {
            "hooks": {"SessionStart": [{"matcher": "keep", "hooks": [entry]}]},
            "unrelated": "keep",
        }
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(original))
    before = tree(workspace.work)
    monkeypatch.setattr(
        subprocess, "Popen", lambda *args, **kwargs: pytest.fail("candidate execution")
    )
    request = ConfigureRequest(
        workspace.work,
        workspace.work,
        workspace.environment,
        installed_invocation(module="git_harness"),
    )
    if case == "claude-mcp" and not relocated:
        with pytest.raises(GitHarnessError, match="user-owned"):
            HARNESSES[harness].configure(request)
        assert tree(workspace.work) == before
        return
    HARNESSES[harness].configure(request)
    result = json.loads(file.read_text())
    assert result["unrelated"] == "keep"
    expected = ["exec", *request.executable[:4], module]
    if case == "claude-mcp":
        assert result["mcpServers"]["git-harness"] == {
            "type": "stdio",
            "command": request.executable[0],
            "args": args,
        }
    elif case == "antigravity-status":
        status = result["statusLine"]
        delegate = "fixture-original" if relocated else command
        assert shlex.split(status["command"]) == [*expected, "--delegate", delegate]
        assert status["keep"] == "literal" and status["enabled"] is True
    elif case == "antigravity-stop":
        stop = result["git-harness"]["Stop"]
        if relocated:
            assert len(stop) == 1
            assert shlex.split(stop[0]["command"]) == [*expected, "--completed-turn"]
        else:
            assert stop[0] == entry and len(stop) == 2
    else:
        groups = result["hooks"]["SessionStart"]
        assert len(groups) == 2
        if relocated:
            assert groups[0] == {"matcher": "keep", "hooks": []}
            assert shlex.split(groups[1]["hooks"][0]["command"]) == expected
        else:
            assert groups[0] == original["hooks"]["SessionStart"][0]
    after = tree(workspace.work)
    HARNESSES[harness].configure(request)
    assert tree(workspace.work) == after


@pytest.mark.parametrize("harness", ["codex", "claude", "antigravity"])
def test_legitimate_interpreter_alias_can_be_reconfigured_without_duplicate_callbacks(
    workspace, harness
):
    from dataclasses import replace

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest

    alias = workspace.root / "old installed location" / "python"
    alias.parent.mkdir()
    alias.symlink_to(sys.executable)
    current = installed_invocation(module="git_harness")
    request = ConfigureRequest(
        workspace.work, workspace.work, workspace.environment, (str(alias), *current[1:])
    )
    HARNESSES[harness].configure(request)
    assert any(
        str(alias).encode() in value[2] for value in tree(workspace.work).values() if not value[0]
    )
    request = replace(request, executable=current)
    HARNESSES[harness].configure(request)
    after = tree(workspace.work)
    assert all(str(alias).encode() not in value[2] for value in after.values() if not value[0])
    HARNESSES[harness].configure(request)
    assert tree(workspace.work) == after


pytestmark = pytest.mark.unit


def tree(root):
    return {
        p.relative_to(root): (
            p.is_dir(),
            p.stat().st_mtime_ns,
            p.read_bytes() if p.is_file() else None,
        )
        for p in root.rglob("*")
    }


def test_current_direct_module_dispatches_prime_without_writes(workspace):
    invocation = installed_invocation()
    assert invocation[0] == str(Path(sys.executable).absolute())
    assert invocation[1:] == ("-I", "-B", "-m", "git_harness")
    before = tree(workspace.root)
    verify_invocation(invocation, workspace.work)
    result = subprocess.run(
        (*invocation, "prime"), cwd=workspace.work, capture_output=True, text=True
    )
    assert result.returncode == 0 and "# Git Harness" in result.stdout and not result.stderr
    assert len(result.stdout.split()) <= 200 and tree(workspace.root) == before


@pytest.mark.parametrize("arguments", [("-c", "not executed"), ("-m", "other"), ()])
def test_configuration_rejects_other_module_shape_before_execution(
    workspace, monkeypatch, arguments
):
    monkeypatch.setattr(
        subprocess, "run", lambda *args, **kwargs: pytest.fail("invalid entry executed")
    )
    with pytest.raises(GitHarnessError, match="module invocation is required"):
        verify_invocation((sys.executable, *arguments), workspace.work)


def test_isolated_entry_ignores_shadow_module_in_cwd_and_pythonpath(workspace, monkeypatch):
    shadow = workspace.work / "git_harness"
    shadow.mkdir()
    sentinel = workspace.work / "shadow-ran"
    (shadow / "__init__.py").write_text(
        "from pathlib import Path\n"
        f"Path({str(sentinel)!r}).write_text('bad')\n"
        "raise RuntimeError('shadow')"
    )
    invocation = installed_invocation()
    environment = dict(os.environ, PYTHONPATH=str(workspace.work))
    result = subprocess.run(
        (*invocation, "--version"),
        cwd=workspace.work,
        env=environment,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0 and result.stdout.strip() == f"git-harness {__version__}"
    assert not result.stderr and not sentinel.exists()


def test_missing_distribution_fails_before_dispatch_in_clean_environment(workspace):
    fresh = workspace.root / "no-package"
    venv.EnvBuilder(with_pip=False, symlinks=os.name != "nt").create(fresh)
    smoke = subprocess.run(
        (
            str(fresh / ("Scripts/python.exe" if os.name == "nt" else "bin/python")),
            "-I",
            "-c",
            "import sys; print(sys.prefix)",
        ),
        cwd=workspace.work,
        capture_output=True,
        text=True,
    )
    assert smoke.returncode == 0 and not smoke.stderr
    assert Path(smoke.stdout.strip()) == fresh
    invocation = list(installed_invocation())
    invocation[0] = str(fresh / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    before = tree(workspace.work)
    result = subprocess.run(
        (
            *invocation,
            "init",
            "--harness",
            "codex",
            "--session",
            "missing",
            "--target",
            str(workspace.work / "would-write.json"),
            "--no-tmux",
        ),
        cwd=workspace.work,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0 and "No module named git_harness" in result.stderr
    assert not result.stdout and tree(workspace.work) == before


def test_missing_or_nonexecutable_python_is_reported(monkeypatch, tmp_path):
    for path in (tmp_path / "missing", tmp_path / "not-executable"):
        if path.name == "not-executable":
            path.write_text("not executable")
            path.chmod(0o600)
        monkeypatch.setattr(sys, "executable", str(path))
        with pytest.raises(GitHarnessError) as error:
            installed_invocation()
        assert error.value.exit_code == 3


@pytest.mark.parametrize("mode,code", [("error", 3), ("timeout", 3), ("wrong", 4), ("stderr", 4)])
def test_configuration_smoke_failure_has_fixed_diagnostic(monkeypatch, workspace, mode, code):
    invocation = installed_invocation()

    def run(*_, **kwargs):
        assert kwargs["timeout"] == 15
        if mode == "error":
            raise OSError("sensitive error")
        if mode == "timeout":
            raise subprocess.TimeoutExpired("sensitive command", 15)
        return subprocess.CompletedProcess(
            (),
            0,
            "wrong" if mode == "wrong" else "# Git Harness\n",
            "sensitive stderr" if mode == "stderr" else "",
        )

    monkeypatch.setattr("git_harness.invocation.subprocess.run", run)
    with pytest.raises(GitHarnessError) as error:
        verify_invocation(invocation, workspace.work)
    assert error.value.exit_code == code and "sensitive" not in str(error.value)
