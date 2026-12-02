"""From reviewed works/: uv run --locked python PATH/TO/review-repro.py."""

from pathlib import Path
from tempfile import TemporaryDirectory

from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
)
from git_harness.session import Target

with TemporaryDirectory() as temporary:
    directory = Path(temporary)
    store = HistoryStore(Target(directory / "agent.json", directory))
    with store.writer(create=True) as writer:
        writer.checkpoint(
            SourceIdentity("codex", "empty-A"), (),
            NativeCursor("codex", "empty-A", "v1", 0, "0" * 64),
        )
        print("canonical events after A:", len(writer.snapshot.events))
        event = PortableEvent(
            "incoming", Provenance("claude", "new-B", 0), EventKind.MESSAGE,
            MessageContent("first actual message"), Role.USER,
        )
        for name, operation in (
            ("B first event", lambda: writer.checkpoint(
                SourceIdentity("claude", "new-B"), (event,),
                NativeCursor("claude", "new-B", "v1", 1, "1" * 64),
            )),
            ("B materialization", lambda: writer.begin_import("claude")),
        ):
            try:
                operation()
                print(name, "accepted")
            except Exception as error:
                print(name, type(error).__name__, str(error))
