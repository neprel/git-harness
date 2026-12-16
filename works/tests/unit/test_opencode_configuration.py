"""Installed helper resolution and selective project resources, no native client."""

import json
import subprocess

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ConfigureRequest, ProbeRequest
from git_harness.harnesses.opencode.adapter import Adapter
from git_harness.harnesses.opencode.configuration import SIGNATURE, helper_invocation
from git_harness.invocation import installed_invocation
from git_harness.session import NativeSession


def snapshot(directory):
    return {
        str(p.relative_to(directory)): (p.read_bytes(), p.stat().st_mtime_ns)
        for p in directory.rglob("*")
        if p.is_file()
    }


def test_project_resources_dry_run_repeat_preserve_and_conflict(workspace):
    adapter = Adapter()
    request = ConfigureRequest(
        workspace.work,
        workspace.work,
        workspace.environment,
        installed_invocation(module="git_harness"),
        True,
    )
    result = adapter.configure(request)
    assert len(result.changes) == 2 and all(change.action == "create" for change in result.changes)
    assert list(workspace.work.iterdir()) == []
    from dataclasses import replace

    request = replace(request, dry_run=False)
    adapter.configure(request)
    directory = workspace.work / ".opencode/plugins/git-harness"
    assert (directory / "tui.ts").read_bytes().startswith(SIGNATURE)
    assert (directory / "registration.ts").read_bytes().startswith(SIGNATURE)
    assert "__GIT_HARNESS_" not in (directory / "tui.ts").read_text()
    unrelated = workspace.work / ".opencode/cli.json"
    unrelated.write_text('{"plugins":["user-plugin"],"other":true}\n')
    before = snapshot(workspace.work)
    assert all(change.action == "unchanged" for change in adapter.configure(request).changes)
    assert snapshot(workspace.work) == before
    (directory / "tui.ts").write_text("// user file\n")
    before = snapshot(workspace.work)
    with pytest.raises(GitHarnessError, match="user-owned"):
        adapter.configure(request)
    assert snapshot(workspace.work) == before


def test_native_startup_resolver_uses_own_environment_and_creates_nothing(workspace):
    invocation = installed_invocation(module="git_harness")
    command = helper_invocation(invocation, "prepare")
    environment = {
        **workspace.environment,
        "GIT_HARNESS_DIR": "state",
        "GIT_HARNESS_FILE": "record",
    }
    completed = subprocess.run(
        command, cwd=workspace.work, env=environment, capture_output=True, text=True
    )
    assert completed.returncode == 0 and not completed.stderr, completed.stderr
    assert json.loads(completed.stdout) == {
        "target": str(workspace.work / "state/record"),
        "launch_directory": str(workspace.work),
    }
    assert list(workspace.work.iterdir()) == []
    with pytest.raises(GitHarnessError):
        helper_invocation(("git-harness",), "main")
    with pytest.raises(GitHarnessError):
        helper_invocation(invocation, "unrecognized")
    environment["GIT_HARNESS_DIR"] = "../outside"
    completed = subprocess.run(
        command, cwd=workspace.work, env=environment, capture_output=True, text=True
    )
    assert completed.returncode != 0 and not completed.stdout
    assert list(workspace.work.iterdir()) == []


def test_public_probe_without_enrollment_is_unknown_and_does_not_launch(tmp_path):
    result = Adapter().probe(ProbeRequest(NativeSession("opencode", "unverified", tmp_path), 1))
    assert result.available is None and result.status.value == "unknown"


def test_manual_native_id_does_not_replace_the_owned_registration_channel(workspace, monkeypatch):
    from dataclasses import replace

    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES

    adapter = HARNESSES["opencode"]
    monkeypatch.setattr(
        adapter, "capabilities", replace(adapter.capabilities, activation_ownership=True)
    )
    assert (
        main(
            [
                "init",
                "--harness",
                "opencode",
                "--session",
                "ses_manual",
                "--target",
                "new.json",
                "--no-tmux",
            ]
        )
        == 4
    )
    assert not (workspace.work / "new.json").exists()
