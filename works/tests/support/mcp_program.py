"""Actual CLI/SDK subprocess with one owned synthetic adapter; never native clients."""

import json
import os
import sys
import uuid
from pathlib import Path

import psutil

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
        from git_harness.harnesses.base import Capability, DiscoverResult, Unsupported

        if (
            request.launch_process is not None
            or request.session_id == "new-owned"
            or getattr(self, "launched", None) is not None
        ):
            identity = request.launch_process or getattr(self, "observed", None)
            launched = getattr(self, "launched", None)
            predicate = "unbound"

            def matches(label, accepted):
                nonlocal predicate
                if not accepted:
                    predicate = label
                return accepted

            if identity is not None and launched is not None:
                argv, core = launched
                try:
                    process, parent = psutil.Process(identity.pid), psutil.Process(core.pid)
                    actual = tuple(process.cmdline())
                    image = parent.exe()
                    plan = json.loads(Path(argv[2]).read_bytes())
                    if (
                        matches("birth", process.create_time() == identity.created_at)
                        and matches("parent", process.ppid() == core.pid == os.getpid())
                        and matches("parent_birth", parent.create_time() == core.created_at)
                        and matches("uid", process.uids().real == os.getuid())
                        and matches("image", Path(process.exe()).samefile(image))
                        and matches("entry_length", len(actual) == len(argv))
                        and matches("argv0", actual[0] in {argv[0], image})
                        and matches("entry", actual[1:] == argv[1:])
                        and matches("cwd", process.cwd() == str(request.launch_directory))
                        and matches(
                            "home", process.environ().get("HOME") == request.environment.get("HOME")
                        )
                        and matches(
                            "root", process.environ().get("GIT_HARNESS_MCP_TEST_ROOT") == str(root)
                        )
                        and matches("target", plan["target"] == str(request.registration_path))
                        and matches("harness", plan["harness"] == "fake")
                        and matches("native_path", plan["native"] == str(root / "native"))
                        and matches("sid", request.session_id in (None, argv[3]))
                        and matches("birth_recheck", process.create_time() == identity.created_at)
                        and matches("entry_recheck", tuple(process.cmdline()) == actual)
                        and matches("image_recheck", Path(process.exe()).samefile(image))
                        and matches("parent_recheck", process.ppid() == core.pid)
                        and matches("parent_birth_recheck", parent.create_time() == core.created_at)
                    ):
                        self.observed = identity
                        return DiscoverResult(
                            NativeSession(
                                "fake",
                                argv[3],
                                request.launch_directory,
                                owner=RuntimeOwner("", identity),
                            ),
                            ("actual owned window child and complete entry arguments",),
                        )
                except (OSError, ValueError, KeyError, psutil.Error) as error:
                    category = type(error).__name__
                    if category not in {
                        "NoSuchProcess",
                        "AccessDenied",
                        "ZombieProcess",
                        "FileNotFoundError",
                        "PermissionError",
                    }:
                        category = next(
                            kind.__name__
                            for kind in (OSError, ValueError, KeyError, psutil.Error)
                            if isinstance(error, kind)
                        )
                    predicate = "observation_" + category
            return Unsupported(
                Capability.DISCOVER, "owned window child is not current [" + predicate + "]"
            )

        state = json.loads((root / "owner.json").read_text())
        sid = "owned-synthetic"
        if not self.path(sid).exists():
            self.create(sid)
        owner = RuntimeOwner("", ProcessIdentity(**state))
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
        plan = LaunchPlan(
            (
                sys.executable,
                str(Path(__file__).with_name("run_program.py")),
                str(path),
                request.session_id or "new-owned",
            ),
            request.launch_directory,
            dict(request.environment),
        )
        core = psutil.Process()
        self.launched = (plan.argv, ProcessIdentity(core.pid, core.create_time()))
        return plan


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
