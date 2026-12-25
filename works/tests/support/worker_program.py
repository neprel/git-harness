"""Disposable worker executable for shared lifecycle tests; no harness/inference."""

import argparse
import json
import signal
import sys
import time
from pathlib import Path

from git_harness.processes import WorkerSpec, worker, worker_is_current
from git_harness.session import NativeSession, Target, read_registration, registered_owner


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--kind", choices=("watchers", "timers"), default="watchers")
    parser.add_argument("--configuration", default='{"path":["tasks/**"]}')
    parser.add_argument("--name")
    parser.add_argument("--worker-bootstrap", type=Path)
    parser.add_argument("--delay", type=float, default=0)
    parser.add_argument("--ignore-term", action="store_true")
    parser.add_argument("--fail-init", action="store_true")
    parser.add_argument("--wait-bootstrap-removal", action="store_true")
    args = parser.parse_args()
    if args.wait_bootstrap_removal:
        from git_harness import session

        original_replace = session.os.replace

        def replace(source, destination):
            original_replace(source, destination)
            if Path(destination) == args.worker_bootstrap:
                while args.worker_bootstrap.parent.exists():
                    time.sleep(0.001)

        session.os.replace = replace
    if args.ignore_term:
        signal.signal(signal.SIGTERM, lambda *args: None)
    target = Target(args.target, Path.cwd())
    data = read_registration(target)
    owner, _ = registered_owner(target, data)
    record = data[data["harness"]]
    native = NativeSession(
        data["harness"], record["session_id"], Path.cwd(),
        {key: value for key, value in record.items() if key != "session_id"}, owner=owner,
    )
    spec = WorkerSpec(
        target,
        args.kind,
        owner,
        json.loads(args.configuration),
        (sys.executable, *sys.argv),
        args.name,
        native=native,
    )

    def initialize():
        time.sleep(args.delay)
        if args.fail_init:
            raise RuntimeError("synthetic initialization failure")

    with worker(spec, initialize, bootstrap=args.worker_bootstrap) as (record, duplicate):
        print(
            json.dumps({"id": record.identifier, "pid": record.pid, "duplicate": duplicate}),
            flush=True,
        )
        if not duplicate:
            while worker_is_current(spec):
                time.sleep(0.01)


if __name__ == "__main__":
    main()
