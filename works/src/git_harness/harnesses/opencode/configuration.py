"""Project-local resources for the pinned OpenCode TUI integration."""

import json
from importlib import resources

from ...configuration import invalid, resource_edit
from ...harnesses.base import ConfigurationChange, ConfigureResult
from ...invocation import GUARD

SIGNATURE = b"// git-harness:managed-opencode:v1\n"
DISPATCH = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"


def helper_invocation(executable, entry):
    """Reuse the installed version/origin/source guard for this owned helper."""
    if (
        len(executable) != 8
        or executable[1:4] != ("-I", "-B", "-c")
        or executable[4] != GUARD
        or entry not in {"main", "prepare"}
    ):
        raise invalid("OpenCode integration requires the verified installed Python invocation")
    script = GUARD.replace(
        DISPATCH,
        f"from git_harness.harnesses.opencode.registration import {entry}\n"
        f"raise SystemExit({entry}())",
    )
    return (*executable[:4], script, *executable[5:])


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
    )
    if not request.dry_run:
        for edit in edits:
            edit.apply()
    return result
