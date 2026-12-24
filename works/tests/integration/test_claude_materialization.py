"""Actual public Claude/Core import boundaries; all native facts are synthetic."""

from pathlib import Path

import pytest

from git_harness.cli import main
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.claude import storage, supervisor
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
)
from git_harness.session import Target, atomic_json, read_registration
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


@pytest.fixture
def incoming(workspace, monkeypatch):
    source = HistoryHarness("alpha", workspace.root / "native")
    source.create(
        "A",
        (
            PortableEvent(
                "source-event",
                Provenance("alpha", "A", 0),
                EventKind.MESSAGE,
                MessageContent("synthetic incoming 世界"),
                Role.USER,
            ),
        ),
    )
    target = Target(workspace.work / "agent.json", workspace.work)
    # Restored offline descriptor: no live native process is being registered.
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    monkeypatch.setitem(HARNESSES, "alpha", source)
    client = workspace.work / "unverified-client"
    client.write_bytes(b"literal fixture; never executed")
    monkeypatch.setattr("shutil.which", lambda *args, **kwargs: str(client))
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    return target, Path(workspace.environment["CLAUDE_CONFIG_DIR"])


def test_public_sync_nonexecutable_candidate_aborts_import_without_native_write(incoming, capsys):
    target, home = incoming
    assert main(["sync", "--target", str(target.path), "--harness", "claude", "--verbose"]) == 4
    output = capsys.readouterr()
    assert "unsupported" in output.err and "Traceback" not in output.err
    store = HistoryStore(target)
    assert not store.import_path.exists() and not store.snapshot().pending_import
    assert not (home / ".git-harness-imports").exists() and not (home / "projects").exists()


@pytest.fixture
def uncertain_import(incoming, monkeypatch):
    target, home = incoming
    original = storage.materialize
    calls = []

    def publish_then_change(request):
        result = original(request)
        calls.append(result.session.session_id)
        (home / "sessions").mkdir(mode=0o700)
        (home / "sessions/123.json").write_text("{")
        return result

    monkeypatch.setattr(storage, "materialize", publish_then_change)
    return target, home, calls


def test_common_import_stays_unresolved_when_native_inactivity_is_unknown(
    uncertain_import, monkeypatch, capsys
):
    target, home, calls = uncertain_import
    # Inject a malformed native record after real materialization. No client runs.
    monkeypatch.setattr(supervisor, "verify_client", lambda value, timeout: Path(value))
    assert main(["sync", "--target", str(target.path), "--harness", "claude", "--verbose"]) == 5
    assert "native import activity is unknown" in capsys.readouterr().err
    store = HistoryStore(target)
    assert store.import_path.exists() and store.snapshot().pending_import
    assert len(list((home / ".git-harness-imports").glob("*.json"))) == 1
    assert len(list((home / "projects").glob("*/*.jsonl"))) == 1
    assert len(calls) == 1
    # Global send support does not admit an unresolved imported candidate.
    # The existing source registration remains intact until import admission.
    data = read_registration(target)
    assert data["harness"] == "alpha" and data["alpha"]["session_id"] == "A"


def test_fresh_common_import_promotes_and_reuses_verified_projection(incoming, monkeypatch, capsys):
    target, home = incoming
    monkeypatch.setattr(supervisor, "verify_client", lambda value, timeout: Path(value))
    assert main(["sync", "--target", str(target.path), "--harness", "claude", "--verbose"]) == 0
    capsys.readouterr()
    store = HistoryStore(target)
    assert not store.import_path.exists() and not store.snapshot().pending_import
    files = list((home / "projects").glob("*/*.jsonl"))
    assert len(files) == 1
    original = files[0].read_bytes()
    assert main(["sync", "--target", str(target.path), "--harness", "claude", "--verbose"]) == 0
    assert list((home / "projects").glob("*/*.jsonl")) == files
    assert files[0].read_bytes() == original


def test_unknown_import_recovers_same_candidate_after_known_absence(
    uncertain_import, monkeypatch, capsys
):
    target, home, calls = uncertain_import
    monkeypatch.setattr(supervisor, "verify_client", lambda value, timeout: Path(value))
    bad = home / "sessions/123.json"
    assert main(["sync", "--target", str(target.path), "--harness", "claude", "--verbose"]) == 5
    capsys.readouterr()
    files = list((home / "projects").glob("*/*.jsonl"))
    assert len(files) == 1
    before = files[0].read_bytes()
    bad.unlink()
    assert main(["sync", "--target", str(target.path), "--harness", "claude", "--verbose"]) == 0
    store = HistoryStore(target)
    assert not store.import_path.exists() and not store.snapshot().pending_import
    assert list((home / "projects").glob("*/*.jsonl")) == files
    assert files[0].read_bytes() == before
    assert len(calls) == 1
