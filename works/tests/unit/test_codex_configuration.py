"""Selective native hook edits and real isolated installed helper guard."""

import json
import shlex
import subprocess
from dataclasses import replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.codex.configuration import configure, hook_edit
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


def test_reconfigure_after_interpreter_relocation_preserves_users_and_noop(workspace):
    req = request(workspace)
    previous = workspace.root / "previous installation" / "python"
    previous.parent.mkdir()
    previous.symlink_to(req.executable[0])
    older = replace(req, executable=(str(previous), *req.executable[1:]))
    configure(older)
    path = workspace.work / ".codex/hooks.json"
    value = json.loads(path.read_text())
    user = {"type": "command", "command": "echo user-owned"}
    value["user_setting"] = "keep"
    value["hooks"]["SessionStart"][0].update(matcher="startup", extra="keep")
    value["hooks"]["SessionStart"][0]["hooks"].append(user)
    path.write_text(json.dumps(value))
    path.chmod(0o640)
    previous.unlink()

    before = path.read_bytes(), path.stat().st_mtime_ns
    configure(replace(req, dry_run=True))
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before

    configure(req)
    current = json.loads(path.read_text())
    assert current["user_setting"] == "keep"
    assert current["hooks"]["SessionStart"][0] == {
        "matcher": "startup",
        "extra": "keep",
        "hooks": [user],
    }
    for event in ("SessionStart", "SessionEnd"):
        managed = current["hooks"][event][-1]["hooks"]
        assert len(managed) == 1
        assert shlex.split(managed[0]["command"]) == [
            "exec",
            *req.executable[:4],
            "git_harness.harnesses.codex.registration",
        ]
        assert len(current["hooks"][event]) == (2 if event == "SessionStart" else 1)
    assert path.stat().st_mode & 0o777 == 0o640
    before = path.read_bytes(), path.stat().st_mtime_ns
    assert configure(req).changes[0].action == "unchanged"
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before


@pytest.mark.parametrize("variant", ["wrapped", "extra", "other-module", "inline"])
def test_relocated_lookalike_user_commands_are_preserved(workspace, variant):
    argv = [
        "/previous installation/python",
        "-I",
        "-B",
        "-m",
        "git_harness.harnesses.codex.registration",
    ]
    if variant == "wrapped":
        argv.insert(0, "echo")
    elif variant == "extra":
        argv.append("--user-option")
    elif variant == "other-module":
        argv[-1] += ".user"
    else:
        argv[-2:] = ["-c", "print('git_harness.harnesses.codex.registration')"]
    user = {"matcher": "keep", "hooks": [{"type": "command", "command": shlex.join(argv)}]}
    path = workspace.work / ".codex/hooks.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"hooks": {"SessionStart": [user]}}))
    configure(request(workspace))
    assert json.loads(path.read_text())["hooks"]["SessionStart"][0] == user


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
    monkeypatch.setattr("git_harness.__version__", "future-compatible-release")
    monkeypatch.setattr(invocation, "__file__", "/different/installation/invocation.py")
    assert hook_edit(request(workspace)).after == before
