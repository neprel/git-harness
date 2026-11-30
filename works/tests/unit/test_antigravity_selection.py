"""Current observed schema and fresh publication; not native admission tests."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from git_harness.harnesses.antigravity import history, selection, wire
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    canonical_event_id,
)

SID = "11111111-1111-4111-8111-111111111111"
TRAJECTORY = "22222222-2222-4222-8222-222222222222"
TIME = "2026-11-30T00:00:00Z"


def candidate(cwd):
    events = []
    for i, (role, text) in enumerate(((Role.USER, "Привет\nλ🙂"), (Role.ASSISTANT, "reply"))):
        source = Provenance("codex", "fixture", i)
        events.append(
            PortableEvent(
                canonical_event_id(source), source, EventKind.MESSAGE, MessageContent(text), role
            )
        )
    return history.serialize_candidate(events, SID, TRAJECTORY, cwd, TIME)[0]


def test_selection_matches_observed_15_schema_and_pinned_summary_subset(tmp_path):
    raw = candidate(tmp_path)
    database, cache = selection.render(raw, SID, TRAJECTORY, tmp_path, TIME)
    fixture = json.loads(
        (
            Path(__file__).parents[1] / "fixtures/antigravity/native-1.5.20-summary-schema.json"
        ).read_text()
    )
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(database)
        assert [
            list(row) for row in db.execute("PRAGMA table_info(conversation_summaries)")
        ] == fixture["columns"]
        row = db.execute("SELECT * FROM conversation_summaries").fetchone()
        assert row[0] == SID and row[2] == "Привет\nλ🙂" and row[3] == 2
        assert json.loads(row[5]) == [tmp_path.as_uri()]
    entry = wire.fields(wire.one(wire.fields(cache), 1, 2))
    assert wire.one(entry, 1, 2).decode() == SID
    summary = wire.fields(wire.one(entry, 2, 2))
    assert wire.one(summary, 4, 2).decode() == TRAJECTORY
    assert wire.one(summary, 5, 0) == 1
    reference = json.loads(
        (
            Path(__file__).parents[1]
            / "fixtures/antigravity/native-1.5.20-selection-reference.json"
        ).read_text()
    )
    native_summary = wire.fields(bytes.fromhex(reference["raw_summary_hex"]))
    assert row[6] == reference["row"]["status"] == "CASCADE_RUN_STATUS_IDLE"
    assert row[7] == reference["row"]["source"] == ""
    assert (
        wire.one(summary, 20, 0, required=False)
        == wire.one(native_summary, 20, 0, required=False)
        is None
    )
    assert wire.one(summary, 22, 0) == wire.one(native_summary, 22, 0) == 4
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        assert db.execute("SELECT trajectory_type,source FROM trajectory_meta").fetchone() == (
            4,
            17,
        )
    assert selection.render(raw, SID, TRAJECTORY, tmp_path, TIME) == (database, cache)


def test_fresh_publication_creates_whole_files_without_replacing_existing_keys(tmp_path):
    profile = tmp_path / "native"
    raw = candidate(tmp_path)
    result = selection.publish_fresh(profile, raw, SID, TRAJECTORY, tmp_path, TIME)
    paths = [
        profile / "conversations" / (SID + ".db"),
        profile / "conversation_summaries.db",
        profile / "jetbox_summaries_proto.pb",
    ]
    before = [path.read_bytes() for path in paths]
    assert len(result) == 3 and before[0] == raw
    assert all(path.stat().st_mode & 0o777 == 0o600 for path in paths)
    with pytest.raises(HistoryConflict, match="already exist"):
        selection.publish_fresh(profile, raw, SID, TRAJECTORY, tmp_path, TIME)
    assert [path.read_bytes() for path in paths] == before


def test_partial_failure_removes_only_our_publications_and_keeps_competing_file(
    monkeypatch, tmp_path
):
    profile = tmp_path / "native"
    original = selection.os.link

    def link(source, destination):
        if destination.name == "conversation_summaries.db":
            destination.write_bytes(b"competing-file")
            raise FileExistsError
        return original(source, destination)

    monkeypatch.setattr(selection.os, "link", link)
    with pytest.raises(FileExistsError):
        selection.publish_fresh(profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME)
    assert not (profile / "conversations" / (SID + ".db")).exists()
    assert (profile / "conversation_summaries.db").read_bytes() == b"competing-file"
    assert not list(profile.rglob(".git-harness-antigravity-*"))
