"""Checkpoint portable history or prepare a native session."""

import json
import os
import sys
from argparse import SUPPRESS, ArgumentParser, Namespace

from ..defaults import DEFAULTS
from ..diagnostics import warn
from ..errors import ExitCode, GitHarnessError
from ..harnesses import HARNESSES, harness_names
from ..history import HistoryStore, SourceIdentity, SyncRequest, synchronize
from ..presentation import sync_message
from ..session import discover_session, invalid, resolve_target
from ..validation import nonempty


class SyncCommand:
    name = "sync"
    description = "Checkpoint portable history or prepare a native session."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--harness",
            choices=harness_names(),
            default=DEFAULTS.automatic,
            help="current or most recently used harness if omitted",
        )
        parser.add_argument(
            "--session",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="saved native ID for the applicable harness if omitted",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            default=DEFAULTS.flag,
            help="show changes without writing",
        )
        parser.add_argument(
            "--json",
            action="store_true",
            default=DEFAULTS.flag,
            help="print machine-readable results",
        )
        parser.add_argument(
            "--hook", choices=harness_names(), default=DEFAULTS.automatic, help=SUPPRESS
        )

    def execute(self, args: Namespace) -> int:
        target = resolve_target(args.target, args.launch_directory, args.environment)
        store = HistoryStore(target, args.environment)
        environment = dict(os.environ)
        expected_owner = expected_source = None
        if args.hook and (store.index_path.exists() or store.journal.exists()):
            try:
                payload = json.load(sys.stdin)
                if not isinstance(payload, dict):
                    raise ValueError
            except (ValueError, UnicodeError) as error:
                raise invalid("hook input must be a JSON object") from error
            native = discover_session(
                target,
                HARNESSES,
                environment,
                harness=args.harness,
                session_id=args.session,
                hook=args.hook,
                hook_payload=payload,
            )
            if native.owner is None or not native.owner.agent_id:
                raise GitHarnessError(
                    "uncertain_owner", "sync hook lacks an expected agent label", ExitCode.UNCERTAIN
                )
            expected_owner = native.owner
            expected_source = SourceIdentity(native.harness, native.session_id)
        result = synchronize(
            store,
            HARNESSES,
            environment,
            SyncRequest(
                args.timeout,
                args.harness,
                args.session,
                args.dry_run,
                not bool(args.hook),
                expected_owner,
                expected_source,
                require_owner=bool(args.hook),
            ),
            warning=lambda message: warn(f"warning: {message}"),
        )
        if args.json:
            print(json.dumps(result.public(), ensure_ascii=False, sort_keys=True))
        elif not args.quiet:
            source = (
                f"{result.source.harness}/{result.source.session_id}" if result.source else "none"
            )
            destination_id = result.target_session_id or (
                "new session required" if result.would_materialize else "none"
            )
            destination = f"{result.target_harness}/{destination_id}"
            if args.dry_run or args.verbose or args.hook:
                print(
                    f"{target.path}: {result.direction} {source} -> {destination}; "
                    f"revision {result.revision}, added {result.added_count}"
                )
            else:
                print(sync_message(result.added_count))
            for label, counters in (
                ("source", result.source_losses),
                ("projection", result.projection_losses),
            ):
                if counters:
                    print(
                        f"{label} omissions/transformations: "
                        + (
                            ", ".join(f"{value.reason}={value.count}" for value in counters)
                            if args.verbose or args.dry_run or args.hook
                            else str(sum(value.count for value in counters))
                        )
                    )
        return ExitCode.SUCCESS
