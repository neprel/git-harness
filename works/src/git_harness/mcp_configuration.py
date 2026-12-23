"""Shared installed-server signature; adapters retain native paths and formats."""

from pathlib import Path

from .configuration import invalid
from .defaults import Environment
from .invocation import module_invocation, python_interpreter_path

NAME = "git-harness-tools"


def command(request):
    settings = Environment.from_environ(request.environment)
    target = request.launch_directory.resolve() / settings.session_dir / settings.session_file
    return (*module_invocation(request.executable, "git_harness"), "mcp", "--target", str(target))


def environment(request):
    settings = Environment.from_environ(request.environment)
    return {"GIT_HARNESS_DIR": settings.session_dir, "GIT_HARNESS_FILE": settings.session_file}


def owns(arguments):
    return (
        isinstance(arguments, (list, tuple))
        and len(arguments) == 8
        and python_interpreter_path(arguments[0])
        and list(arguments[1:7]) == ["-I", "-B", "-m", "git_harness", "mcp", "--target"]
        and isinstance(arguments[7], str)
        and Path(arguments[7]).is_absolute()
    )


def merge_server(existing, request, *, local=False, stdio=False):
    fresh = existing is None
    if fresh:
        existing = {}
    if not isinstance(existing, dict):
        raise invalid("git-harness-tools MCP configuration must be an object")
    if not fresh:
        previous = existing.get("command")
        values = existing.get("args", [])
        if not local and not isinstance(values, list):
            raise invalid("git-harness-tools MCP args must be an array")
        arguments = previous if local else [previous, *values]
        if not owns(arguments) or (local and existing.get("type") != "local"):
            raise invalid("MCP name git-harness-tools contains user-owned configuration")
    arguments = command(request)
    result = dict(existing)
    if local:
        result.update(type="local", command=list(arguments))
    else:
        result.update(command=arguments[0], args=list(arguments[1:]))
        if stdio:
            result["type"] = "stdio"
    # Native policies, other environment values and unrelated server options stay native-owned.
    key = "environment" if local else "env"
    values = result.get(key, {})
    if not isinstance(values, dict) or any(
        not isinstance(key, str) or not isinstance(value, str) for key, value in values.items()
    ):
        raise invalid("git-harness-tools MCP environment must contain string values")
    result[key] = {**values, **environment(request)}
    if not stdio:
        result["cwd"] = str(request.launch_directory.resolve())
    return result


def merge_json(value, request, *, stdio=False):
    servers = value.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        raise invalid("native MCP servers must contain an object")
    if NAME in servers and not isinstance(servers[NAME], dict):
        raise invalid("MCP name git-harness-tools must contain an object")
    servers[NAME] = merge_server(servers.get(NAME), request, stdio=stdio)
    return value


def setup(name):
    return (
        f"{name}: approve the project-local git-harness-tools server and tools through normal "
        "native trust/consent; no approval or global registration was installed."
    )
