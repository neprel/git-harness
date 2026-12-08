"""Selective native status command configuration; preserves delegated user output."""

import shlex
from pathlib import Path

from ...configuration import invalid, json_edit
from ...invocation import GUARD
from ..base import ConfigurationChange, ConfigureResult
from .runtime import MARKER, _json

LOCAL_SETTINGS = Path(".agents/git-harness-antigravity-settings.json")
LOCAL_HOOKS = Path(".agents/hooks.json")

DISPATCH = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"


def invocation(executable):
    if len(executable) != 8 or executable[1:4] != ("-I", "-B", "-c") or executable[4] != GUARD:
        raise invalid("Antigravity requires the verified installed Python invocation")
    script = MARKER + GUARD.replace(
        DISPATCH,
        "from git_harness.harnesses.antigravity.registration import main\n"
        "raise SystemExit(main(sys.argv[4:]))",
    )
    return (*executable[:4], script, *executable[5:])


def original_command(command):
    if MARKER not in command:
        return command
    try:
        args = shlex.split(command)
        if args[0] == "exec":
            args.pop(0)
        if args[1:4] != ["-I", "-B", "-c"] or not args[4].startswith(MARKER):
            raise ValueError
        if len(args) != 10 or args[8] != "--delegate":
            raise ValueError
        return args[9]
    except (ValueError, IndexError):
        raise invalid("Antigravity managed status command is malformed") from None


def checkpoint_hook(command):
    if not isinstance(command, str) or MARKER not in command:
        return False
    try:
        args = shlex.split(command)
        if args and args[0] == "exec":
            args.pop(0)
        return (
            len(args) == 9
            and args[1:4] == ["-I", "-B", "-c"]
            and args[4].startswith(MARKER)
            and args[8] == "--completed-turn"
        )
    except ValueError:
        return False


def merge_hooks(value, executable):
    result = dict(value)
    namespace = result.get("git-harness", {})
    if not isinstance(namespace, dict):
        raise invalid("Antigravity git-harness hooks must be an object")
    stop = namespace.get("Stop", [])
    if not isinstance(stop, list) or not all(isinstance(item, dict) for item in stop):
        raise invalid("Antigravity Stop hooks must be a list of objects")
    retained = [item for item in stop if not checkpoint_hook(item.get("command"))]
    retained.append(
        {
            "type": "command",
            "command": "exec " + shlex.join((*invocation(executable), "--completed-turn")),
            "timeout": 3,
        }
    )
    result["git-harness"] = {**namespace, "Stop": retained}
    return result


def configure(request):
    home = request.environment.get("HOME")
    if not home or not Path(home).is_absolute():
        raise invalid("Antigravity configuration requires its absolute native HOME")
    home = Path(home).resolve()

    native_path = home / ".gemini/antigravity-cli/settings.json"
    native = _json(native_path.resolve(strict=True)) if native_path.exists() else {}

    def merge(value):
        status = value.get("statusLine", native.get("statusLine", {}))
        if not isinstance(status, dict):
            raise invalid("Antigravity statusLine must be an object")
        if status.get("type", "command") != "command":
            raise invalid("Antigravity existing status command type is unsupported")
        command = status.get("command", "")
        if not isinstance(command, str) or "\0" in command:
            raise invalid("Antigravity user status command is invalid")
        original = original_command(command)
        updated = dict(status)
        updated["type"] = "command"
        updated["command"] = "exec " + shlex.join(
            (*invocation(request.executable), "--delegate", original)
        )
        if not status:
            updated["stack_with_default"] = True
        value["statusLine"] = updated
        return value

    path = request.config_directory / LOCAL_SETTINGS
    edit = json_edit(path, merge)
    edit.validate()
    hooks = json_edit(
        request.config_directory / LOCAL_HOOKS, lambda value: merge_hooks(value, request.executable)
    )
    hooks.validate()
    result = ConfigureResult(
        (
            ConfigurationChange(
                edit.path, edit.action, "Antigravity local session-only current-ID settings"
            ),
            ConfigurationChange(
                hooks.path, hooks.action, "Antigravity completed-turn enabled-history checkpoint"
            ),
        ),
        (
            "Antigravity local configuration uses native status and completed-turn hooks; "
            "remaining integration capabilities are under verification.",
            "Launch the native TUI with "
            + shlex.join(("agy", "--settings", str(path)))
            + "; use this same absolute settings path from nested launch directories.",
            "Before a direct agy launch, use matching ANTIGRAVITY_SERVER_CSRF_TOKEN "
            "and ANTIGRAVITY_CSRF_TOKEN values.",
            "A fresh native ID exists only after the first natural user turn; "
            "no discovery prompt is manufactured.",
            "Native HOME settings are not modified. Existing status output/settings are preserved; "
            "a disabled native status command must be enabled in the CLI.",
            "Configure each Native launch directory to install its local completed-turn hook. "
            "Fully-idle Stop checkpoints enabled history when no workers run; "
            "it never stops live workers or enables history. No separate manual-exit "
            "checkpoint is guaranteed; an incomplete abruptly closed turn may be absent. "
            "Owned run and existing stop --gc cleanup remain available.",
        ),
    )
    if not request.dry_run:
        edit.apply()
        hooks.apply()
    return result


def find_local_settings(cwd):
    """Use the closest configured project resource, including nested launch dirs."""
    from ...history import HistoryConflict

    for directory in (cwd, *cwd.parents):
        path = directory / LOCAL_SETTINGS
        if not path.exists() and not path.is_symlink():
            continue
        value = _json(path.resolve(strict=True))
        status = value.get("statusLine")
        if not isinstance(status, dict) or MARKER not in status.get("command", ""):
            raise HistoryConflict("Antigravity local integration settings are unverified")
        original_command(status["command"])
        return path.resolve(strict=True)
    return None
