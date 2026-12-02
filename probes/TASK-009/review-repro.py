"""Run from exact product works/: uv run --locked python PATH/TO/review-repro.py."""

import subprocess
import sys
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

import psutil

from git_harness import session
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.history import (
    EventKind, HistoryStore, MessageContent, PortableEvent, Provenance, Role,
    SyncRequest, synchronize,
)
from git_harness.launch import guard, prepare
from git_harness.processes import ProcessIdentity

# The script lives outside works/; make its documented launch cwd available for
# the repository-only synthetic adapter (never installed in the product wheel).
sys.path.insert(0, str(Path.cwd()))
from tests.support.history_harness import HistoryHarness


class Adapter:
    def __init__(self, name):
        self.name, self.active, self.calls = name, False, 0

    def probe(self, request):
        self.calls += 1
        return ProbeResult(
            self.active, Activity.BUSY if self.active else Activity.OFFLINE, "synthetic state"
        )


children = []
try:
    with TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        a, b = Adapter("alpha"), Adapter("beta")
        old = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(30)"])
        children.append(old)
        process = psutil.Process(old.pid)
        target = session.Target(root / "agent.json", root)
        owner = session.RuntimeOwner(
            "", ProcessIdentity(process.pid, process.create_time()), "old-runtime"
        )
        previous = session.register(
            target, session.NativeSession("alpha", "A", root, owner=owner), a, 1
        )
        old.terminate()
        old.wait(timeout=3)
        guard(target, previous, {"alpha": a, "beta": b}, 1, ("beta", "B"))
        before = a.calls
        child = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(30)"])
        children.append(child)
        process, parent = psutil.Process(child.pid), psutil.Process()
        identity = ProcessIdentity(process.pid, process.create_time())
        session.atomic_json(target.runtime_directory / "launch.json", {
            "version": 1, "boot": session.local_boot(), "previous": session._digest(previous),
            "harness": "beta", "session_id": "B", "child": asdict(identity),
            "parent": asdict(ProcessIdentity(parent.pid, parent.create_time())),
        })
        a.active = True  # Old native writer becomes active after preflight.
        try:
            result = session.register(
                target,
                session.NativeSession("beta", "B", root, owner=session.RuntimeOwner(
                    "", identity, "new-runtime"
                )), b, 1, adapters={"alpha": a, "beta": b},
            )
            print("R1 replacement:", result["harness"], "fresh old probes:", a.calls - before)
        except Exception as error:
            print("R1 blocked:", type(error).__name__, str(error))
finally:
    for child in children:
        if child.poll() is None:
            child.terminate()
        child.wait(timeout=3)

with TemporaryDirectory() as temporary:
    root = Path(temporary).resolve()
    target = session.Target(root / "agent.json", root)
    a, b = HistoryHarness("alpha", root / "native"), HistoryHarness("beta", root / "native")
    a.create("A", [PortableEvent(
        "fixture", Provenance("alpha", "A", 0), EventKind.MESSAGE,
        MessageContent("synthetic actual history"), Role.USER,
    )])
    session.register(target, session.NativeSession("alpha", "A", root), a, 1)
    adapters, store = {"alpha": a, "beta": b}, HistoryStore(target)
    synchronize(store, adapters, {}, SyncRequest(1))
    target.path.unlink()
    a.active.add("A")
    try:
        _, prepared = prepare(
            target, store, adapters, {}, "beta", 1, preview=False, warning=lambda _: None
        )
        print("R2 prepared:", prepared.harness, "writes:", len(b.writes), "old active:", "A" in a.active)
    except Exception as error:
        print("R2 blocked:", type(error).__name__, str(error), "writes:", len(b.writes))
