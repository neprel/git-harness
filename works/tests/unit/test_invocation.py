"""Guarded hooks bind installed code/version without loading cwd/PYTHONPATH code."""

import os
import subprocess
import sys
import venv
from pathlib import Path

import pytest

from git_harness import __version__
from git_harness.errors import GitHarnessError
from git_harness.invocation import installed_invocation, verify_invocation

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


def test_current_installed_guard_dispatches_prime_without_writes(workspace):
    invocation = installed_invocation()
    assert invocation[0] == str(Path(sys.executable).absolute())
    assert invocation[1:4] == ("-I", "-B", "-c")
    before = tree(workspace.root)
    verify_invocation(invocation, workspace.work)
    result = subprocess.run(
        (*invocation, "prime"), cwd=workspace.work, capture_output=True, text=True, timeout=15
    )
    assert result.returncode == 0 and "# Git Harness" in result.stdout and not result.stderr
    assert len(result.stdout.split()) <= 200 and tree(workspace.root) == before


@pytest.mark.parametrize("change", ["version", "origin", "code"])
def test_guard_mismatch_refuses_before_initialization_side_effects(workspace, change):
    invocation = list(installed_invocation())
    index = {"version": 5, "origin": 6, "code": 7}[change]
    invocation[index] = {
        "version": "0.0.0",
        "origin": str(workspace.root / "wrong.py"),
        "code": "0" * 64,
    }[change]
    before = tree(workspace.root)
    result = subprocess.run(
        (
            *invocation,
            "init",
            "--harness",
            "codex",
            "--session",
            "guard-test",
            "--target",
            str(workspace.work / "would-write.json"),
            "--no-tmux",
        ),
        cwd=workspace.work,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 4 and result.stdout == ""
    assert "installation_changed" in result.stderr and tree(workspace.root) == before


def test_guard_ignores_shadow_module_in_cwd_and_pythonpath(workspace, monkeypatch):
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
        timeout=15,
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
        timeout=15,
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
        timeout=15,
    )
    assert result.returncode == 4 and "installation_changed" in result.stderr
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
            "wrong" if mode == "wrong" else f"git-harness {__version__}",
            "sensitive stderr" if mode == "stderr" else "",
        )

    monkeypatch.setattr("git_harness.invocation.subprocess.run", run)
    with pytest.raises(GitHarnessError) as error:
        verify_invocation(invocation, workspace.work)
    assert error.value.exit_code == code and "sensitive" not in str(error.value)
