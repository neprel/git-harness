"""Disposable worker executable for shared lifecycle tests; no harness/inference."""

import argparse
import json
import signal
import sys
import time
from dataclasses import asdict
from pathlib import Path

from git_harness.processes import ProcessIdentity, WorkerSpec, worker, worker_is_current
from git_harness.session import NativeSession, RuntimeOwner, Target


def native_arguments(native):
    """Pass only the caller's captured synthetic recipient, never read a GH owner."""
    if native.owner is None:
        raise ValueError("synthetic worker needs its caller's captured Native process")
    capture = {
        "agent_id": native.owner.agent_id,
        "process": asdict(native.owner.process),
        "harness": native.harness,
        "session_id": native.session_id,
        "launch_directory": str(native.launch_directory),
        "endpoints": {
            key: value
            for key, value in native.endpoints.items()
            if key in {"socket", "url", "api_address"}
        },
    }
    return ("--native-capture", json.dumps(capture, sort_keys=True, separators=(",", ":")))


def native_from_capture(capture):
    """Decode the same frozen TEST recipient passed by native_arguments."""
    owner = RuntimeOwner(capture["agent_id"], ProcessIdentity(**capture["process"]))
    return NativeSession(
        capture["harness"],
        capture["session_id"],
        Path(capture["launch_directory"]),
        capture["endpoints"],
        owner=owner,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--native-capture", required=True)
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
    native = native_from_capture(json.loads(args.native_capture))
    target = Target(args.target, native.launch_directory)
    spec = WorkerSpec(
        target,
        args.kind,
        native.owner,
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
