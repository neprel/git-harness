"""Owned synthetic foreground native program; no real harness or provider."""

import json
import os
import sys
import time
from pathlib import Path

# A direct script must also import the test adapter while cwd is the target.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import psutil  # noqa: E402

from git_harness.processes import ProcessIdentity  # noqa: E402
from git_harness.session import NativeSession, RuntimeOwner, Target, register  # noqa: E402
from tests.support.history_harness import HistoryHarness  # noqa: E402


def main():
    request = json.loads(Path(sys.argv[1]).read_text())
    session_id = sys.argv[2]
    selected = request["harness"]
    target = Target(Path(request["target"]), Path.cwd())
    adapter = HistoryHarness(selected, Path(request["native"]))
    if request["init"]:
        if not adapter.path(session_id).exists():
            adapter.create(session_id)
        process = psutil.Process()
        owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "owned-child")
        adapters = {
            name: HistoryHarness(name, Path(request["native"])) for name in ("alpha", "beta")
        }
        register(
            target,
            NativeSession(selected, session_id, Path.cwd(), owner=owner),
            adapter,
            1,
            adapters=adapters,
        )
    Path(request["capture"]).write_text(
        json.dumps(
            {
                "cwd": str(Path.cwd()),
                "session_id": session_id,
                "environment": {key: os.environ.get(key) for key in request["keys"]},
            }
        )
    )
    if request.get("release"):
        import fcntl

        # The owning test holds this independent gate until its concurrent
        # launch observation is complete; no elapsed sleep establishes overlap.
        with Path(request["release"]).open("rb") as release:
            fcntl.flock(release, fcntl.LOCK_SH)
    time.sleep(request["duration"])
    if request.get("signal"):
        import signal

        os.kill(os.getpid(), signal.SIGTERM)
    return request["exit"]


if __name__ == "__main__":
    raise SystemExit(main())
