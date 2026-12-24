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
    # Native rewrites SQL preview from summary1 and title from annotations15.title.
    # Distinct values catch the old reversal hidden by the equal-title reference.
    assert wire.one(summary, 1, 2).decode() == row[2] == "Привет\nλ🙂"
    annotations = wire.fields(wire.one(summary, 15, 2))
    assert wire.one(annotations, 1, 2).decode() == row[1] == "Imported conversation"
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


def initialized(tmp_path):
    profile = tmp_path / "initialized"
    profile.mkdir()
    fixture_root = Path(__file__).parents[1] / "fixtures/antigravity"
    # Original known synthetic Native snapshot stays byte-for-byte untouched.
    # SQLite memory copies normalize the documented WAL header for deserialization.
    original = (fixture_root / "native-1.5.20-index-reference.db").read_bytes()
    copied = bytearray(original)
    copied[18:20] = b"\1\1"
    with closing(sqlite3.connect(":memory:")) as source:
        source.deserialize(bytes(copied))
        with closing(sqlite3.connect(profile / "conversation_summaries.db")) as destination:
            source.backup(destination)
    reference = json.loads((fixture_root / "native-1.5.20-selection-reference.json").read_text())
    cache = bytes.fromhex(reference["cache_hex"]) + wire.bytes_field(99, b"unknown preserved")
    (profile / "jetbox_summaries_proto.pb").write_bytes(cache)
    (profile / "jetbox_summaries_proto.pb").chmod(0o640)
    return profile, cache


def rows(profile):
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        return db.execute(
            "SELECT * FROM conversation_summaries ORDER BY conversation_id"
        ).fetchall()


def test_inactive_publication_preserves_actual_native_index_tables_rows_and_unknown_cache(tmp_path):
    profile, cache = initialized(tmp_path)
    before = rows(profile)
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        schema = db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall()
    calls = []
    result = selection.publish_inactive(
        profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, lambda: calls.append(1)
    )
    assert result["summary_committed"] and not result["native_admission_verified"]
    assert len(calls) >= 4
    assert all(row in rows(profile) for row in before) and len(rows(profile)) == 2
    assert (profile / "jetbox_summaries_proto.pb").read_bytes().startswith(cache)
    assert (profile / "jetbox_summaries_proto.pb").stat().st_mode & 0o777 == 0o640
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        assert db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall() == schema
    assert not (profile / "cache/last_conversations.json").exists()
    with pytest.raises(HistoryConflict, match="already exists"):
        selection.publish_inactive(
            profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, lambda: None
        )


@pytest.mark.parametrize("extended", [False, True])
def test_inactive_publication_preserves_native_initialized_empty_index(tmp_path, extended):
    profile, _ = initialized(tmp_path)
    if extended:
        extend_native_summary(profile)
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        db.execute("DELETE FROM conversation_summaries")
        db.commit()
    (profile / "jetbox_summaries_proto.pb").unlink()
    selection.publish_inactive(
        profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, lambda: None
    )
    assert len(rows(profile)) == 1
    assert (profile / "conversations" / (SID + ".db")).read_bytes() == candidate(tmp_path)


@pytest.mark.parametrize("foreign_cache", [False, True])
@pytest.mark.parametrize("extended", [False, True])
def test_inactive_guard_failure_rolls_back_only_own_changes(tmp_path, foreign_cache, extended):
    profile, original = initialized(tmp_path)
    if extended:
        extend_native_summary(profile)
    before = rows(profile)
    calls = []

    def guard():
        calls.append(1)
        if len(calls) == 4:
            if foreign_cache:
                (profile / "jetbox_summaries_proto.pb").write_bytes(b"external update")
            raise HistoryConflict("writer became active")

    with pytest.raises(HistoryConflict, match="writer became active"):
        selection.publish_inactive(
            profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, guard
        )
    assert rows(profile) == before
    assert not (profile / "conversations" / (SID + ".db")).exists()
    assert (profile / "jetbox_summaries_proto.pb").read_bytes() == (
        b"external update" if foreign_cache else original
    )


def test_cache_candidate_collision_does_not_mutate_native_state(tmp_path):
    profile, original = initialized(tmp_path)
    conflicting = original + wire.bytes_field(1, wire.text_field(1, SID) + wire.bytes_field(2, b""))
    (profile / "jetbox_summaries_proto.pb").write_bytes(conflicting)
    before = rows(profile)
    with pytest.raises(HistoryConflict, match="cache candidate already exists"):
        selection.publish_inactive(
            profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, lambda: None
        )
    assert rows(profile) == before and not (profile / "conversations" / (SID + ".db")).exists()
    assert (profile / "jetbox_summaries_proto.pb").read_bytes() == conflicting


@pytest.mark.parametrize("extended", [False, True])
def test_lost_commit_confirmation_keeps_complete_committed_candidate(
    tmp_path, monkeypatch, extended
):
    profile, original = initialized(tmp_path)
    if extended:
        extend_native_summary(profile)
    raw = candidate(tmp_path)
    connect = sqlite3.connect

    class LostConfirmation(sqlite3.Connection):
        def commit(self):
            super().commit()
            raise sqlite3.OperationalError("confirmation lost")

    def selected_connect(database, *args, **kwargs):
        if database == (profile / "conversation_summaries.db").as_uri() + "?mode=rw":
            kwargs["factory"] = LostConfirmation
        return connect(database, *args, **kwargs)

    monkeypatch.setattr(selection.sqlite3, "connect", selected_connect)
    with pytest.raises(HistoryConflict, match="verify outcome before retry"):
        selection.publish_inactive(profile, raw, SID, TRAJECTORY, tmp_path, TIME, 2, lambda: None)
    assert len(rows(profile)) == 2
    assert (profile / "conversations" / (SID + ".db")).read_bytes() == raw
    assert (profile / "jetbox_summaries_proto.pb").read_bytes().startswith(original)


@pytest.mark.parametrize("name", ["conversation_summaries.db", "jetbox_summaries_proto.pb"])
def test_inactive_publication_refuses_fifo_metadata_without_blocking(tmp_path, name):
    import os

    profile, _ = initialized(tmp_path)
    (profile / name).unlink()
    os.mkfifo(profile / name)
    with pytest.raises(HistoryConflict, match="regular file"):
        selection.publish_inactive(
            profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 0.2, lambda: None
        )
    assert not (profile / "conversations" / (SID + ".db")).exists()


@pytest.mark.parametrize("mutation", ["bytes", "wal"])
@pytest.mark.parametrize("extended", [False, True])
def test_rollback_preserves_candidate_touched_by_new_native_writer(tmp_path, mutation, extended):
    profile, original_cache = initialized(tmp_path)
    if extended:
        extend_native_summary(profile)
    before = rows(profile)
    raw = candidate(tmp_path)
    path = profile / "conversations" / (SID + ".db")
    calls = []

    def guard():
        calls.append(1)
        if len(calls) == 4:
            if mutation == "bytes":
                with path.open("ab") as stream:
                    stream.write(b"native writer extension")
            else:
                Path(str(path) + "-wal").write_bytes(b"native writer WAL")
            raise HistoryConflict("writer became active")

    with pytest.raises(HistoryConflict, match="writer became active"):
        selection.publish_inactive(profile, raw, SID, TRAJECTORY, tmp_path, TIME, 2, guard)
    assert rows(profile) == before
    assert path.exists()
    assert (profile / "jetbox_summaries_proto.pb").read_bytes() == original_cache
    if mutation == "bytes":
        assert path.read_bytes() == raw + b"native writer extension"
    else:
        assert Path(str(path) + "-wal").read_bytes() == b"native writer WAL"


# Exact declarations observed from Native1.6.4's zero-turn initialization.
EXTRA_SUMMARY_DECLARATIONS = (
    "non_top_level numeric NOT NULL DEFAULT false",
    "pinned numeric NOT NULL DEFAULT false",
    "coordinator numeric NOT NULL DEFAULT false",
    "has_waiting_steps numeric NOT NULL DEFAULT false",
    'spawner_conversation_id TEXT NOT NULL DEFAULT ""',
)


def extend_native_summary(profile):
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        for declaration in EXTRA_SUMMARY_DECLARATIONS:
            db.execute("ALTER TABLE conversation_summaries ADD COLUMN " + declaration)
        db.execute(
            "UPDATE conversation_summaries SET pinned=1,spawner_conversation_id='synthetic prior'"
        )
        db.commit()


def test_inactive_publication_accepts_exact_native_26_columns_with_native_defaults(tmp_path):
    profile, cache = initialized(tmp_path)
    extend_native_summary(profile)
    before = rows(profile)
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        schema = db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall()
    result = selection.publish_inactive(
        profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, lambda: None
    )
    assert result["summary_committed"] and not result["native_admission_verified"]
    assert all(row in rows(profile) for row in before)
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        assert db.execute(
            "SELECT * FROM conversation_summaries WHERE conversation_id=?", (SID,)
        ).fetchone()[-5:] == (0, 0, 0, 0, "")
        assert db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall() == schema
    assert (profile / "jetbox_summaries_proto.pb").read_bytes().startswith(cache)


@pytest.mark.parametrize(
    "change",
    [
        "partial",
        "extra",
        "order",
        "type",
        "default",
        "nullable",
        "required",
        "known_type",
        "known_default",
        "missing",
        "pk",
    ],
)
def test_unknown_summary_shapes_refuse_without_publication_or_state_change(tmp_path, change):
    profile, cache = initialized(tmp_path)
    base = selection.SUMMARY_SCHEMA
    extras = list(EXTRA_SUMMARY_DECLARATIONS)
    if change == "partial":
        extras.pop()
    elif change == "extra":
        extras.append("unknown_extra TEXT DEFAULT ''")
    elif change == "order":
        extras.reverse()
    elif change == "type":
        extras[0] = extras[0].replace("numeric", "INTEGER")
    elif change == "default":
        extras[0] = extras[0].replace("false", "true")
    elif change == "nullable":
        extras[0] = extras[0].replace(" NOT NULL", "")
    elif change == "required":
        extras[0] = extras[0].replace(" DEFAULT false", "")
    elif change == "known_type":
        base = base.replace("title TEXT", "title INTEGER")
    elif change == "known_default":
        base = base.replace('title TEXT NOT NULL DEFAULT ""', 'title TEXT NOT NULL DEFAULT "other"')
    elif change == "missing":
        base = base.replace("raw_summary BLOB,", "")
    elif change == "pk":
        base = base.replace("conversation_id TEXT PRIMARY KEY", "conversation_id TEXT")
        extras[0] = "non_top_level numeric PRIMARY KEY NOT NULL DEFAULT false"
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        db.execute("DROP TABLE conversation_summaries")
        db.execute("CREATE TABLE conversation_summaries (" + base + "," + ",".join(extras) + ")")
        db.commit()
    before = (profile / "conversation_summaries.db").read_bytes()
    with pytest.raises(HistoryConflict, match="schema differs"):
        selection.publish_inactive(
            profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, lambda: None
        )
    assert (profile / "conversation_summaries.db").read_bytes() == before
    assert (profile / "jetbox_summaries_proto.pb").read_bytes() == cache
    assert not (profile / "conversations" / (SID + ".db")).exists()


def test_additive_native_field_readback_mutation_remains_uncertain(tmp_path):
    profile, _ = initialized(tmp_path)
    extend_native_summary(profile)
    calls = []

    def guard():
        calls.append(1)
        if len(calls) == 5:
            with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
                db.execute(
                    "UPDATE conversation_summaries SET pinned=1 WHERE conversation_id=?", (SID,)
                )
                db.commit()

    with pytest.raises(HistoryConflict, match="summary readback changed"):
        selection.publish_inactive(
            profile, candidate(tmp_path), SID, TRAJECTORY, tmp_path, TIME, 2, guard
        )
    assert (profile / "conversations" / (SID + ".db")).exists()


def test_extended_summary_preview_does_not_open_or_change_native_state(tmp_path):
    from git_harness.harnesses.antigravity.adapter import Adapter
    from git_harness.harnesses.base import Unsupported, WriteHistoryRequest
    from git_harness.history import ProjectionBoundary

    profile, cache = initialized(tmp_path)
    extend_native_summary(profile)
    before = (profile / "conversation_summaries.db").read_bytes()
    result = Adapter().write_history(
        WriteHistoryRequest(tmp_path, {}, (), ProjectionBoundary(1, 0, None), 2, dry_run=True)
    )
    assert isinstance(result, Unsupported)
    assert (profile / "conversation_summaries.db").read_bytes() == before
    assert (profile / "jetbox_summaries_proto.pb").read_bytes() == cache
    assert not (profile / "conversations" / (SID + ".db")).exists()
