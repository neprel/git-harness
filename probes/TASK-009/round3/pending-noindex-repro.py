"""From works/: uv run --locked python PATH/TO/THIS.py; synthetic histories only."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from git_harness.errors import GitHarnessError
from git_harness.history import (
    EventKind, HistoryStore, MessageContent, PortableEvent, Provenance, Role,
    SyncRequest, synchronize,
)
from git_harness.launch import prepare
from git_harness.session import NativeSession, Target, register

sys.path.insert(0, str(Path.cwd()))
from tests.support.history_harness import HistoryHarness

with TemporaryDirectory() as temporary:
    root = Path(temporary).resolve()
    a, b = [HistoryHarness(name, root / "native") for name in ("alpha", "beta")]
    event = PortableEvent("fixture", Provenance("fixture", "source", 0), EventKind.MESSAGE,
                          MessageContent("synthetic"), Role.USER)
    a.create("A", [event])
    target = Target(root / "agent.json", root)
    register(target, NativeSession("alpha", "A", root), a, 1)
    store = HistoryStore(target)
    b.fail_readback = True
    try:
        synchronize(store, {a.name:a,b.name:b}, {}, SyncRequest(1, harness="beta"))
        raise AssertionError("synthetic readback must fail")
    except GitHarnessError as error:
        assert error.exit_code == 5
    store.index_path.unlink()
    for path in store.root.glob("*.jsonl"):
        path.unlink()
    try:
        _, plan = prepare(target, store, {a.name:a,b.name:b}, {}, "alpha", 1,
                          preview=False, warning=lambda _: None)
        with store.unchanged(plan.history_pin, 1):
            print("guard accepted unresolved import without index:",
                  plan.history_pin.import_sha256 is not None)
    except GitHarnessError as error:
        print("blocked:", type(error).__name__, str(error))
