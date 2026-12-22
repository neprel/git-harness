"""Actual CLI/SDK subprocess with one owned synthetic adapter; never native clients."""

import json
import os
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from git_harness.cli import main  # noqa: E402
from git_harness.delivery import DeliveryResult, DeliveryStatus  # noqa: E402
from git_harness.harnesses import HARNESSES  # noqa: E402
from git_harness.harnesses.base import Activity, LaunchPlan, ProbeResult  # noqa: E402
from git_harness.processes import ProcessIdentity  # noqa: E402
from git_harness.session import NativeSession, RuntimeOwner, process_alive  # noqa: E402
from tests.support.history_harness import HistoryHarness  # noqa: E402

root = Path(os.environ["GIT_HARNESS_MCP_TEST_ROOT"])


class Harness(HistoryHarness):
    def discover(self, request):
        from git_harness.harnesses.base import DiscoverResult

        state = json.loads((root / "owner.json").read_text())
        sid = "owned-synthetic"
        if not self.path(sid).exists():
            self.create(sid)
        owner = RuntimeOwner("", ProcessIdentity(**state), "synthetic-native")
        return DiscoverResult(
            NativeSession("fake", sid, request.launch_directory, owner=owner),
            ("actual owned Python",),
        )

    def probe(self, request):
        alive = (
            request.session.owner is not None
            and process_alive(request.session.owner.process) is True
        )
        return ProbeResult(
            alive,
            Activity.IDLE if alive else Activity.OFFLINE,
            "owned Python state",
            safe_queue=alive,
        )

    def send(self, request):
        with (root / "messages.jsonl").open("a") as stream:
            stream.write(json.dumps({"message": request.message}, ensure_ascii=False) + "\n")
        return DeliveryResult(DeliveryStatus.ACCEPTED, "synthetic admitted", "fake")

    def launch(self, request):
        path = root / (uuid.uuid4().hex + ".json")
        value = {
            "harness": "fake",
            "target": str(request.registration_path),
            "native": str(root / "native"),
            "capture": str(root / "run-capture.json"),
            "keys": [],
            "init": True,
            "duration": 0,
            "exit": 0,
        }
        if (root / "release").exists():
            value["release"] = str(root / "release")
        path.write_text(json.dumps(value))
        return LaunchPlan(
            (
                sys.executable,
                str(Path(__file__).with_name("run_program.py")),
                str(path),
                request.session_id or "new-owned",
            ),
            request.launch_directory,
            dict(request.environment),
        )


HARNESSES["fake"] = Harness("fake", root / "native")
# The facade still executes a separate CLI process; only its test entry knows fake.
from git_harness import mcp_server  # noqa: E402

mcp_server.installed_invocation = lambda: (sys.executable, str(Path(__file__).resolve()))
if len(sys.argv) > 1 and sys.argv[1] != "mcp":
    with (root / "calls.jsonl").open("a") as stream:
        stream.write(json.dumps({"command": sys.argv[1], "arguments": sys.argv[2:]}) + "\n")
if len(sys.argv) > 1 and os.environ.get("GIT_HARNESS_MCP_TEST_WAIT") == sys.argv[1]:
    import signal

    from git_harness.session import atomic_json

    atomic_json(root / "inflight.json", {"pid": os.getpid()})
    signal.pause()
raise SystemExit(main())
