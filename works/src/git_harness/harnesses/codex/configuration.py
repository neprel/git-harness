"""Python-built selective hooks for the verified explicit embedded context."""

import shlex

from ...configuration import invalid, json_edit, owned_entries
from ...defaults import DEFAULTS
from ...invocation import module_invocation, python_interpreter_path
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
        setup_actions=(
            "Codex: enable the native hooks feature and grant normal project trust; "
            "review changed hooks in the native Review hooks dialog or /hooks.",
            "For a nested launch outside hook discovery, run "
            "git-harness config --harness codex in that launch directory.",
        ),
    )
    if not request.dry_run:
        edit.apply()
    return result
