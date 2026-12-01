"""Send scheduled notifications to a target."""

import sys
from argparse import ArgumentParser, Namespace
from pathlib import Path

from ..activation import binding
from ..defaults import DEFAULTS
from ..errors import ExitCode, GitHarnessError
from ..harnesses import HARNESSES
from ..options import add_worker_options
from ..processes import (
    WorkerSession,
    WorkerSpec,
    public_invocation,
    run_foreground,
    start_background,
)
from ..session import invalid, read_registration, registered_owner, resolve_target
from ..timers import TimerRuntime, settings_from_args
from ..validation import cron_expression, duration, timezone


class TimerCommand:
    name = "timer"
    description = "Send scheduled notifications to a target."

    def configure(self, parser: ArgumentParser) -> None:
        schedule = parser.add_mutually_exclusive_group(required=True)
        schedule.add_argument(
            "--cron",
            type=cron_expression,
            default=DEFAULTS.automatic,
            help="five-field cron expression; exactly one schedule is required",
        )
        schedule.add_argument(
            "--every",
            type=duration,
            default=DEFAULTS.automatic,
            help="positive interval; first tick after one interval",
        )
        parser.add_argument(
            "--timezone",
            type=timezone,
            default=DEFAULTS.automatic,
            help="IANA zone; system local for cron if omitted, ignored for intervals",
        )
        add_worker_options(parser)

    def execute(self, args: Namespace) -> int:
        if args.worker_bootstrap is not None and args.background:
            raise invalid("a worker bootstrap cannot start another background worker")
        settings = settings_from_args(args)
        log_file = (args.launch_directory / args.log_file).absolute() if args.log_file else None
        target = resolve_target(args.target, args.launch_directory, args.environment)
        data = read_registration(target)
        owner, alive = registered_owner(target, data)
        if owner is None or alive is not True:
            raise GitHarnessError(
                "owner_changed", "timer runtime ownership is unverified", ExitCode.CONFLICT
            )
        invocation = tuple(sys.orig_argv)
        spec = WorkerSpec(
            target,
            "timers",
            owner,
            settings.configuration(),
            public_invocation(invocation),
            args.name,
            enrollment=binding(target, data),
        )
        if args.background:
            child = tuple(value for value in invocation[1:] if value not in {"-b", "--background"})
            report = start_background(
                spec, child, args.timeout, log_file=log_file, cwd=args.launch_directory
            )
            if not args.quiet:
                print(
                    f"timers: {report['id']} {report['record'].get('name', '')} "
                    f"PID {report['record']['pid']}"
                )
            return ExitCode.SUCCESS
        session = WorkerSession(spec, HARNESSES, args.timeout, args.unavailable_timeout)
        runtime = TimerRuntime(settings, session, verbose=args.verbose, quiet=args.quiet)
        try:
            run_foreground(
                spec,
                runtime.initialize,
                runtime.run,
                timeout=args.timeout,
                bootstrap=Path(args.worker_bootstrap) if args.worker_bootstrap else None,
                quiet=args.quiet,
                adapters=HARNESSES,
                log_file=log_file if args.worker_bootstrap is None else None,
            )
        finally:
            session.finish()
        return ExitCode.SUCCESS
