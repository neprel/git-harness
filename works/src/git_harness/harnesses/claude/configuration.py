"""Selective Python-generated configuration with original-owner lifecycle guards."""

import shlex

from ...configuration import invalid, json_edit, owned_entries
from ...defaults import DEFAULTS
from ...invocation import GUARD
from ...validation import duration
from ..base import ConfigurationChange, ConfigureResult
from .launch import _DISPATCH

MARKER = "# git-harness:managed-claude-hook:v1\n"
CHANNEL_MARKER = "# git-harness:managed-claude-channel:v1\n"


def helper_invocation(executable):
    if len(executable) != 8 or executable[1:4] != ("-I", "-B", "-c") or executable[4] != GUARD:
        raise invalid("Claude hooks require the verified installed Python invocation")
    script = MARKER + GUARD.replace(
        _DISPATCH,
        "from git_harness.harnesses.claude.hooks import main\nraise SystemExit(main())",
    )
    return (*executable[:4], script, *executable[5:])


def hook_edit(request):
    command = "exec " + shlex.join(helper_invocation(request.executable))

    def managed(hook):
        return (
            isinstance(hook, dict)
            and hook.get("type") == "command"
            and isinstance(hook.get("command"), str)
            and MARKER in hook["command"]
        )

    def merge(data):
        hooks = data.setdefault("hooks", {})
        if not isinstance(hooks, dict):
            raise invalid("Claude hooks must contain an object")
        for event in ("SessionStart", "SessionEnd"):
            groups = hooks.setdefault(event, [])
            if not isinstance(groups, list):
                raise invalid("Claude lifecycle hooks must contain an array")
            retained = []
            for group in groups:
                if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                    raise invalid("Claude hook group must contain a hooks array")
                commands = owned_entries(group["hooks"], (), managed)
                if commands or not group["hooks"] or set(group) != {"hooks"}:
                    retained.append({**group, "hooks": commands})
            retained.append(
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": command,
                            "timeout": int(duration(DEFAULTS.timeout))
                            if event == "SessionStart"
                            else 3,
                        }
                    ]
                }
            )
            hooks[event] = retained
        return data

    return json_edit(request.config_directory / ".claude/settings.json", merge)


def channel_edit(request):
    from .channel_wire import NAME

    # Use the same installed-version/origin/digest guard as owned hooks.
    helper_invocation(request.executable)
    script = CHANNEL_MARKER + GUARD.replace(
        _DISPATCH,
        "from git_harness.harnesses.claude.channel_server import main\nraise SystemExit(main())",
    )
    invocation = (*request.executable[:4], script, *request.executable[5:])
    owned = {"type": "stdio", "command": invocation[0], "args": list(invocation[1:])}

    def managed(value):
        return (
            isinstance(value, dict)
            and set(value) == {"type", "command", "args"}
            and value["type"] == "stdio"
            and isinstance(value["command"], str)
            and isinstance(value["args"], list)
            and len(value["args"]) == 7
            and value["args"][:3] == ["-I", "-B", "-c"]
            and isinstance(value["args"][3], str)
            and value["args"][3].startswith(CHANNEL_MARKER)
        )

    def merge(data):
        servers = data.setdefault("mcpServers", {})
        if not isinstance(servers, dict):
            raise invalid("Claude MCP servers must contain an object")
        if NAME in servers and not managed(servers[NAME]):
            raise invalid("Claude MCP name git-harness contains user-owned configuration")
        servers[NAME] = owned
        return data

    return json_edit(request.config_directory / ".mcp.json", merge)


def configure(request):
    edits = (hook_edit(request), channel_edit(request))
    for edit in edits:
        edit.validate()
    result = ConfigureResult(
        tuple(
            ConfigurationChange(edit.path, edit.action, "Claude lifecycle and Channels integration")
            for edit in edits
        ),
        (
            "git-harness run owns registration and original-receipt finalization.",
            "Direct native End attempts cleanup only for the original parent paired with its "
            "existing original direct registration; unpaired callbacks do nothing.",
            "Hooks require normal native project trust; no trust setting is changed.",
            "Nested launches need native settings discovery or a local settings link.",
            "Channels requires native MCP consent. For ordinary native launch use "
            "claude --dangerously-load-development-channels server:git-harness; "
            "put this selection before other native options.",
            "Channels writes have no admission receipt; busy input is deferred. "
            "Direct End attempts guarded history sync and stops only the captured owner's workers.",
        ),
    )
    if not request.dry_run:
        for edit in edits:
            edit.apply()
    return result
