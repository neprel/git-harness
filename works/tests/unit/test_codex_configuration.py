"""Selective native hook edits and real isolated installed helper guard."""

import json
import subprocess
from dataclasses import replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.codex.configuration import hook_edit
from git_harness.invocation import installed_invocation

pytestmark = pytest.mark.unit


def request(workspace):
    return ConfigureRequest(
        workspace.work,
        workspace.work,
        workspace.environment,
        installed_invocation(module="git_harness"),
    )


def test_selective_merge_preserves_user_commands_groups_events_settings_and_mode(workspace):
    req = request(workspace)
    path = workspace.work / ".codex/hooks.json"
    path.parent.mkdir()
    user = {"matcher": "resume", "hooks": [{"type": "command", "command": "user-hook"}]}
    original = {
        "setting": {"keep": True},
        "hooks": {"SessionStart": [user], "OtherEvent": [{"leave": "unchanged"}]},
    }
    path.write_text(json.dumps(original))
    path.chmod(0o640)
    edit = hook_edit(req)
    assert json.loads(path.read_text()) == original
    edit.apply()
    merged = json.loads(path.read_text())
    assert merged["setting"] == original["setting"]
    assert merged["hooks"]["SessionStart"][0] == user
    assert merged["hooks"]["OtherEvent"] == original["hooks"]["OtherEvent"]
    assert path.stat().st_mode & 0o777 == 0o640
    assert hook_edit(req).action == "unchanged"
    assert not (workspace.work / ".codex/config.toml").exists()
    # Even if a user has combined our command with theirs, retain their group.
    managed = merged["hooks"]["SessionStart"].pop()
    merged["hooks"]["SessionStart"][0]["hooks"].extend(managed["hooks"])
    path.write_text(json.dumps(merged))
    hook_edit(req).apply()
    result = json.loads(path.read_text())
    assert result["hooks"]["SessionStart"][0] == user
    assert len(result["hooks"]["SessionStart"]) == 2


def test_owned_command_removal_preserves_other_group_settings(workspace):
    req = request(workspace)
    edit = hook_edit(req)
    data = json.loads(edit.after)
    data["hooks"]["SessionStart"][0]["matcher"] = "startup"
    edit.path.parent.mkdir()
    edit.path.write_text(json.dumps(data))
    hook_edit(req).apply()
    result = json.loads(edit.path.read_text())
    assert result["hooks"]["SessionStart"][0] == {"matcher": "startup", "hooks": []}
    assert hook_edit(req).action == "unchanged"


@pytest.mark.parametrize(
    "data",
    [
        [],
        {"hooks": []},
        {"hooks": {"SessionStart": {}}},
        {"hooks": {"SessionEnd": [None]}},
        {"hooks": {"SessionStart": [{"hooks": {}}]}},
    ],
)
def test_malformed_user_configuration_is_preserved(workspace, data):
    req = request(workspace)
    path = workspace.work / ".codex/hooks.json"
    path.parent.mkdir()
    before = json.dumps(data)
    path.write_text(before)
    with pytest.raises(GitHarnessError):
        hook_edit(req)
    assert path.read_text() == before


def test_unverified_invocation_is_refused(workspace):
    with pytest.raises(GitHarnessError):
        hook_edit(replace(request(workspace), executable=("git-harness",)))


@pytest.mark.parametrize("event", ["SessionStart", "SessionEnd"])
def test_real_cold_installed_hook_quoting_and_direct_refusal(workspace, event):
    req = request(workspace)
    data = json.loads(hook_edit(req).after)
    for hook_event, expected in (("SessionStart", 15), ("SessionEnd", 3)):
        timeout = data["hooks"][hook_event][0]["hooks"][0]["timeout"]
        assert type(timeout) is int and timeout == expected
    command = data["hooks"][event][0]["hooks"][0]["command"]
    result = subprocess.run(
        ["/bin/sh", "-c", command],
        input=json.dumps({"hook_event_name": event}).encode(),
        cwd=workspace.work,
        capture_output=True,
        env=workspace.environment,
    )
    assert result.returncode == 5, result.stderr
    assert result.stdout == b""
    if event == "SessionEnd":
        assert b"history sync refused" in result.stderr
        assert b"trigger stop refused" in result.stderr
    else:
        assert b"hook registration refused" in result.stderr
    assert not (workspace.work / ".harness").exists()


@pytest.mark.parametrize("event", [[], {}, None, 0, True, "UnknownEvent"])
def test_actual_direct_entry_refuses_malformed_event_types_without_traceback_or_state(
    workspace, event
):
    data = json.loads(hook_edit(request(workspace)).after)
    command = data["hooks"]["SessionStart"][0]["hooks"][0]["command"]
    before = {
        p.relative_to(workspace.root): p.read_bytes()
        for p in workspace.root.rglob("*")
        if p.is_file()
    }
    result = subprocess.run(
        ["/bin/sh", "-c", command],
        input=json.dumps({"hook_event_name": event, "secret": "PRIVATE_SYNTHETIC_VALUE"}).encode(),
        cwd=workspace.work,
        capture_output=True,
        env=workspace.environment,
    )
    assert result.returncode == 5 and not result.stdout
    assert b"hook_event_name" in result.stderr and b"registration refused" in result.stderr
    assert b"Traceback" not in result.stderr and b"PRIVATE_SYNTHETIC_VALUE" not in result.stderr
    assert {
        p.relative_to(workspace.root): p.read_bytes()
        for p in workspace.root.rglob("*")
        if p.is_file()
    } == before


def test_hook_configuration_is_independent_of_package_version_origin_and_digest(
    workspace, monkeypatch
):
    from git_harness import invocation

    req = request(workspace)
    before = hook_edit(req).after
    monkeypatch.setattr(invocation, "__version__", "future-compatible-release")
    monkeypatch.setattr(invocation, "__file__", "/different/installation/invocation.py")
    monkeypatch.setattr(
        invocation.hashlib, "sha256", lambda *args: pytest.fail("callback package fingerprint")
    )
    assert hook_edit(request(workspace)).after == before
