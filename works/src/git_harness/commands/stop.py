"""Stop owned triggers; preserve the harness and history."""

import json
import os
import sys
from argparse import SUPPRESS, ArgumentParser, Namespace
from dataclasses import replace

from ..defaults import DEFAULTS
from ..errors import ExitCode
from ..harnesses import HARNESSES, harness_names
from ..processes import stop_workers
from ..session import discover_session, invalid, resolve_target
from ..validation import nonempty


class StopCommand:
    name = "stop"
    description = "Stop owned triggers; preserve the harness and history."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--agent-id",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="expected owner label; no filter by default",
        )
        parser.add_argument(
            "--session",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="expected native ID; no filter by default",
        )
        parser.add_argument(
            "--watcher",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="watcher ID or exact name; all owned triggers if neither selector is set",
        )
        parser.add_argument(
            "--timer",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="timer ID or exact name; all owned triggers if neither selector is set",
        )
        parser.add_argument(
            "--hook", choices=harness_names(), default=DEFAULTS.automatic, help=SUPPRESS
        )

    def execute(self, args: Namespace) -> int:
        target = resolve_target(args.target, args.launch_directory, args.environment)
        expected_owner = None
        expected_enrollment = None
        if args.hook:
            if args.agent_id is None or args.session is None:
                raise invalid("stop hook requires expected agent and native session IDs")
            try:
                payload = json.load(sys.stdin)
                if not isinstance(payload, dict):
                    raise ValueError
            except (ValueError, UnicodeError) as exc:
                raise invalid("hook input must be a JSON object") from exc
            native = discover_session(
                target,
                HARNESSES,
                dict(os.environ),
                hook=args.hook,
                session_id=args.session,
                hook_payload=payload,
            )
            if native.enrollment is not None:
                from ..activation import runtime_owner

                expected_enrollment = native.enrollment
                expected_owner = runtime_owner(expected_enrollment)
                if (
                    native.owner != expected_owner
                    or expected_owner.agent_id != args.agent_id
                    or expected_enrollment.owner.key.session_id != args.session
                ):
                    raise invalid("stop hook captured binding does not match expected owner")
            else:
                expected_owner = replace(native.owner, agent_id=args.agent_id)
        stopped = stop_workers(
            target,
            args.timeout,
            watcher=args.watcher,
            timer=args.timer,
            agent_id=args.agent_id,
            session_id=args.session,
            expected_owner=expected_owner,
            expected_enrollment=expected_enrollment,
            adapters=HARNESSES,
        )
        if not args.quiet:
            print(f"{target.path}: stopped {len(stopped)} trigger(s)")
        return ExitCode.SUCCESS
