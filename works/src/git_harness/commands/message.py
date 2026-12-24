"""Submit text to the current harness."""

import sys
from argparse import ArgumentParser, Namespace

from ..defaults import DEFAULTS
from ..delivery import DeliveryStatus, deliver, delivery_exit, message_payload
from ..harnesses import HARNESSES
from ..presentation import delivery_message
from ..session import invalid, resolve_target
from ..validation import nonempty


class MessageCommand:
    name = "message"
    description = "Submit text to the current harness."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "message",
            nargs="?",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="message text; read stdin if absent",
        )
        parser.add_argument(
            "--from",
            dest="sender",
            type=nonempty,
            default=DEFAULTS.automatic,
            help="registered sender path for reply routing; absent by default",
        )

    def execute(self, args: Namespace) -> int:
        incoming = "" if sys.stdin.isatty() else sys.stdin.read()
        if args.message is not None and incoming:
            raise invalid("provide one message argument or stdin, not both")
        text = args.message if args.message is not None else incoming
        sender = (
            resolve_target(args.sender, args.launch_directory, args.environment)
            if args.sender is not None
            else None
        )
        payload = message_payload(text, sender)
        target = resolve_target(args.target, args.launch_directory, args.environment)
        result = deliver(target, payload, HARNESSES, args.timeout)
        if result.status != DeliveryStatus.ACCEPTED or not args.quiet:
            stream = sys.stdout if result.status == DeliveryStatus.ACCEPTED else sys.stderr
            print(delivery_message(result), file=stream)
            if args.verbose:
                print(
                    f"{result.status}: {target.path} via {result.transport or 'none'}: "
                    f"{result.reason}",
                    file=stream,
                )
        return delivery_exit(result.status)
