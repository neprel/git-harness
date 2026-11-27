"""Test-only adapter-owned synthetic schema/resources; no real native behavior."""

import copy
import shlex
from importlib import resources

from git_harness.configuration import invalid, json_edit, owned_entries, resource_edit
from git_harness.harnesses.base import ConfigurationChange, ConfigureResult
from git_harness.invocation import COMMAND_MARKER
from tests.support.fake_harness import FakeHarness

SIGNATURE = b"// git-harness:fixture-resource:v1\n"


def owns(action):
    if not isinstance(action, dict):
        raise invalid("synthetic hook action must be an object")
    if action.get("type") != "command":
        return False
    command = action.get("command")
    if not isinstance(command, str):
        raise invalid("synthetic command must be text")
    try:
        argv = shlex.split(command)
    except ValueError as error:
        raise invalid("synthetic command quoting is invalid") from error
    return len(argv) >= 5 and argv[1:4] == ["-I", "-B", "-c"] and argv[4].startswith(COMMAND_MARKER)


class ConfigHarness(FakeHarness):
    name = "fixture"

    def __init__(self):
        super().__init__()
        self.requests = []
        self.resource = None
        self.before_apply = None

    def merge(self, data, executable):
        hooks = data.setdefault("hooks", {})
        if not isinstance(hooks, dict):
            raise invalid("synthetic hooks must be an object")
        for event in ("start", "stop"):
            groups = hooks.setdefault(event, [])
            if not isinstance(groups, list):
                raise invalid("synthetic event must be an array")
            replacement = {"type": "command", "command": shlex.join((*executable, "prime"))}
            replaced = False
            for group in groups:
                if (
                    not isinstance(group, dict)
                    or not isinstance(group.get("matcher"), str)
                    or not isinstance(group.get("hooks"), list)
                ):
                    raise invalid("synthetic hook group is incompatible")
                actions = group["hooks"]
                if any(owns(action) for action in actions):
                    group["hooks"] = owned_entries(
                        actions, () if replaced else (replacement,), owns
                    )
                    replaced = True
            if not replaced:
                groups.append({"matcher": "", "hooks": [copy.deepcopy(replacement)]})
        return data

    def configure(self, request):
        self.requests.append(request)
        root = request.config_directory / ".fixture"
        data = (
            self.resource
            if self.resource is not None
            else resources.files("tests.support").joinpath("config_fixture.ts").read_bytes()
        )
        edits = (
            json_edit(root / "settings.json", lambda data: self.merge(data, request.executable)),
            resource_edit(root / "integration.ts", data, SIGNATURE),
        )
        for edit in edits:
            edit.validate()
        if not request.dry_run:
            if self.before_apply is not None:
                self.before_apply()
            for edit in edits:
                edit.apply()
        return ConfigureResult(
            tuple(
                ConfigurationChange(edit.path, edit.action, "synthetic integration")
                for edit in edits
            ),
            (
                "Synthetic fixture only; no native hook or provider is installed.",
                "Nested fixture projects require explicit local configuration; "
                "no recursive install.",
            ),
        )
