"""Project-local resources for the pinned OpenCode TUI integration."""

import json
from importlib import resources

from ...configuration import invalid, resource_edit
from ...harnesses.base import ConfigurationChange, ConfigureResult
from ...invocation import module_invocation
from ...mcp_configuration import setup
from .mcp_config import tools_edit

SIGNATURE = b"// git-harness:managed-opencode:v1\n"


def helper_invocation(executable, entry):
    """Direct bridge entry; preparation uses its one existing private operation."""
    if entry not in {"main", "prepare"}:
        raise invalid("OpenCode helper entry is unsupported")
    invocation = module_invocation(executable, "git_harness.harnesses.opencode.registration")
    return (*invocation, "prepare") if entry == "prepare" else invocation


def configure(request):
    package = resources.files("git_harness.harnesses.opencode")
    plugin = package.joinpath("plugin.ts").read_text()
    for marker, entry in (
        ("__GIT_HARNESS_HELPER__", "main"),
        ("__GIT_HARNESS_PREPARE__", "prepare"),
    ):
        plugin = plugin.replace(marker, json.dumps(helper_invocation(request.executable, entry)))
    directory = request.config_directory / ".opencode/plugins/git-harness"
    edits = (
        tools_edit(request),
        resource_edit(directory / "tui.ts", plugin.encode(), SIGNATURE),
        resource_edit(
            directory / "registration.ts",
            SIGNATURE + package.joinpath("registration.ts").read_bytes(),
            SIGNATURE,
        ),
    )
    for edit in edits:
        edit.validate()
    result = ConfigureResult(
        tuple(
            ConfigurationChange(edit.path, edit.action, "OpenCode native TUI integration")
            for edit in edits
        ),
        (
            "OpenCode integration is verified on Linux only; native plugin trust is required.",
            "The shared project plugin registers each native launch directory independently.",
            "OpenCode inherits project plugins within its Git/Hg project boundary. "
            "If this config is outside native discovery, run git-harness config --harness opencode "
            "in the actual launch directory.",
            "TUI quit cleanup is not guaranteed; use git-harness stop to reconcile triggers.",
        ),
        setup_actions=(
            setup("OpenCode"),
            "OpenCode: grant native project/plugin trust; no trust was granted.",
            "If the plugin is outside native Git/Hg project discovery, run "
            "git-harness config --harness opencode in the actual launch directory.",
        ),
    )
    if not request.dry_run:
        for edit in edits:
            edit.apply()
    return result
