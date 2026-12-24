"""Plan and install local integration configuration."""

import os
import subprocess
from argparse import ArgumentParser, Namespace
from dataclasses import replace
from pathlib import Path

from .. import __version__
from ..configuration import (
    FileEdit,
    configuration_temporaries,
    conflict,
    invalid,
    managed_block,
)
from ..defaults import DEFAULTS
from ..diagnostics import warn
from ..errors import ExitCode, GitHarnessError
from ..harnesses import HARNESSES, harness_names
from ..harnesses.base import (
    Capability,
    ConfigurationChange,
    ConfigureRequest,
    ConfigureResult,
    Unsupported,
)
from ..invocation import installed_invocation, verify_invocation
from ..options import SelectHarness
from ..validation import nonempty

BEGIN, END = "<!-- git-harness:begin -->", "<!-- git-harness:end -->"

# Cleanup input only: never emit this obsolete guidance.
MANAGED = """<!-- git-harness:begin -->
## Agent communication
Use `uvx git-harness message --target PATH "TEXT"` to contact a running agent.
Use `uvx git-harness check --target PATH` to check availability.
Run `uvx git-harness prime` for usage. Lifecycle integrations register sessions.
If registration is missing, run `uvx git-harness init` inside the session.
<!-- git-harness:end -->
"""
IGNORE_BEGIN, IGNORE_END = "# git-harness:begin", "# git-harness:end"


def artifact_ignores(environment):
    directory = environment.session_dir
    if any(character in directory for character in "\r\n"):
        raise invalid("registration directory cannot be represented literally in .gitignore")
    literal = "".join("\\" + c if c in "\\*?[]!# " else c for c in directory)
    return "\n".join((IGNORE_BEGIN, literal + "/", IGNORE_END)) + "\n"


def instruction_cleanup(path):
    """Recognize only our exact old text; preserve unknown bytes and all surroundings."""
    edit = FileEdit.bytes(path, b"")
    if edit.before is None:
        return None, ()
    before = edit.before
    begin, end = BEGIN.encode(), END.encode()
    after = before
    if begin in before or end in before:
        if before.count(begin) == before.count(end) == 1:
            for newline in (b"\n", b"\r\n"):
                block = MANAGED.rstrip("\n").encode().replace(b"\n", newline)
                start = before.find(block)
                finish = start + len(block)
                if (
                    start >= 0
                    and (start == 0 or before[start - 1 : start] == b"\n")
                    and (finish == len(before) or before[finish:].startswith((b"\n", b"\r\n")))
                ):
                    after = before[:start] + before[finish:]
                    break
        if after == before:
            return replace(edit, after=before), (
                "AGENTS.md has unrecognized Git Harness markers; review and remove them manually.",
            )
    return replace(edit, after=after), ()


def _result(result, reserved, claimed, directory):
    if (
        not isinstance(result, ConfigureResult)
        or not isinstance(result.changes, tuple)
        or not isinstance(result.warnings, tuple)
        or any(not isinstance(w, str) or "\0" in w for w in result.warnings)
        or not isinstance(result.setup_actions, tuple)
        or any(
            not isinstance(action, str) or not action.strip() or "\0" in action
            for action in result.setup_actions
        )
    ):
        raise conflict("adapter returned invalid configuration metadata")
    for change in result.changes:
        if (
            not isinstance(change, ConfigurationChange)
            or not isinstance(change.path, Path)
            or not change.path.is_absolute()
            or change.action not in {"create", "update", "unchanged"}
            or not isinstance(change.description, str)
            or "\0" in change.description
        ):
            raise conflict("adapter returned invalid configuration change")
        logical = Path(os.path.abspath(change.path))
        if not logical.is_relative_to(Path(os.path.abspath(directory))):
            raise conflict("adapter configuration escapes the selected directory")
        try:
            path = change.path.resolve()
        except (RuntimeError, OSError) as error:
            raise conflict("adapter configuration path cannot be resolved") from error
        if path in reserved or path in claimed:
            raise conflict("configuration plans overlap")
        claimed.add(path)
    return result


def _configure(adapter, request):
    try:
        return adapter.configure(request)
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError) as error:
        raise invalid("adapter configuration is invalid") from error
    except (OSError, subprocess.SubprocessError) as error:
        raise GitHarnessError(
            "configuration_failed", "adapter configuration could not be installed"
        ) from error


def configure_selected(
    launch_directory, config_directory, environment, settings, selected, *, dry_run
):
    """One selective preflight/apply operation shared by standalone config and run."""
    directory = Path(config_directory)
    if not directory.is_absolute():
        directory = launch_directory / directory
    directory = directory.absolute()
    # Validate the directory without creating it, including dangling aliases.
    for parent in (directory, *directory.parents):
        if parent.is_symlink() and not parent.exists():
            raise invalid("configuration directory has a dangling symlink")
        if parent.exists() and not parent.is_dir():
            raise invalid("configuration directory must be a directory")
    instructions, instruction_warnings = instruction_cleanup(launch_directory / "AGENTS.md")
    ignore = FileEdit.text(
        launch_directory / ".gitignore",
        lambda text: managed_block(text, artifact_ignores(settings), IGNORE_BEGIN, IGNORE_END),
    )
    edits = ((instructions,) if instructions is not None else ()) + (ignore,)
    reserved = {ignore.destination, (launch_directory / "AGENTS.md").resolve()}
    if len(reserved) != 2:
        raise conflict("managed instruction and ignore paths overlap")
    executable = installed_invocation(module="git_harness")
    environment, planned, claimed = dict(environment), [], set()
    for name in selected:
        adapter = HARNESSES[name]
        if adapter.name != name:
            raise conflict("adapter registry identity disagrees")
        if Capability.CONFIGURE not in adapter.capabilities.supported:
            raise GitHarnessError(
                "unsupported", f"{name} configuration is unsupported", ExitCode.UNSUPPORTED
            )
        request = ConfigureRequest(launch_directory, directory, dict(environment), executable, True)
        result = _configure(adapter, request)
        if isinstance(result, Unsupported):
            raise GitHarnessError(
                "unsupported", f"{name} configuration is unsupported", ExitCode.UNSUPPORTED
            )
        planned.append((adapter, _result(result, reserved, claimed, directory)))
    for edit in edits:
        edit.validate()
    verify_invocation(executable, launch_directory)
    if not dry_run:
        with configuration_temporaries(settings):
            for adapter, expected in planned:
                for edit in edits:
                    edit.validate()
                result = _configure(
                    adapter,
                    ConfigureRequest(
                        launch_directory, directory, dict(environment), executable, False
                    ),
                )
                if isinstance(result, Unsupported):
                    raise GitHarnessError(
                        "unsupported", "configuration became unsupported", ExitCode.UNSUPPORTED
                    )
                actual = _result(result, reserved, set(), directory)
                if actual != expected:
                    raise conflict("adapter configuration changed after preflight")
            for edit in edits:
                edit.apply()
    changes = tuple(ConfigurationChange(edit.path, edit.action, "") for edit in edits)
    changes += tuple(change for _, result in planned for change in result.changes)
    warnings = (
        f"Hooks use installed git-harness {__version__} via {executable[0]}; "
        "same-location upgrades preserve callback commands. Native trust/approval remains manual.",
        *instruction_warnings,
        *(warning for _, result in planned for warning in result.warnings),
    )
    actions = tuple(
        dict.fromkeys(
            (
                *instruction_warnings,
                *(action for _, result in planned for action in result.setup_actions),
            )
        )
    )
    return ConfigureResult(changes, warnings, actions)


def print_setup(result):
    for change in result.changes:
        suffix = f"; {change.description}" if change.description else ""
        print(f"{change.action}: {change.path}{suffix}")
    for action in result.setup_actions:
        print(action)


class ConfigCommand:
    name = "config"
    description = "Plan and install local integration configuration."

    def configure(self, parser: ArgumentParser) -> None:
        parser.set_defaults(_harness_selected=False)
        parser.add_argument(
            "--config-dir",
            type=nonempty,
            default=DEFAULTS.config_dir,
            help="native integration directory; common cleanup/ignore use the launch directory",
        )
        parser.add_argument(
            "--harness",
            choices=harness_names(),
            action=SelectHarness,
            default=harness_names(),
            help="select a harness; repeatable, all supported by default",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            default=DEFAULTS.flag,
            help="show changes without writing",
        )

    def execute(self, args: Namespace) -> int:
        selected = tuple(dict.fromkeys(args.harness))
        if not args._harness_selected:
            selected = tuple(
                name
                for name in selected
                if Capability.CONFIGURE in HARNESSES[name].capabilities.supported
            )
        if not selected:
            raise GitHarnessError(
                "unsupported", "no harness has verified configuration support", ExitCode.UNSUPPORTED
            )
        result = configure_selected(
            args.launch_directory,
            args.config_dir,
            dict(os.environ),
            args.environment,
            selected,
            dry_run=args.dry_run,
        )
        if not args.quiet:
            if args.dry_run or args.verbose:
                print_setup(result)
            else:
                print(f"Configuration ready: {len(result.changes)} file(s) checked.")
                for action in result.setup_actions:
                    print(action)
        for warning in result.warnings:
            warn(f"warning: {warning}")
        return ExitCode.SUCCESS
