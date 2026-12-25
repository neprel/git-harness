"""Plan, start or resume a target harness."""

import os
import shlex
import sys
from argparse import ArgumentParser, Namespace

from ..defaults import DEFAULTS
from ..diagnostics import run_with_diagnostics, warn
from ..errors import ExitCode, GitHarnessError
from ..harnesses import HARNESSES, harness_names
from ..history import HistoryStore
from ..launch import confirm_running, interactive, prepare
from ..session import read_registration, resolve_target
from .config import configure_selected, print_setup


def select_harness(explicit, saved, *, preview=False):
    """Choose once; preview and noninteractive execution never read terminal input."""
    selected = explicit or (saved["harness"] if saved else None)
    if selected is None and not preview and sys.stdin.isatty() and sys.stdout.isatty():
        print("Choose an agent: " + ", ".join(harness_names()), file=sys.stderr)
        try:
            selected = input("Agent: ").strip()
        except (EOFError, KeyboardInterrupt):
            selected = None
    if selected not in HARNESSES:
        raise GitHarnessError(
            "harness_required" if not selected else "unsupported",
            "choose a supported harness with --harness",
            ExitCode.INVALID if not selected else ExitCode.UNSUPPORTED,
            user_message="Choose an agent with --harness for this target.",
        )
    return selected


class RunCommand:
    name = "run"
    description = "Plan, start or resume a target harness."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--harness",
            choices=harness_names(),
            default=DEFAULTS.automatic,
            help="saved harness if omitted; choose interactively for a new target",
        )
        parser.add_argument(
            "--print",
            dest="print_only",
            action="store_true",
            default=DEFAULTS.flag,
            help="print the launch plan without writing or launching",
        )

    def execute(self, args: Namespace) -> int:
        target = resolve_target(args.target, args.launch_directory, args.environment, create=True)
        store = HistoryStore(target, args.environment)
        environment = dict(os.environ)
        data = read_registration(target) if target.path.exists() else None
        selected = select_harness(args.harness, data, preview=args.print_only)

        def setup(dry_run):
            return configure_selected(
                target.launch_directory,
                target.launch_directory,
                environment,
                args.environment,
                (selected,),
                dry_run=dry_run,
            )

        def warning(message):
            warn(f"warning: {message}")

        if args.print_only:
            result = setup(True)
            if not args.quiet:
                print_setup(result)
            _, prepared = prepare(
                target,
                store,
                HARNESSES,
                environment,
                selected,
                args.timeout,
                preview=True,
                warning=warning,
            )
            if prepared.migration:
                print(
                    f"materialize revision {prepared.revision} into a new "
                    f"{prepared.harness} session"
                )
                print(
                    f"launch {prepared.harness} with the verified returned native ID "
                    f"in {target.launch_directory}"
                )
            else:
                print(f"cwd: {prepared.plan.cwd}")
                print(shlex.join(prepared.plan.argv))
            return ExitCode.SUCCESS

        def launch():
            if not confirm_running(target, HARNESSES, environment, args.timeout):
                return ExitCode.SUCCESS
            result = setup(False)
            for action in result.setup_actions:
                print(action, file=sys.stderr)
            for message in result.warnings:
                warning(message)
            return interactive(
                target, store, HARNESSES, environment, selected, args.timeout, warning=warning
            )

        return run_with_diagnostics(
            target,
            launch,
            warning=(lambda message: print(message, file=sys.stderr)) if args.verbose else None,
        )
