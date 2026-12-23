"""Selective Python hook generation and installed no-authority callback protocol."""

import json
import shlex
import subprocess
from dataclasses import replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.claude import configuration, hooks
from git_harness.harnesses.claude.adapter import Adapter
from git_harness.invocation import installed_invocation

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


def request(workspace):
    return ConfigureRequest(
        workspace.work,
        workspace.work,
        workspace.environment,
        installed_invocation(module="git_harness"),
    )


@pytest.mark.parametrize("imported", [False, True])
def test_lifecycle_fixture_excludes_general_tools_without_granting_consent(workspace, imported):
    req = request(workspace)
    settings = workspace.work / ".claude/settings.json"
    settings.parent.mkdir()
    disabled = (
        ["git-harness", "git-harness-tools"]
        if imported
        else ["unrelated-server", "git-harness-tools"]
    )
    initial = {"disabledMcpjsonServers": disabled}
    if not imported:
        initial["enabledMcpjsonServers"] = ["git-harness"]
    settings.write_text(json.dumps(initial))
    configuration.configure(req)
    configured = json.loads(settings.read_text())
    assert {key: configured[key] for key in initial} == initial
    assert "enableAllProjectMcpServers" not in configured
    servers = json.loads((workspace.work / ".mcp.json").read_text())["mcpServers"]
    assert set(servers) == {"git-harness", "git-harness-tools"}
    assert set(servers) <= set(disabled) | set(initial.get("enabledMcpjsonServers", []))


def test_private_owned_hooks_preserve_user_settings_without_mcp(workspace):
    from tests.native.claude.capsule import configure_owned_hooks

    path = workspace.work / ".claude/settings.json"
    path.parent.mkdir()
    user = {"type": "command", "command": "/usr/bin/true"}
    path.write_text(
        json.dumps(
            {
                "env": {"KEEP": "literal"},
                "hooks": {"SessionStart": [{"hooks": [user]}]},
                "disabledMcpjsonServers": ["git-harness"],
            }
        )
    )
    configure_owned_hooks(request(workspace))
    data = json.loads(path.read_text())
    assert data["env"] == {"KEEP": "literal"}
    assert data["disabledMcpjsonServers"] == ["git-harness"]
    assert data["hooks"]["SessionStart"][0]["hooks"] == [user]
    for event in ("SessionStart", "SessionEnd"):
        assert shlex.split(data["hooks"][event][-1]["hooks"][0]["command"])[-1] == (
            configuration.ENTRY
        )
    assert not (workspace.work / ".mcp.json").exists()


@pytest.mark.parametrize("kind", ["file", "symlink", "dangling"])
def test_private_owned_hooks_refuse_existing_mcp_before_mutation(workspace, kind):
    from tests.native.claude.capsule import configure_owned_hooks

    path = workspace.work / ".mcp.json"
    other = workspace.work / "keep.json"
    other.write_bytes(b'{"user":"keep"}')
    if kind == "file":
        path.write_bytes(other.read_bytes())
    else:
        path.symlink_to(other if kind == "symlink" else workspace.work / "absent")
    with pytest.raises(AssertionError):
        configure_owned_hooks(request(workspace))
    assert other.read_bytes() == b'{"user":"keep"}'
    assert not (workspace.work / ".claude/settings.json").exists()
    assert path.is_symlink() if kind != "file" else path.read_bytes() == other.read_bytes()


def test_selective_merge_idempotence_and_managed_upgrade(workspace):
    req = request(workspace)
    path = workspace.work / ".claude/settings.json"
    path.parent.mkdir()
    user = {"type": "command", "command": "user-owned-command"}
    previous = workspace.root / "previous installation" / "python"
    previous.parent.mkdir()
    previous.symlink_to(req.executable[0])
    old = {
        "type": "command",
        "command": shlex.join((str(previous), "-I", "-B", "-m", configuration.ENTRY)),
    }
    original = {
        "model": "user-choice",
        "hooks": {"Other": [1], "SessionStart": [{"matcher": "startup", "hooks": [old, user]}]},
    }
    path.write_text(json.dumps(original))
    Adapter().configure(req)
    data = json.loads(path.read_text())
    assert data["model"] == "user-choice" and data["hooks"]["Other"] == [1]
    assert data["hooks"]["SessionStart"][0] == {"matcher": "startup", "hooks": [user]}
    assert len(data["hooks"]["SessionStart"]) == 2
    before = path.read_bytes(), path.stat().st_mtime_ns
    Adapter().configure(req)
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    assert "direct native" in " ".join(Adapter().configure(req).warnings).lower()


def test_hook_reconfigure_after_interpreter_relocation_preserves_users(workspace):
    req = request(workspace)
    previous = workspace.root / "previous installation" / "python"
    previous.parent.mkdir()
    previous.symlink_to(req.executable[0])
    older = replace(req, executable=(str(previous), *req.executable[1:]))
    configuration.hook_edit(older).apply()
    path = workspace.work / ".claude/settings.json"
    value = json.loads(path.read_text())
    user = {"type": "command", "command": "echo user-owned"}
    value["model"] = "keep-model"
    value["hooks"]["SessionStart"][0]["matcher"] = "startup"
    value["hooks"]["SessionStart"][0]["hooks"].append(user)
    path.write_text(json.dumps(value))
    previous.unlink()

    configuration.hook_edit(req).apply()
    current = json.loads(path.read_text())
    assert current["model"] == "keep-model"
    assert current["hooks"]["SessionStart"][0] == {"matcher": "startup", "hooks": [user]}
    for event in ("SessionStart", "SessionEnd"):
        managed = current["hooks"][event][-1]["hooks"]
        assert len(managed) == 1
        assert shlex.split(managed[0]["command"]) == [
            "exec",
            *req.executable[:4],
            configuration.ENTRY,
        ]
        assert len(current["hooks"][event]) == (2 if event == "SessionStart" else 1)
    assert configuration.hook_edit(req).action == "unchanged"


@pytest.mark.parametrize("variant", ["wrapped", "extra", "other-module", "inline"])
def test_relocated_lookalike_user_commands_are_preserved(workspace, variant):
    argv = ["/previous installation/python", "-I", "-B", "-m", configuration.ENTRY]
    if variant == "wrapped":
        argv.insert(0, "echo")
    elif variant == "extra":
        argv.append("--user-option")
    elif variant == "other-module":
        argv[-1] += ".user"
    else:
        argv[-2:] = ["-c", "print('git_harness.harnesses.claude.hooks')"]
    user = {"matcher": "keep", "hooks": [{"type": "command", "command": shlex.join(argv)}]}
    path = workspace.work / ".claude/settings.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"hooks": {"SessionStart": [user]}}))
    Adapter().configure(request(workspace))
    assert json.loads(path.read_text())["hooks"]["SessionStart"][0] == user


def test_mcp_reconfigure_after_interpreter_relocation_is_atomic_and_idempotent(workspace):
    req = request(workspace)
    previous = workspace.root / "previous installation" / "python"
    previous.parent.mkdir()
    previous.symlink_to(req.executable[0])
    older = replace(req, executable=(str(previous), *req.executable[1:]))
    Adapter().configure(older)
    path = workspace.work / ".mcp.json"
    hooks = workspace.work / ".claude/settings.json"
    value = json.loads(path.read_text())
    keep = {"command": "user-tool", "args": ["literal"]}
    value["mcpServers"]["keep"] = keep
    value["other"] = "keep"
    path.write_text(json.dumps(value))
    previous.unlink()

    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (path, hooks)}
    Adapter().configure(replace(req, dry_run=True))
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before} == before
    Adapter().configure(req)
    current = json.loads(path.read_text())
    assert current["mcpServers"]["keep"] == keep and current["other"] == "keep"
    assert current["mcpServers"]["git-harness"] == {
        "type": "stdio",
        "command": req.executable[0],
        "args": ["-I", "-B", "-m", configuration.CHANNEL_ENTRY],
    }
    assert all(len(groups) == 1 for groups in json.loads(hooks.read_text())["hooks"].values())
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (path, hooks)}
    assert all(change.action == "unchanged" for change in Adapter().configure(req).changes)
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before} == before


def test_dry_run_and_invalid_json_preserve_files(workspace):
    req = request(workspace)
    path = workspace.work / ".claude/settings.json"
    Adapter().configure(replace(req, dry_run=True))
    assert not path.exists()
    path.parent.mkdir()
    path.write_text("{")
    with pytest.raises((GitHarnessError, ValueError)):
        Adapter().configure(req)
    assert path.read_text() == "{"


def test_installed_end_hook_cannot_adopt_or_modify_newer_registration(workspace):
    req = request(workspace)
    Adapter().configure(req)
    data = json.loads((workspace.work / ".claude/settings.json").read_text())
    command = data["hooks"]["SessionEnd"][-1]["hooks"][0]["command"]
    target = workspace.work / "agent.json"
    target.write_text('{"agent_id":"newer","harness":"claude","claude":{"session_id":"new"}}')
    before = target.read_bytes()
    result = subprocess.run(
        shlex.split(command)[1:],
        input=json.dumps(
            {
                "hook_event_name": "SessionEnd",
                "session_id": SID,
                "cwd": str(workspace.work),
                "reason": "resume",
            }
        ),
        env=workspace.environment,
        cwd=workspace.work,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0 and result.stdout == "" and target.read_bytes() == before


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"hook_event_name": "Other"},
        {"hook_event_name": "SessionEnd", "session_id": "bad", "cwd": "/tmp"},
    ],
)
def test_unverified_hook_input_refuses_without_authority(payload):
    with pytest.raises((GitHarnessError, ValueError)):
        hooks.handle(json.dumps(payload).encode())


def test_native_hook_additional_fields_warn_without_acquiring_callback_authority(
    workspace, capsys, monkeypatch
):
    calls = []
    monkeypatch.setattr(hooks.channel_binding, "starting", lambda *args: calls.append(args))
    payload = {
        "hook_event_name": "SessionStart",
        "session_id": SID,
        "cwd": str(workspace.work),
        "futureField": "PRIVATE_NATIVE_VALUE",
    }
    assert hooks.handle(json.dumps(payload).encode()) is None
    assert calls == [(SID, workspace.work, 2.0)]
    del payload["cwd"]
    with pytest.raises((ValueError, GitHarnessError)):
        hooks.handle(json.dumps(payload).encode())
    captured = capsys.readouterr()
    assert not captured.out and not captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


def test_channel_configuration_preserves_users_and_upgrades_owned_install(workspace):
    req = request(workspace)
    path = workspace.work / ".mcp.json"
    keep = {"command": "user-tool", "args": ["literal"]}
    path.write_text(json.dumps({"other": 1, "mcpServers": {"keep": keep}}))
    Adapter().configure(req)
    data = json.loads(path.read_text())
    assert data["other"] == 1 and data["mcpServers"]["keep"] == keep
    owned = data["mcpServers"]["git-harness"]
    previous = workspace.root / "previous installation" / "python"
    previous.parent.mkdir()
    previous.symlink_to(req.executable[0])
    owned["command"] = str(previous)
    path.write_text(json.dumps(data))
    Adapter().configure(req)
    upgraded = json.loads(path.read_text())["mcpServers"]["git-harness"]
    assert upgraded["command"] == req.executable[0]
    assert upgraded["args"] == ["-I", "-B", "-m", configuration.CHANNEL_ENTRY]
    before = path.read_bytes(), path.stat().st_mtime_ns
    Adapter().configure(req)
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before


@pytest.mark.parametrize(
    "value",
    [
        {"command": "user-owned"},
        None,
        {"type": "stdio", "args": []},
        {
            "type": "stdio",
            "command": "/previous installation/python",
            "args": ["-I", "-B", "-m", configuration.CHANNEL_ENTRY + ".user"],
        },
        {
            "type": "stdio",
            "command": "/previous installation/python",
            "args": ["-I", "-B", "-m", configuration.CHANNEL_ENTRY, "--user-option"],
        },
        {
            "type": "stdio",
            "command": "/previous installation/python",
            "args": ["-I", "-B", "-m", configuration.CHANNEL_ENTRY],
            "env": {"KEEP": "user-owned"},
        },
    ],
)
def test_channel_user_conflict_preserves_all_configuration(workspace, value):
    req = request(workspace)
    path = workspace.work / ".mcp.json"
    path.write_text(json.dumps({"mcpServers": {"git-harness": value}}))
    before = path.read_bytes()
    with pytest.raises(GitHarnessError):
        Adapter().configure(req)
    assert path.read_bytes() == before
    assert not (workspace.work / ".claude/settings.json").exists()


def test_installed_ordinary_mcp_initializes_inert_without_native_execution(workspace):
    from git_harness.harnesses.claude.channel_wire import VERSION, frame

    req = request(workspace)
    Adapter().configure(replace(req, dry_run=True))
    assert not (workspace.work / ".mcp.json").exists()
    Adapter().configure(req)
    entry = json.loads((workspace.work / ".mcp.json").read_text())["mcpServers"]["git-harness"]
    # The ordinary non-Native parent did not select Channels; EOF adds no authority.
    result = subprocess.run(
        [entry["command"], *entry["args"]],
        input=frame(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": VERSION,
                    "capabilities": {},
                    "clientInfo": {"name": "portable", "version": "0"},
                },
            }
        ),
        cwd=workspace.work,
        env=workspace.environment,
        capture_output=True,
    )
    assert result.returncode == 0 and not result.stderr
    assert json.loads(result.stdout)["result"]["capabilities"] == {}


@pytest.mark.parametrize("owned_first", [False, True])
def test_private_declined_mcp_survives_owned_and_public_config_without_starting_it(
    workspace, monkeypatch, owned_first
):
    import subprocess
    import sys
    from pathlib import Path
    from unittest.mock import Mock

    from git_harness.harnesses.claude import channel_server, supervisor
    from tests.native.claude.capsule import configure_owned_hooks

    req = request(workspace)
    path = workspace.work / ".claude/settings.json"
    path.parent.mkdir()
    user = {"env": {"KEEP": "literal"}, "disabledMcpjsonServers": ["git-harness"]}
    path.write_text(json.dumps(user))
    original = subprocess.Popen
    calls = []

    def popen(argv, *args, **kwargs):
        calls.append(argv)
        assert not any("claude.channel_server" in str(value) for value in argv)
        assert Path(argv[0]).samefile(sys.executable)
        return original(argv, *args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", popen)
    server = Mock(side_effect=AssertionError("configuration must not start MCP"))
    native = Mock(side_effect=AssertionError("configuration must not launch Native"))
    monkeypatch.setattr(channel_server, "main", server)
    monkeypatch.setattr(supervisor, "supervise", native)
    if owned_first:
        configure_owned_hooks(req)
    assert not (workspace.work / ".mcp.json").exists()
    Adapter().configure(req)
    capture = (workspace.work / ".mcp.json").read_bytes()
    data = json.loads(path.read_text())
    assert data["env"] == user["env"] and data["disabledMcpjsonServers"] == ["git-harness"]
    del data["disabledMcpjsonServers"]
    path.write_text(json.dumps(data))
    Adapter().configure(req)
    assert (workspace.work / ".mcp.json").read_bytes() == capture
    data = json.loads(path.read_text())
    data["disabledMcpjsonServers"] = ["git-harness"]
    path.write_text(json.dumps(data))
    Adapter().configure(req)
    assert (workspace.work / ".mcp.json").read_bytes() == capture
    assert json.loads(path.read_text())["disabledMcpjsonServers"] == ["git-harness"]
    server.assert_not_called()
    native.assert_not_called()
