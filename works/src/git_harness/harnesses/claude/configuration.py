"""Selective Python-generated hooks delegating lifecycle to the owned run."""

import shlex

from ...configuration import invalid, json_edit, owned_entries
from ...defaults import DEFAULTS
from ...invocation import GUARD
from ...validation import duration
from ..base import ConfigurationChange, ConfigureResult
from .launch import _DISPATCH

MARKER = "# git-harness:managed-claude-hook:v1\n"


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


def configure(request):
    edit = hook_edit(request)
    edit.validate()
    result = ConfigureResult(
        (ConfigurationChange(edit.path, edit.action, "Claude owned-run lifecycle delegation"),),
        (
            "git-harness run owns registration and original-receipt finalization.",
            "Direct native hooks do not register or stop a session; use the owned run.",
            "Hooks require normal native project trust; no trust setting is changed.",
            "Nested launches need native settings discovery or a local settings link.",
        ),
    )
    if not request.dry_run:
        edit.apply()
    return result
