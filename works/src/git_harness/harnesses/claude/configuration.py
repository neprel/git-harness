"""Selective Python-generated configuration with original-owner lifecycle guards."""

import shlex

from ...configuration import invalid, json_edit, owned_entries
from ...defaults import DEFAULTS
from ...invocation import module_invocation, python_interpreter_path
from ...mcp_configuration import merge_json, setup
from ...validation import duration
from ..base import ConfigurationChange, ConfigureResult

ENTRY = "git_harness.harnesses.claude.hooks"
CHANNEL_ENTRY = "git_harness.harnesses.claude.channel_server"


def helper_invocation(executable):
    return module_invocation(executable, ENTRY)


def hook_edit(request):
    command = "exec " + shlex.join(helper_invocation(request.executable))

    def managed(hook):
        if (
            not isinstance(hook, dict)
            or hook.get("type") != "command"
            or not isinstance(hook.get("command"), str)
        ):
            return False
        try:
            args = shlex.split(hook.get("command", ""))
        except (ValueError, TypeError):
            return False
        if args and args[0] == "exec":
            args.pop(0)
        # The exact callback signature owns the entry; its interpreter can move.
        return (
            len(args) == 5
            and python_interpreter_path(args[0])
            and args[1:] == ["-I", "-B", "-m", ENTRY]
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

    invocation = module_invocation(request.executable, CHANNEL_ENTRY)
    owned = {"type": "stdio", "command": invocation[0], "args": list(invocation[1:])}

    def managed(value):
        return (
            isinstance(value, dict)
            and set(value) == {"type", "command", "args"}
            and value["type"] == "stdio"
            and python_interpreter_path(value["command"])
            and isinstance(value["args"], list)
            and value["args"] == ["-I", "-B", "-m", CHANNEL_ENTRY]
        )

    def merge(data):
        servers = data.setdefault("mcpServers", {})
        if not isinstance(servers, dict):
            raise invalid("Claude MCP servers must contain an object")
        if NAME in servers and not managed(servers[NAME]):
            raise invalid("Claude MCP name git-harness contains user-owned configuration")
        servers[NAME] = owned
        return merge_json(data, request, stdio=True)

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
            "Managed run selects Channels; native development confirmation, project trust and "
            "MCP consent remain required. For direct native launch use "
            "claude --dangerously-load-development-channels server:git-harness; "
            "put this selection before other native options.",
            "Channels writes have no admission receipt; busy input is deferred. "
            "Direct End stops only the captured owner's workers; "
            "sync history explicitly or use run.",
        ),
        setup_actions=(
            setup("Claude"),
            "Claude: grant normal project trust and native MCP consent; no trust was granted.",
            "For direct Channels delivery, launch "
            "claude --dangerously-load-development-channels server:git-harness "
            "with this selection before other native options.",
            "Nested settings discovery is unverified: run "
            "git-harness config --harness claude in each actual launch directory.",
        ),
    )
    if not request.dry_run:
        for edit in edits:
            edit.apply()
    return result
