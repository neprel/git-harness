"""Register a verified native session."""

import json
import os
import sys
from argparse import SUPPRESS, ArgumentParser, Namespace
from dataclasses import replace

from ..defaults import DEFAULTS
from ..errors import ExitCode
from ..harnesses import HARNESSES, harness_names
from ..session import discover_session, invalid, register, resolve_target
from ..tmux import TmuxTransport
from ..validation import nonempty


class InitCommand:
    name = "init"
    description = "Register a verified native session."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--harness",
            choices=harness_names(),
            default=DEFAULTS.automatic,
            help="verified current harness if omitted",
        )
        parser.add_argument(
            "--session",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="verified current native ID if omitted",
        )
        parser.add_argument(
            "--tmux-pane",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="verified current pane if omitted",
        )
        parser.add_argument(
            "--tmux-socket",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="verified current server socket if omitted",
        )
        parser.add_argument(
            "--no-tmux", action="store_true", default=DEFAULTS.flag, help="disable tmux discovery"
        )
        parser.add_argument("--enrollment-json", action="store_true", help=SUPPRESS)
        parser.add_argument(
            "--hook", choices=harness_names(), default=DEFAULTS.automatic, help=SUPPRESS
        )

    def execute(self, args: Namespace) -> int:
        target = resolve_target(args.target, args.launch_directory, args.environment, create=True)
        endpoints = {}
        native_endpoints = {}
        for name in HARNESSES:
            native_endpoints[name] = {}
            for kind in ("socket", "url"):
                value = getattr(args, f"{name}_{kind}", None)
                if value is not None:
                    native_endpoints[name][kind] = value
        if args.tmux_socket and not args.tmux_pane:
            raise invalid("tmux socket requires a pane ID")
        if args.tmux_pane:
            endpoints["tmux_pane_id"] = args.tmux_pane
            if args.tmux_socket:
                endpoints["tmux_socket"] = args.tmux_socket
        payload = None
        if args.hook:
            try:
                payload = json.load(sys.stdin)
                if not isinstance(payload, dict):
                    raise ValueError
            except (ValueError, UnicodeError) as exc:
                raise invalid("hook input must be a JSON object") from exc
        session = discover_session(
            target,
            HARNESSES,
            dict(os.environ),
            harness=args.harness,
            session_id=args.session,
            endpoints=endpoints,
            native_endpoints=native_endpoints,
            hook=args.hook,
            hook_payload=payload,
            no_tmux=args.no_tmux,
        )
        if not args.no_tmux and not args.tmux_pane and "tmux_pane_id" not in session.endpoints:
            discovered = TmuxTransport().discover_current(session, dict(os.environ), args.timeout)
            session = replace(session, endpoints={**session.endpoints, **discovered})
        if args.enrollment_json and session.invocation is None:
            from ..errors import GitHarnessError

            raise GitHarnessError(
                "unsupported",
                "enrollment reply requires verified native invocation",
                ExitCode.UNSUPPORTED,
            )
        receipt = register(
            target,
            session,
            HARNESSES[session.harness],
            args.timeout,
            adapters=HARNESSES,
            return_receipt=True,
        )
        data = receipt.descriptor
        if session.invocation is not None:
            from dataclasses import asdict

            print(
                json.dumps(
                    {
                        "committed": True,
                        "invocation_id": session.invocation.invocation_id,
                        "enrollment": asdict(receipt.enrollment),
                        "descriptor": data,
                    },
                    sort_keys=True,
                )
            )
        elif not args.quiet:
            print(f"{target.path}: {data['agent_id']}")
        return ExitCode.SUCCESS
