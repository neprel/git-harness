"""Public CLI import with the real OpenCode writer/reader and a modeled API."""

import json
import os
from types import SimpleNamespace

import psutil
import pytest

from git_harness.cli import main
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.opencode import adapter, origin, read_context
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
)
from git_harness.history_origins import import_metadata
from git_harness.processes import ProcessIdentity
from git_harness.session import Target, atomic_json, read_registration
from tests.support.history_harness import HistoryHarness
from tests.unit.test_opencode_api import server

pytestmark = pytest.mark.integration


@pytest.fixture
def materialization(workspace, monkeypatch):
    source = HistoryHarness("alpha", workspace.root / "native")
    from git_harness.harnesses.base import Capability, Unsupported

    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create(
        "A",
        (
            PortableEvent(
                "source-event",
                Provenance("alpha", "A", 0),
                EventKind.MESSAGE,
                MessageContent("synthetic receiving context 世界"),
                Role.USER,
            ),
        ),
    )
    target = Target(workspace.work / "agent.json", workspace.work)
    # A restored offline source descriptor does not claim a live native process.
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    selected = {
        "version": 1,
        "mode": "managed",
        "service_file": str(workspace.work / "service.json"),
        "database": str(workspace.work / "opencode.db"),
    }
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setitem(HARNESSES, "alpha", source)
    destination = adapter.Adapter()
    monkeypatch.setitem(HARNESSES, "opencode", destination)
    with server(accept_imports=True) as (state, client):
        monkeypatch.setattr(origin, "destination", lambda env: (selected, client, backend))
        monkeypatch.setattr(origin, "connect", lambda saved, **opts: (client, backend))
        monkeypatch.setattr(origin, "recheck", lambda *args: None)
        yield target, HistoryStore(target), state, destination


def command(target, *args):
    return main(["sync", "--target", str(target.path), "--harness", "opencode", "--json", *args])


def posts(state):
    return [request for request in state["requests"] if request[0] == "POST"]


def test_cli_materializes_once_with_loss_receipt_and_reuses_saved_native_prefix(
    materialization, capsys
):
    target, store, state, _ = materialization
    proof = target.path.read_bytes()
    assert command(target, "--dry-run") == 0
    assert json.loads(capsys.readouterr().out)["would_materialize"] and not posts(state)
    assert store.snapshot() is None
    assert command(target) == 0
    report = json.loads(capsys.readouterr().out)
    sid = report["target_session_id"]
    assert report["direction"] == "materialize" and report["added_count"] == 1
    assert report["projection_omissions"] == [{"reason": "opencode.added_timestamp", "count": 1}]
    snapshot = store.snapshot()
    record = read_registration(target)["opencode"]
    identity = import_metadata(record)["imports"][sid]
    context = read_context.parse(record["history_context"], sid)
    assert context.projection is None and context.imported_cursor is None
    assert identity["canonical"] == [event.event_id for event in snapshot.events]
    assert len(identity["native"]) == 1
    assert state["sessions"][sid]["messages"][0]["text"] == snapshot.events[0].content.text
    before = store.index_path.read_bytes()
    assert command(target) == 0
    assert json.loads(capsys.readouterr().out)["target_session_id"] == sid
    assert store.index_path.read_bytes() == before and len(posts(state)) == 1
    data = read_registration(target)
    assert (data["agent_id"], data["harness"]) == (json.loads(proof)["agent_id"], "alpha")
    assert not target.runtime_directory.exists() and not store.runtime.exists()
    # A saved context does not excuse replacement of the actual native prefix.
    state["sessions"][sid]["messages"][0]["text"] += " replaced"
    assert command(target) == 6
    assert store.index_path.read_bytes() == before and len(posts(state)) == 1


def test_cli_recovers_known_context_candidate_without_calling_writer_again(
    materialization, monkeypatch, capsys
):
    target, store, state, destination = materialization
    original = destination.read_history
    monkeypatch.setattr(
        destination, "read_history", lambda request: (_ for _ in ()).throw(OSError("interrupted"))
    )
    assert command(target) == 5
    capsys.readouterr()
    pending = import_metadata(read_registration(target)["opencode"])["unresolved"]
    sid = pending["candidate"]
    assert pending["location"]["context"] and len(posts(state)) == 1
    monkeypatch.setattr(destination, "read_history", original)
    assert command(target) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["direction"] == "reuse" and report["target_session_id"] == sid
    identity = import_metadata(read_registration(target)["opencode"])
    assert identity["imports"][sid]["location"] == pending["location"]
    assert identity["unresolved"] is None and len(posts(state)) == 1


def test_cli_known_no_write_retires_intent_and_unknown_write_preserves_it(
    materialization, monkeypatch, capsys
):
    target, store, state, _ = materialization
    original = origin.destination
    monkeypatch.setattr(
        origin, "destination", lambda env: (_ for _ in ()).throw(FileNotFoundError())
    )
    assert command(target) == 4
    capsys.readouterr()
    assert not posts(state) and not store.import_path.exists()
    monkeypatch.setattr(origin, "destination", original)
    state["overrides"]["POST", "/api/experimental/session/import"] = (200, {"data": {}})
    assert command(target) == 5
    capsys.readouterr()
    metadata = import_metadata(read_registration(target).get("opencode", {}))
    assert metadata["unresolved"]["candidate"] is None
    assert command(target) == 6 and len(posts(state)) == 1


def test_cli_missing_known_import_preserves_copy_without_automatic_recreation(
    materialization, capsys
):
    from tests.unit.test_opencode_missing import absence

    target, store, state, _ = materialization
    assert command(target) == 0
    first = json.loads(capsys.readouterr().out)["target_session_id"]
    canonical = store.snapshot().events
    before = target.path.read_bytes(), store.index_path.read_bytes()
    del state["sessions"][first]
    for path in ("/api/session/" + first, "/api/experimental/session/" + first + "/export"):
        state["overrides"]["GET", path] = (404, absence(first))
    assert command(target) == 6
    assert store.snapshot().events == canonical and len(posts(state)) == 1
    assert (target.path.read_bytes(), store.index_path.read_bytes()) == before
    assert command(target) == 6 and len(posts(state)) == 1
    assert import_metadata(read_registration(target)["opencode"])["unresolved"] is None
