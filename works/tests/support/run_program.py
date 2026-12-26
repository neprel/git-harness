"""Owned synthetic foreground native program; no real harness or provider."""

import json
import os
import sys
import time
from pathlib import Path

# A direct script must also import the test adapter while cwd is the target.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import psutil  # noqa: E402

from git_harness.errors import GitHarnessError  # noqa: E402
from git_harness.processes import ProcessIdentity  # noqa: E402
from git_harness.session import NativeSession, RuntimeOwner, Target, register  # noqa: E402
from tests.support.history_harness import HistoryHarness  # noqa: E402


def main():
    request = json.loads(Path(sys.argv[1]).read_text())
    session_id = sys.argv[2]
    selected = request["harness"]
    target = Target(Path(request["target"]), Path.cwd())
    adapter = HistoryHarness(selected, Path(request["native"]))
    publication_refused = False
    if request["init"]:
        if not adapter.path(session_id).exists():
            adapter.create(session_id)
        process = psutil.Process()
        owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
        adapters = {
            name: HistoryHarness(name, Path(request["native"])) for name in ("alpha", "beta")
        }
        prepare = None
        if request.get("publication_gate"):

            def prepare(native):
                import fcntl

                # This TEST gate pauses after register captured its old descriptor.
                # Reuse the existing capture/release resources; it grants no selection.
                Path(request["capture"]).write_text(json.dumps({"publication_pending": True}))
                with Path(request["release"]).open("rb") as release:
                    fcntl.flock(release, fcntl.LOCK_SH)
                return native

        try:
            register(
                target,
                NativeSession(selected, session_id, Path.cwd(), owner=owner),
                adapter,
                1,
                adapters=adapters,
                _prepare_session=prepare,
            )
        except GitHarnessError as error:
            if error.code != "owner_changed":
                raise
            # A refused optional hook must not crash the simulated Native UI.
            # Do not retry or claim publication; the parent validates selection.
            publication_refused = True
            print("synthetic Native callback publication refused", file=sys.stderr)
    Path(request["capture"]).write_text(
        json.dumps(
            {
                **({"publication_refused": True} if publication_refused else {}),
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
