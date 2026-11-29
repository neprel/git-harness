"""Actual public Claude/Core import boundaries; all native facts are synthetic."""

from pathlib import Path

import pytest

from git_harness.cli import main
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.claude import supervisor
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
)
from git_harness.session import NativeSession, Target, register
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
    register(target, NativeSession("alpha", "A", workspace.work), source, 5)
    monkeypatch.setitem(HARNESSES, "alpha", source)
    client = workspace.work / "unverified-client"
    client.write_bytes(b"literal fixture; never executed")
    monkeypatch.setattr("shutil.which", lambda *args, **kwargs: str(client))
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    return target, Path(workspace.environment["CLAUDE_CONFIG_DIR"])


def test_public_sync_unverified_build_aborts_import_without_native_write(incoming, capsys):
    target, home = incoming
    assert main(["sync", "--target", str(target.path), "--harness", "claude"]) == 4
    output = capsys.readouterr()
    assert "unsupported" in output.err and "Traceback" not in output.err
    store = HistoryStore(target)
    assert not store.import_path.exists() and not store.snapshot().pending_import
    assert not (home / ".git-harness-imports").exists() and not (home / "projects").exists()


def test_common_import_stays_unresolved_when_native_inactivity_is_unknown(
    incoming, monkeypatch, capsys
):
    target, home = incoming
    # Only the static binary check is faked. No native process is started.
    monkeypatch.setattr(supervisor, "verify_client", lambda value, timeout: Path(value))
    assert main(["sync", "--target", str(target.path), "--harness", "claude"]) == 5
    assert "native import activity is unknown" in capsys.readouterr().err
    store = HistoryStore(target)
    assert store.import_path.exists() and store.snapshot().pending_import
    assert len(list((home / ".git-harness-imports").glob("*.json"))) == 1
    assert len(list((home / "projects").glob("*/*.jsonl"))) == 1
    assert not HARNESSES["claude"].capabilities.supported
    assert HARNESSES["claude"].capabilities.tested_versions == ()
