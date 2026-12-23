"""Python-built selective hooks for the verified explicit embedded context."""

import json
import re
import shlex
import tomllib

from ...configuration import FileEdit, invalid, json_edit, managed_block, owned_entries
from ...defaults import DEFAULTS
from ...invocation import module_invocation, python_interpreter_path
from ...mcp_configuration import NAME, merge_server, setup
from ...validation import duration

DISPATCH = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"
ENTRY = "git_harness.harnesses.codex.registration"


def helper_invocation(executable):
    return module_invocation(executable, ENTRY)


def hook_edit(request):
    """Build one selective edit. Do not enable hooks, change trust, or select a launch mode."""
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
            raise invalid("Codex hooks must contain an object")
        for event in ("SessionStart", "SessionEnd"):
            groups = hooks.setdefault(event, [])
            if not isinstance(groups, list):
                raise invalid("Codex hook event must contain an array")
            # A group may mix user commands with one of ours. Remove only the
            # recognized command, preserving group settings and all user commands.
            retained = []
            for group in groups:
                if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):
                    raise invalid("Codex hook group must contain a hooks array")
                commands = owned_entries(group["hooks"], (), managed)
                if commands or not group["hooks"] or set(group) != {"hooks"}:
                    retained.append({**group, "hooks": commands})
            # Pinned HookHandlerConfig timeout deserializes as Option<u64>, not
            # a JSON floating-point duration (even when mathematically integral).
            timeout = int(duration(DEFAULTS.timeout)) if event == "SessionStart" else 3
            retained.append(
                {"hooks": [{"type": "command", "command": command, "timeout": timeout}]}
            )
            hooks[event] = retained
        return data

    return json_edit(request.config_directory / ".codex/hooks.json", merge)


def tools_edit(request):
    begin, end = "# git-harness-tools:begin", "# git-harness-tools:end"

    def encode(value):
        # TOML rejects escaped surrogate pairs and literal DEL.
        return json.dumps(value, ensure_ascii=False).replace("\x7f", r"\u007f")

    def merge(text):
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            raise invalid("Codex local config.toml is invalid") from error
        servers = data.get("mcp_servers", {})
        if not isinstance(servers, dict):
            raise invalid("Codex mcp_servers must be a table")
        current = servers.get(NAME)
        owned = merge_server(current, request)
        if current is not None and begin not in text:
            raise invalid("Codex git-harness-tools requires its managed local table block")
        encoded_environment = (
            "{ "
            + ", ".join(encode(key) + " = " + encode(value) for key, value in owned["env"].items())
            + " }"
        )
        fields = {
            "command": encode(owned["command"]),
            "args": encode(owned["args"]),
            "cwd": encode(owned["cwd"]),
            "env": encoded_environment,
        }
        if current is None:
            block = "\n".join(
                (
                    begin,
                    "[mcp_servers.git-harness-tools]",
                    *(key + " = " + value for key, value in fields.items()),
                    end,
                )
            )
            result = managed_block(text, block + "\n", begin, end)
        else:
            # Only generated single-line values change. Retain comments, native policies and
            # other bytes; incompatible hand-edited forms get a scoped error before any write.
            managed_block(text, "", begin, end)  # Validate unique complete markers.
            start, finish = text.index(begin) + len(begin), text.index(end)
            block = text[start:finish]
            for key, value in fields.items():
                pattern = re.compile(r"^( *" + key + r"\s*=\s*)([^\r\n]*)(?=\r?$)", re.MULTILINE)

                def replace(match, value=value):
                    raw = match[2]
                    quote, escaped, comment = None, False, ""
                    for index, character in enumerate(raw):
                        if escaped:
                            escaped = False
                        elif character == "\\" and quote == '"':
                            escaped = True
                        elif quote:
                            if character == quote:
                                quote = None
                        elif character in {"'", '"'}:
                            quote = character
                        elif character == "#":
                            comment = " " + raw[index:]
                            break
                    return match[1] + value + comment

                block, count = pattern.subn(replace, block)
                if count != 1:
                    raise invalid("Codex owned MCP values require one direct line per field")
            result = text[:start] + block + text[finish:]
        expected = {**data, "mcp_servers": {**servers, NAME: owned}}
        try:
            valid = tomllib.loads(result) == expected
        except tomllib.TOMLDecodeError as error:
            raise invalid("Codex owned MCP values require direct single-line fields") from error
        if not valid:
            raise invalid(
                "Codex managed MCP block contains incompatible user settings; "
                "preserve them outside the block"
            )
        return result

    return FileEdit.text(request.config_directory / ".codex/config.toml", merge)


def configure(request):
    from ..base import ConfigurationChange, ConfigureResult

    edits = (hook_edit(request), tools_edit(request))
    for edit in edits:
        edit.validate()
    result = ConfigureResult(
        tuple(
            ConfigurationChange(edit.path, edit.action, "Codex native hooks and MCP tools")
            for edit in edits
        ),
        (
            "Native hooks require the native hooks feature and normal project trust.",
            "Owned-run hooks acknowledge the verified foreground context; Core owns its lifecycle.",
            "Direct hook registration requires the explicit embedded TUI "
            "and actual process identity.",
            "Direct native sessions require git-harness stop for trigger cleanup.",
            "Owned run, native queue and history require their actual native contracts.",
        ),
        setup_actions=(
            setup("Codex"),
            "Codex: enable the native hooks feature and grant normal project trust; "
            "review changed hooks in the native Review hooks dialog or /hooks.",
            "For a nested launch outside hook discovery, run "
            "git-harness config --harness codex in that launch directory.",
        ),
    )
    if not request.dry_run:
        for edit in edits:
            edit.apply()
    return result
