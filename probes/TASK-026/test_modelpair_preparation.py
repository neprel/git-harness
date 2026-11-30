"""Actual SQLite prepared-profile/candidate path without launching Native."""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
from modelpair_candidate import install
from git_harness.harnesses.antigravity.history import ReceiverModel  # noqa: E402

from git_harness.harnesses.antigravity import wire  # noqa: E402


def test_candidate_uses_existing_native_empty_index_and_keeps_unknown_cache_fields(tmp_path):
    root, output = tmp_path / "root", tmp_path / "out"
    (root / "work").mkdir(parents=True)
    output.mkdir()
    profile = root / "home/.gemini/antigravity-cli"
    profile.mkdir(parents=True)
    fixture = (
        Path(__file__).resolve().parents[2]
        / "works/tests/fixtures/antigravity/native-1.5.20-index-reference.db"
    )
    raw = bytearray(fixture.read_bytes())
    raw[18:20] = b"\1\1"
    with closing(sqlite3.connect(":memory:")) as source:
        source.deserialize(bytes(raw))
        source.execute("DELETE FROM conversation_summaries")
        source.commit()
        with closing(sqlite3.connect(profile / "conversation_summaries.db")) as destination:
            source.backup(destination)
    cache = wire.bytes_field(99, b"native unknown field")
    (profile / "jetbox_summaries_proto.pb").write_bytes(cache)
    calls = []
    candidate = install(
        root, output, lambda: calls.append(True), 2, ReceiverModel(777, "receiver-model")
    )
    assert candidate["publication"]["summary_committed"] and len(calls) >= 4
    assert not candidate["native_admission_verified"]
    assert (profile / "jetbox_summaries_proto.pb").read_bytes().startswith(cache)
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as native:
        assert native.execute("SELECT conversation_id FROM conversation_summaries").fetchall() == [
            (candidate["native_id"],)
        ]
        assert native.execute("SELECT count(*) FROM search_schema_version").fetchone() == (1,)
    assert (output / "candidate.db").read_bytes() == (
        profile / "conversations" / (candidate["native_id"] + ".db")
    ).read_bytes()

    with closing(sqlite3.connect(":memory:")) as candidate_db:
        candidate_db.deserialize((output / "candidate.db").read_bytes())
        meta = candidate_db.execute("SELECT data FROM executor_metadata").fetchone()[0]
        config = wire.fields(wire.one(wire.fields(meta), 10, 2))
        planner = wire.fields(wire.one(config, 1, 2))
        assert wire.one(planner, 1, 0) == 777
        assert wire.one(planner, 28, 2) == b"receiver-model"
