"""Project-local generated Pi extension; no native trust or user file replacement."""

import json
import shlex
from importlib import resources

from ...configuration import json_edit, resource_edit
from ...invocation import module_invocation
from ...mcp_configuration import merge_json, setup
from ..base import ConfigurationChange, ConfigureResult

SIGNATURE = b"// git-harness:managed-pi:v1\n"


def helper_invocation(executable):
    return module_invocation(executable, "git_harness.harnesses.pi.registration")


def render(executable):
    template = resources.files("git_harness.harnesses.pi").joinpath("extension.ts").read_text()
    return template.replace(
        "__GIT_HARNESS_HELPER__", json.dumps(helper_invocation(executable))
    ).encode()


def configure(request):
    edit = resource_edit(
        request.config_directory / ".pi/extensions/git-harness.ts",
        render(request.executable),
        SIGNATURE,
    )
    tools = json_edit(request.config_directory / ".pi/mcp.json", lambda v: merge_json(v, request))
    for item in (edit, tools):
        item.validate()
    result = ConfigureResult(
        tuple(
            ConfigurationChange(item.path, item.action, "Pi installed/Core and MCP integration")
            for item in (edit, tools)
        ),
        (
            "Pi requires the installed native package/entry and extension; sends remain uncertain.",
            "Native project trust remains manual; no native settings or trust flags are changed.",
            "Nested launches require explicit -e loading or an exact cwd-local extension link.",
        ),
        setup_actions=(
            setup("Pi"),
            "Pi: grant normal native project trust; no trust was granted.",
            "For a nested launch without extension discovery, run "
            "git-harness config --harness pi in that launch directory, or load "
            + shlex.join(("pi", "-e", str(edit.path)))
            + ".",
        ),
    )
    if not request.dry_run:
        for item in (edit, tools):
            item.apply()
    return result
