"""Python-built selective hooks for the verified explicit embedded context."""

import shlex

from ...configuration import invalid, json_edit, owned_entries
from ...defaults import DEFAULTS
from ...invocation import GUARD
from ...validation import duration

DISPATCH = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"
ENTRY = "from git_harness.harnesses.codex.registration import main"
MARKER = "# git-harness:managed-codex-hook:v1\n"


def helper_invocation(executable):
    if len(executable) != 8 or executable[1:4] != ("-I", "-B", "-c") or executable[4] != GUARD:
        raise invalid("Codex integration requires the verified installed Python invocation")
    script = MARKER + GUARD.replace(DISPATCH, ENTRY + "\nraise SystemExit(main())")
    return (*executable[:4], script, *executable[5:])


def hook_edit(request):
    """Build one selective edit. Do not enable hooks, change trust, or select a launch mode."""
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


def configure(request):
    from ..base import ConfigurationChange, ConfigureResult

    edit = hook_edit(request)
    edit.validate()
    result = ConfigureResult(
        (ConfigurationChange(edit.path, edit.action, "Codex native hooks"),),
        (
            "Native hooks require the native hooks feature and normal project trust.",
            "Owned-run hooks acknowledge the verified foreground context; Core owns its lifecycle.",
            "Direct hook registration requires the explicit embedded TUI "
            "and actual process identity.",
            "Direct native sessions require git-harness stop for trigger cleanup.",
            "Owned run, native queue and history require their actual native contracts.",
        ),
    )
    if not request.dry_run:
        edit.apply()
    return result
