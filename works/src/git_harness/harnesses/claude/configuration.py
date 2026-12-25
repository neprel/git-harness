"""Selective Python-generated configuration with original-owner lifecycle guards."""

import json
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
    NAME = "git-harness"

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
        if NAME in servers and managed(servers[NAME]):
            del servers[NAME]
        return merge_json(data, request, stdio=True)

    return json_edit(request.config_directory / ".mcp.json", merge)


def configure(request):
    edits = (hook_edit(request), channel_edit(request))
    for edit in edits:
        edit.validate()
    customized = "git-harness" in json.loads(edits[1].after)["mcpServers"]
    result = ConfigureResult(
        tuple(
            ConfigurationChange(
                edit.path, edit.action, "Claude lifecycle, native Inbox and general MCP integration"
            )
            for edit in edits
        ),
        (
            "Native Inbox delivery uses the selected session's published socket, not Channels.",
            "Direct native End cleans its captured workers; unpaired callbacks do nothing.",
            "Hooks require normal native project trust; no trust setting is changed.",
            "Nested launches need native settings discovery or a local settings link.",
        ),
        setup_actions=(
            setup("Claude"),
            "Claude: grant normal project trust/general MCP consent; no trust was granted.",
            "Inbox availability/policy remain Native-owned; no Channels opt-in is needed.",
            "Nested settings discovery is unverified: run "
            "git-harness config --harness claude in each actual launch directory.",
        )
        + (
            ("Claude: customized legacy git-harness MCP entry preserved; remove it if obsolete.",)
            if customized
            else ()
        ),
    )
    if not request.dry_run:
        for edit in edits:
            edit.apply()
    return result
