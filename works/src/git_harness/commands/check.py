"""Inspect session availability without inference."""

import json
import sys
from argparse import ArgumentParser, Namespace

from ..defaults import DEFAULTS
from ..errors import ExitCode
from ..harnesses import HARNESSES
from ..session import check_registration, resolve_target


class CheckCommand:
    name = "check"
    description = "Inspect session availability without inference."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--json",
            action="store_true",
            default=DEFAULTS.flag,
            help="print machine-readable results",
        )

    def execute(self, args: Namespace) -> int:
        target = resolve_target(args.target, args.launch_directory, args.environment)
        report = check_registration(target, HARNESSES, args.timeout, args.environment)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, sort_keys=True))
        elif not args.quiet or report["available"] is not True:
            stream = sys.stdout if report["available"] is True else sys.stderr
            action = (
                " Start it in the target directory."
                if report["available"] is False
                else " Check that it is running and connected."
                if report["available"] is None
                else ""
            )
            print(f"Agent {report['agent_id']}: {report['status']}.{action}", file=stream)
            if report["status"] == "busy":
                print(
                    "Finish or interrupt work in the selected conversation before switching.",
                    file=stream,
                )
            if args.verbose:
                print(
                    f"{report['target']}: {report['harness']} "
                    f"{report['session_id']} {report['status']}",
                    file=stream,
                )
                if report.get("reason"):
                    print(report["reason"], file=stream)
            if not args.quiet:
                for kind in ("watchers", "timers"):
                    for worker in report[kind]:
                        print(
                            f"{kind}: {worker['id']} {worker.get('name', '')} {worker['status']}",
                            file=stream,
                        )
                        if args.verbose:
                            print(
                                f"worker {worker['id']} PID {worker.get('pid', '?')}", file=stream
                            )
                for kind, saved in report.get("saved_triggers", {}).items():
                    for definition in saved:
                        print(
                            f"saved {kind}: {definition['name']} {definition['status']}",
                            file=stream,
                        )
        if report["available"] is None:
            return ExitCode.UNCERTAIN
        return ExitCode.SUCCESS if report["available"] else ExitCode.UNAVAILABLE
