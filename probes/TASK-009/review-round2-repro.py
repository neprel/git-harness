"""Run from exact reviewed works/: uv run --locked python PATH/TO/THIS.py."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from git_harness import launch
from git_harness.harnesses.base import LaunchPlan
from git_harness.history import (
    EventKind, HistoryStore, MessageContent, PortableEvent, Provenance, Role,
    SyncRequest, synchronize,
)
from git_harness.session import NativeSession, Target, register

sys.path.insert(0, str(Path.cwd()))
from tests.support.history_harness import HistoryHarness


def message(text):
    return PortableEvent(
        "fixture", Provenance("fixture", "source", 0), EventKind.MESSAGE,
        MessageContent(text), Role.USER,
    )


with TemporaryDirectory() as temporary:
    root = Path(temporary).resolve()
    target = Target(root / "agent.json", root)
    a, b = HistoryHarness("alpha", root / "native"), HistoryHarness("beta", root / "native")
    a.create("A", [message("first")])
    register(target, NativeSession("alpha", "A", root), a, 1)
    adapters, store = {"alpha": a, "beta": b}, HistoryStore(target)
    synchronize(store, adapters, {}, SyncRequest(1))

    def advancing(request):
        # Deterministic interleaving: another writer commits after materialization
        # and before the adapter finishes returning its native launch plan.
        a.append("A", message("arrived during launch planning"))
        synchronize(store, adapters, {}, SyncRequest(1, harness="alpha"))
        return LaunchPlan(("fake-executable", "--session", request.session_id), root, {})

    b.launch = advancing
    try:
        data, prepared = launch.prepare(
            target, store, adapters, {}, "beta", 1, preview=False, warning=lambda _: None
        )
        # This is exactly the final pre-spawn guard used by interactive().
        launch.guard(
            target, data, adapters, 1, (prepared.harness, prepared.session_id), store=store
        )
        print(
            "final guard accepted; planned revision:", prepared.revision,
            "current revision:", store.snapshot().revision,
            "native records:", len(b.data(prepared.session_id)["records"]),
        )
    except Exception as error:
        print("blocked:", type(error).__name__, str(error))
