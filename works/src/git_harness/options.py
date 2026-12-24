"""Shared parser declarations; services and harnesses never import this module."""

from argparse import SUPPRESS, Action, ArgumentParser, Namespace
from contextlib import contextmanager

from .defaults import DEFAULTS
from .validation import duration, nonempty, unavailable_duration


class SelectHarness(Action):
    """Repeatable selection replaces the all-harness default on first use."""

    def __call__(self, parser, namespace: Namespace, values, option_string=None):
        setattr(namespace, f"_{self.dest}_selected", True)
        previous = getattr(namespace, self.dest)
        if previous is self.default:
            previous = ()
        setattr(namespace, self.dest, (*previous, values))


def add_worker_options(parser: ArgumentParser) -> None:
    saved = parser.add_mutually_exclusive_group()
    saved.add_argument(
        "--save",
        action="store_true",
        default=DEFAULTS.flag,
        help="save named definition and start; requires --name",
    )
    saved.add_argument(
        "--remove",
        type=nonempty,
        default=DEFAULTS.automatic,
        help="stop and remove the named saved definition",
    )
    parser.add_argument("--worker-bootstrap", type=nonempty, default=None, help=SUPPRESS)
    parser.add_argument(
        "--name",
        type=nonempty,
        default=DEFAULTS.automatic,
        help="optional display name; required saved-definition name with --save",
    )
    parser.add_argument(
        "--background",
        "-b",
        action="store_true",
        default=DEFAULTS.flag,
        help="detach after worker initialization; foreground by default",
    )
    parser.add_argument(
        "--log-file",
        type=nonempty,
        default=DEFAULTS.automatic,
        help="append a persistent log; none by default",
    )
    parser.add_argument(
        "--check-interval",
        type=duration,
        default=DEFAULTS.check_interval,
        help="availability polling interval",
    )
    parser.add_argument(
        "--unavailable-timeout",
        type=unavailable_duration,
        default=DEFAULTS.unavailable_timeout,
        help="confirmed-offline budget; 0 immediately, never indefinitely",
    )
    parser.add_argument(
        "--message",
        type=nonempty,
        default=DEFAULTS.automatic,
        help="optional text included in the event; omitted by default",
    )


def validate_remove_options(args: Namespace) -> None:
    """Only operational target/timeout/verbosity options accompany removal."""
    allowed = {
        "--target",
        "--timeout",
        "--verbose",
        "-v",
        "--quiet",
        "-q",
        "--remove",
        "--help",
        "-h",
    }
    # argparse already validates argument values. Inspect only explicitly supplied
    # option names so even an explicit execution default is rejected.
    for value in args.application_arguments[1:]:
        if value.startswith("-") and value.partition("=")[0] not in allowed:
            raise ValueError("--remove does not accept execution options")


def trigger_definition(args: Namespace, kind: str, recipient):
    """Serialize only typed execution options, resolving shell paths once."""
    import os
    from pathlib import Path

    from .triggers import validate_definition

    def relative(value):
        path = Path(value)
        return Path(
            os.path.relpath(
                (path if path.is_absolute() else args.launch_directory / path).resolve(), recipient
            )
        ).as_posix()

    result = {
        "check_interval": args.check_interval,
        "unavailable_timeout": args.unavailable_timeout,
        "timeout": args.timeout,
        "message": args.message,
        "log_file": relative(args.log_file) if args.log_file else None,
    }
    if kind == "watchers":
        result.update(
            path=sorted({relative(value) for value in args.path}),
            ignore=sorted({relative(value) for value in args.ignore}),
            events=sorted(set(args.events)),
            debounce=args.debounce if args.inactive_for is None else duration(DEFAULTS.debounce),
            max_wait=args.max_wait if args.inactive_for is None else duration(DEFAULTS.max_wait),
            inactive_for=args.inactive_for,
        )
    else:
        result.update(cron=args.cron, every=args.every, timezone=args.timezone)
    return validate_definition(kind, result)


@contextmanager
def saved_start(definition):
    """Report saved-but-unconfirmed startup without changing a later worker error."""
    from .errors import ExitCode, GitHarnessError

    started = False

    def mark_started():
        nonlocal started
        started = True

    try:
        yield mark_started
    except (GitHarnessError, OSError) as error:
        if definition is None or started:
            raise
        code = error.code if isinstance(error, GitHarnessError) else "operation_failed"
        status = error.exit_code if isinstance(error, GitHarnessError) else ExitCode.FAILURE
        detail = (
            str(error)
            if isinstance(error, GitHarnessError)
            else "operating system operation failed"
        )
        raise GitHarnessError(
            code,
            "definition saved; worker startup not confirmed: " + detail,
            status,
            user_message=(
                f"Trigger {definition['name']} saved, but startup was not confirmed. "
                "Check existing workers before starting it again."
            ),
        ) from error
