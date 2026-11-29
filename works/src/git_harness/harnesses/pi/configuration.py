"""Project-local generated Pi extension; no native trust or user file replacement."""

import json
from importlib import resources

from ...configuration import invalid, resource_edit
from ...invocation import GUARD
from ..base import ConfigurationChange, ConfigureResult

SIGNATURE = b"// git-harness:managed-pi:v1\n"
_DISPATCH = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"


def helper_invocation(executable):
    if len(executable) != 8 or executable[1:4] != ("-I", "-B", "-c") or executable[4] != GUARD:
        raise invalid("Pi integration requires the verified installed Python invocation")
    script = GUARD.replace(
        _DISPATCH,
        "from git_harness.harnesses.pi.registration import main\n"
        "raise SystemExit(main(sys.argv[4:]))",
    )
    return (*executable[:4], script, *executable[5:])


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
    edit.validate()
    result = ConfigureResult(
        (ConfigurationChange(edit.path, edit.action, "Pi installed/Core integration candidate"),),
        (
            "Pi native integration is unverified; public capabilities remain unsupported.",
            "Native project trust remains manual; no native settings or trust flags are changed.",
            "Nested launches require explicit -e loading or an exact cwd-local extension link.",
        ),
    )
    if not request.dry_run:
        edit.apply()
    return result
