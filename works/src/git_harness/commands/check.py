"""Inspect session availability without inference."""

import json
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
        elif not args.quiet:
            print(
                f"{report['target']}: {report['agent_id']} {report['harness']} "
                f"{report['session_id']} {report['status']}"
            )
            if report.get("reason"):
                print(report["reason"])
            for kind in ("watchers", "timers"):
                for worker in report[kind]:
                    print(
                        f"{kind}: {worker['id']} {worker.get('name', '')} "
                        f"PID {worker.get('pid', '?')} {worker['status']}"
                    )
                    if args.verbose:
                        print(json.dumps(worker, ensure_ascii=False, sort_keys=True))
            for kind, saved in report.get("saved_triggers", {}).items():
                for definition in saved:
                    print(f"saved {kind}: {definition['name']} {definition['status']}")
        if report["available"] is None:
            return ExitCode.UNCERTAIN
        return ExitCode.SUCCESS if report["available"] else ExitCode.UNAVAILABLE
