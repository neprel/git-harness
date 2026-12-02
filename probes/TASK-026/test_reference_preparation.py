"""Offline retention and finite scope checks; no native executable is called."""

import sqlite3
import sys
from pathlib import Path

import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
from reference_create import _checked, retain  # noqa: E402


def test_native_reference_export_refuses_generated_token_jwt_and_bearer():
    token = "private-native-config"
    for raw in (
        token.encode(),
        b"Authorization: Bearer hidden",
        b"eyJ123456789abcdef.payload.signature",
        b"x" * (2 * 1024 * 1024 + 1),
    ):
        with pytest.raises(ValueError, match="export"):
            _checked(raw, token)
    assert _checked(b"only synthetic reference text", token) == b"only synthetic reference text"


def test_reference_retains_only_known_files_and_complete_sqlite_snapshot(tmp_path, monkeypatch):
    import reference_create

    profile, output = tmp_path / "profile", tmp_path / "out"
    (profile / "conversations").mkdir(parents=True)
    output.mkdir()
    monkeypatch.setattr(reference_create, "OUTPUT", output)
    path = profile / "conversations/known.db"
    with sqlite3.connect(path) as database:
        database.execute("PRAGMA journal_mode=WAL")
        database.execute("CREATE TABLE text(value TEXT)")
        database.execute("INSERT INTO text VALUES('synthetic known')")
        database.commit()
        (profile / "settings.json").write_text("private config must not be exported")
        report = retain(profile, "known", "private-native-config")
        assert report["reference-native.db"]["exists"]
        assert report["reference-native.db-wal"]["exists"]
        assert not report["reference-cache.pb"]["exists"]
        assert not any("settings" in file.name for file in output.iterdir())
        final = retain(profile, "known", "private-native-config", prefix="final")
        assert final["final-native.db"]["sha256"] == report["reference-native.db"]["sha256"]
        raw = (output / "reference-native-snapshot.db").read_bytes()
        # SQLite documents memory deserialization's WAL header normalization.
        copied = bytearray(raw)
        copied[18:20] = b"\1\1"
        with sqlite3.connect(":memory:") as restored:
            restored.deserialize(bytes(copied))
            assert restored.execute("SELECT value FROM text").fetchall() == [("synthetic known",)]
