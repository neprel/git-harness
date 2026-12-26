"""Selective native status command configuration; preserves delegated user output."""

import shlex
from pathlib import Path

from ...configuration import invalid, json_edit
from ...invocation import module_invocation, python_interpreter_path, same_executable
from ...mcp_configuration import merge_json, setup
from ..base import ConfigurationChange, ConfigureResult
from .runtime import _json

LOCAL_SETTINGS = Path(".agents/git-harness-antigravity-settings.json")
LOCAL_HOOKS = Path(".agents/hooks.json")

ENTRY = "git_harness.harnesses.antigravity.registration"


def invocation(executable):
    return module_invocation(executable, ENTRY)


def managed_arguments(command, executable=None):
    """Parse the direct form, with an optional executable identity check."""
    if not isinstance(command, str):
        return None
    try:
        args = shlex.split(command)
    except ValueError:
        return None
    if args and args[0] == "exec":
        args.pop(0)
    if len(args) < 5 or args[1:5] != ["-I", "-B", "-m", ENTRY]:
        return None
    if not python_interpreter_path(args[0]):
        return None
    # Explicit callers can require file identity. Config recognizes the stable
    # callback signature so a relocated interpreter does not become a delegate.
    if executable is not None and not same_executable(args[0], executable):
        return None
    return args[5:]


def original_command(command, executable=None):
    args = managed_arguments(command, executable)
    if args is None:
        return command
    if len(args) != 2 or args[0] != "--delegate":
        raise invalid("Antigravity managed status command is malformed")
    return args[1]


def checkpoint_hook(command, executable=None):
    return managed_arguments(command, executable) == ["--completed-turn"]


def merge_hooks(value, executable):
    result = dict(value)
    namespace = result.get("git-harness", {})
    if not isinstance(namespace, dict):
        raise invalid("Antigravity git-harness hooks must be an object")
    stop = namespace.get("Stop", [])
    if not isinstance(stop, list) or not all(isinstance(item, dict) for item in stop):
        raise invalid("Antigravity Stop hooks must be a list of objects")
    retained = [item for item in stop if not checkpoint_hook(item.get("command"))]
    if retained:
        namespace = {**namespace, "Stop": retained}
    else:
        namespace = {key: item for key, item in namespace.items() if key != "Stop"}
    if namespace:
        result["git-harness"] = namespace
    else:
        result.pop("git-harness", None)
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
    hooks_path = request.config_directory / LOCAL_HOOKS
    hooks = (
        json_edit(hooks_path, lambda value: merge_hooks(value, request.executable))
        if hooks_path.exists() or hooks_path.is_symlink()
        else None
    )
    if hooks is not None:
        hooks.validate()
    tools = json_edit(
        request.config_directory / ".agents/mcp_config.json", lambda v: merge_json(v, request)
    )
    tools.validate()
    result = ConfigureResult(
        (
            ConfigurationChange(tools.path, tools.action, "Antigravity project-local MCP tools"),
            ConfigurationChange(
                edit.path, edit.action, "Antigravity local session-only current-ID settings"
            ),
            *(
                (
                    ConfigurationChange(
                        hooks.path, hooks.action, "Remove owned obsolete bulk-checkpoint hook"
                    ),
                )
                if hooks is not None
                else ()
            ),
        ),
        (
            "Antigravity local configuration uses native status selection; "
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
            "Managed run checkpoints completed history every five seconds and on exit; "
            "the next run catches up persisted records after a missed exit. "
            "Native callbacks update selection without bulk export or worker cleanup.",
        ),
        setup_actions=(
            setup("Antigravity"),
            "Launch Antigravity with "
            + shlex.join(("agy", "--settings", str(path)))
            + "; use this absolute settings path for nested launches.",
            "Enable a disabled native status command through the native CLI. "
            "Configure each launch directory's Native status integration with "
            "git-harness config --harness antigravity.",
        ),
    )
    if not request.dry_run:
        edit.apply()
        if hooks is not None:
            hooks.apply()
        tools.apply()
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
        if not isinstance(status, dict) or managed_arguments(status.get("command")) is None:
            raise HistoryConflict("Antigravity local integration settings are unverified")
        original_command(status["command"])
        return path.resolve(strict=True)
    return None
