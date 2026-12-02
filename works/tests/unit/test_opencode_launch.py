"""Canonical launch-file selection is separate from cwd and ownership proof."""

import json
import subprocess
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import LaunchRequest, clean_environment
from git_harness.harnesses.opencode.adapter import Adapter
from git_harness.harnesses.opencode.configuration import helper_invocation
from git_harness.harnesses.opencode.launch import REGISTRATION, plan
from git_harness.invocation import installed_invocation


@pytest.mark.parametrize("name", ["one.json", "two.json", "state/record", ".harness/agent.json"])
def test_exact_file_handoff_without_completion_or_parent_mutation(workspace, name):
    selected = workspace.work / name
    environment = {
        **workspace.environment,
        "GIT_HARNESS_DIR": "state",
        "GIT_HARNESS_FILE": "record",
        REGISTRATION: "/inherited/conflicting.json",
    }
    before = dict(environment)
    cleaned = clean_environment({"opencode": Adapter()}, environment)
    assert REGISTRATION not in cleaned
    prepared = plan(LaunchRequest(workspace.work, selected, cleaned))
    assert prepared.argv == ("opencode",) and prepared.cwd == workspace.work
    assert prepared.environment[REGISTRATION] == str(selected)
    completed = subprocess.run(
        helper_invocation(installed_invocation(), "prepare"),
        cwd=workspace.work,
        env=prepared.environment,
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert completed.returncode == 0, completed.stderr
    assert json.loads(completed.stdout) == {
        "target": str(selected),
        "launch_directory": str(workspace.work),
    }
    assert list(workspace.work.iterdir()) == []
    assert environment == before and REGISTRATION not in cleaned


@pytest.mark.parametrize("value", ["", "relative.json", "/tmp/../target.json"])
def test_invalid_selection_does_not_fall_back_to_native_defaults(workspace, value):
    environment = {**workspace.environment, REGISTRATION: value}
    completed = subprocess.run(
        helper_invocation(installed_invocation(), "prepare"),
        cwd=workspace.work,
        env=environment,
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert completed.returncode != 0 and not completed.stdout
    assert list(workspace.work.iterdir()) == []


def test_resume_argument_and_directory_selection_refusal(workspace):
    selected = workspace.work / "session.json"
    prepared = plan(LaunchRequest(workspace.work, selected, {}, "ses_saved"))
    assert prepared.argv == ("opencode", "--session", "ses_saved")
    with pytest.raises(ValueError):
        plan(LaunchRequest(workspace.work, workspace.work, {}))


def test_public_supported_launch_uses_exact_file(workspace, monkeypatch):
    from git_harness.harnesses.base import Unsupported
    from git_harness.harnesses.opencode import adapter

    request = LaunchRequest(workspace.work, workspace.work / "one.json", {})
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="linux"))
    assert Adapter().launch(request) == plan(request)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(adapter.platform, "machine", lambda: "x86_64")
    assert Adapter().launch(request) == plan(request)
    monkeypatch.setattr(adapter.platform, "machine", lambda: "arm64")
    assert isinstance(Adapter().launch(request), Unsupported)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="win32"))
    assert isinstance(Adapter().launch(request), Unsupported)
