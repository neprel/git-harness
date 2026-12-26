"""Send scheduled notifications to a target."""

import sys
from argparse import ArgumentParser, Namespace
from pathlib import Path

from ..defaults import DEFAULTS
from ..errors import ExitCode
from ..harnesses import HARNESSES
from ..options import add_worker_options, saved_start, trigger_definition, validate_remove_options
from ..presentation import worker_message
from ..processes import (
    WorkerSession,
    WorkerSpec,
    foreground_arguments,
    public_invocation,
    run_foreground,
    start_background,
)
from ..session import current_session, invalid, read_registration, resolve_target
from ..timers import TimerRuntime, settings_from_args
from ..validation import cron_expression, duration, timezone


class TimerCommand:
    name = "timer"
    description = "Send scheduled notifications to a target."

    def configure(self, parser: ArgumentParser) -> None:
        schedule = parser.add_mutually_exclusive_group()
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
        target = resolve_target(args.target, args.launch_directory, args.environment)
        if args.remove is not None:
            from ..triggers import remove

            try:
                validate_remove_options(args)
            except ValueError as error:
                raise invalid(str(error)) from error
            changed = remove(target, "timers", args.remove, args.timeout)
            if not args.quiet:
                print(f"timers: {args.remove} {'removed' if changed else 'not saved'}")
            return ExitCode.SUCCESS
        if args.cron is None and args.every is None:
            raise invalid("exactly one of --cron and --every is required")
        if args.save and args.name is None:
            raise invalid("--save requires --name")
        settings = settings_from_args(args)
        log_file = (args.launch_directory / args.log_file).absolute() if args.log_file else None
        data = read_registration(target)
        native = current_session(target, HARNESSES, args.timeout, data=data)
        owner = native.owner
        definition = None
        existing = None
        if args.save:
            from ..triggers import require_definition, save

            recipient = native.launch_directory
            configuration = trigger_definition(args, "timers", recipient)
            definition = {"name": args.name, "configuration": configuration}
            if args.worker_bootstrap is None:
                existing = save(
                    target, "timers", args.name, configuration, owner, args.timeout, native=native
                )
            else:
                require_definition(target, "timers", definition)
        if existing is not None:
            if not args.quiet:
                print(worker_message("timers", args.name, existing["id"], existing=True))
            return ExitCode.SUCCESS
        invocation = tuple(sys.orig_argv)
        spec = WorkerSpec(
            target,
            "timers",
            owner,
            settings.configuration(),
            public_invocation(invocation),
            args.name,
            definition,
            native,
        )
        if args.background:
            child = foreground_arguments(invocation, args.application_arguments)
            with saved_start(definition):
                report = start_background(
                    spec, child, args.timeout, log_file=log_file, cwd=args.launch_directory
                )
            if not args.quiet:
                print(
                    worker_message(
                        "timers",
                        report["record"].get("name"),
                        report["id"],
                        existing=report.get("duplicate", False),
                    )
                )
            if args.verbose:
                print(f"worker {report['id']} PID {report['record']['pid']}")
            return ExitCode.SUCCESS
        session = WorkerSession(spec, HARNESSES, args.timeout, args.unavailable_timeout)
        runtime = TimerRuntime(settings, session, verbose=args.verbose, quiet=args.quiet)
        try:
            with saved_start(definition) as mark_started:

                def run(record):
                    mark_started()
                    runtime.run(record)

                run_foreground(
                    spec,
                    runtime.initialize,
                    runtime.run if definition is None else run,
                    timeout=args.timeout,
                    bootstrap=Path(args.worker_bootstrap) if args.worker_bootstrap else None,
                    quiet=args.quiet,
                    verbose=args.verbose,
                    adapters=HARNESSES,
                    log_file=log_file if args.worker_bootstrap is None else None,
                )
        finally:
            session.finish()
        return ExitCode.SUCCESS
