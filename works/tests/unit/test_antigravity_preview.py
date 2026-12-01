"""Compare strict previews to real SQLite commits; no Native client or source writes."""

import hashlib
import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.activation import Budget
from git_harness.harnesses.antigravity.preview import overlay
from git_harness.history import HistoryConflict


def files(directory):
    return {
        p.name: (p.stat().st_size, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
        for p in directory.iterdir()
        if p.is_file()
    }


def rows(raw):
    assert raw[18:20] == b"\x02\x02"
    raw = raw[:18] + b"\x01\x01" + raw[20:]
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        return db.execute("SELECT k, v FROM controlled ORDER BY k").fetchall()


def observe(path):
    before = files(path.parent)
    result = overlay(path.read_bytes(), Path(str(path) + "-wal").read_bytes(), Budget(3))
    assert files(path.parent) == before
    return result


@pytest.mark.parametrize("page_size", [512, 4096, 65536])
def test_real_sqlite_multiple_commits_and_uncommitted_spills(page_size, tmp_path):
    path = tmp_path / "synthetic.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute(f"PRAGMA page_size={page_size}")
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA wal_autocheckpoint=0")
        db.execute("PRAGMA cache_size=1")
        db.execute("CREATE TABLE controlled(k INTEGER PRIMARY KEY,v TEXT)")
        db.commit()
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        expected = [(n, str(n) * 500) for n in range(30)]
        for row in expected:
            db.execute("INSERT INTO controlled VALUES(?,?)", row)
            db.commit()
        assert rows(observe(path)) == expected
        before = Path(str(path) + "-wal").stat().st_size
        db.execute("BEGIN")
        db.execute("UPDATE controlled SET v=?", ("uncommitted" * 30000,))
        assert Path(str(path) + "-wal").stat().st_size > before
        # SQLite can leave in-progress spill frames with unfinished checksums.
        # The strict preview must refuse that uncertainty rather than publish a stale image.
        with pytest.raises(HistoryConflict, match="frame checksum"):
            observe(path)
        db.rollback()


def test_real_sqlite_reset_keeps_older_salt_tail_out_of_snapshot(tmp_path):
    path = tmp_path / "reset.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA wal_autocheckpoint=0")
        db.execute("CREATE TABLE controlled(k INTEGER PRIMARY KEY,v TEXT)")
        db.executemany("INSERT INTO controlled VALUES(?,?)", [(i, "x" * 9000) for i in range(40)])
        db.commit()
        size = Path(str(path) + "-wal").stat().st_size
        assert db.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()[0] == 0
        db.execute("UPDATE controlled SET v='new' WHERE k=0")
        db.commit()
        assert Path(str(path) + "-wal").stat().st_size == size
        assert rows(observe(path)) == [(0, "new")] + [(i, "x" * 9000) for i in range(1, 40)]


def test_real_sqlite_committed_database_shrink_uses_last_commit_size(tmp_path):
    path = tmp_path / "shrink.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA auto_vacuum=FULL")
        db.execute("VACUUM")
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA wal_autocheckpoint=0")
        db.execute("CREATE TABLE controlled(k INTEGER PRIMARY KEY,v TEXT)")
        db.executemany("INSERT INTO controlled VALUES(?,?)", [(i, "x" * 9000) for i in range(40)])
        db.commit()
        large = observe(path)
        db.execute("DELETE FROM controlled WHERE k>0")
        db.commit()
        small = observe(path)
        assert len(small) < len(large)
        assert rows(small) == [(0, "x" * 9000)]


def test_corrupt_committed_wal_is_refused_and_partial_uncommitted_tail_not_applied(tmp_path):
    path = tmp_path / "corrupt.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE controlled(k INTEGER PRIMARY KEY,v TEXT)")
        db.commit()
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        db.execute("INSERT INTO controlled VALUES(1,'committed')")
        db.commit()
        main, wal = path.read_bytes(), Path(str(path) + "-wal").read_bytes()
        assert rows(overlay(main, wal + b"partial", Budget(3))) == [(1, "committed")]
        bad = bytearray(wal)
        bad[-1] ^= 1
        with pytest.raises(HistoryConflict, match="frame checksum"):
            overlay(main, bytes(bad), Budget(3))
        bad = bytearray(wal)
        bad[12] ^= 1
        with pytest.raises(HistoryConflict, match="header checksum"):
            overlay(main, bytes(bad), Budget(3))


def portable(role, text, index):
    from git_harness.history import EventKind, MessageContent, PortableEvent, Provenance

    return PortableEvent(
        "fixture", Provenance("fixture", "A", index), EventKind.MESSAGE, MessageContent(text), role
    )


@pytest.mark.parametrize("with_shm", [False, True])
def test_actual_adapter_preview_reads_committed_wal_without_source_sqlite_or_any_file_changes(
    tmp_path, monkeypatch, with_shm
):
    from git_harness.harnesses.antigravity import history, read_context, storage
    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.history import Role
    from git_harness.session import NativeSession

    root = tmp_path.resolve()
    home, work = root / "preview-home", root / "preview-work"
    home.mkdir()
    work.mkdir()
    sid, trajectory = "11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222"
    events = (portable(Role.USER, "seed λ", 0), portable(Role.ASSISTANT, "committed reply", 1))
    raw = history.serialize_candidate(events[:1], sid, trajectory, work, "2026-12-01T00:00:00Z")[0]
    full = history.serialize_candidate(events, sid, trajectory, work, "2026-12-01T00:00:00Z")[0]
    setup = root / "setup.db"
    setup.write_bytes(raw)
    destination = home / ".gemini/antigravity-cli/conversations" / (sid + ".db")
    destination.parent.mkdir(parents=True)
    with (
        closing(sqlite3.connect(setup)) as source,
        closing(sqlite3.connect(":memory:")) as additions,
    ):
        source.execute("PRAGMA journal_mode=WAL")
        source.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        additions.deserialize(full)
        source.executemany(
            "INSERT INTO steps VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            additions.execute("SELECT * FROM steps WHERE idx=1").fetchall(),
        )
        source.commit()
        destination.write_bytes(setup.read_bytes())
        Path(str(destination) + "-wal").write_bytes(Path(str(setup) + "-wal").read_bytes())
        if with_shm:
            Path(str(destination) + "-shm").write_bytes(Path(str(setup) + "-shm").read_bytes())
    session = NativeSession("antigravity", sid, work)
    session = replace(session, history_context=read_context.encode(session, home))
    prior = history.decode(raw, sid)
    before = files(destination.parent)
    connect = sqlite3.connect

    def memory_only(database, *args, **kwargs):
        assert database == ":memory:", "preview must not let SQLite open source files"
        return connect(database, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", memory_only)
    result = storage.read(ReadHistoryRequest(session, 3, dry_run=True))
    assert [e.content for e in result.events] == [e.content for e in events]
    delta = storage.read(ReadHistoryRequest(session, 3, prior.cursor, dry_run=True))
    assert [e.content for e in delta.events] == [events[-1].content]
    assert files(destination.parent) == before


def test_changed_source_cannot_publish_a_preview_snapshot(tmp_path, monkeypatch):
    from git_harness.harnesses.antigravity import preview

    path = tmp_path / "changed.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE controlled(k INTEGER PRIMARY KEY,v TEXT)")
        db.commit()
    original = preview.overlay

    def replaced(main, wal, budget):
        result = original(main, wal, budget)
        other = tmp_path / "replacement"
        other.write_bytes(main)
        other.replace(path)
        return result

    monkeypatch.setattr(preview, "overlay", replaced)
    with pytest.raises(HistoryConflict, match="changed during snapshot"):
        preview.read(path, Budget(3))


@pytest.mark.parametrize("kind", ["fifo", "symlink", "journal"])
def test_uncertain_nonregular_or_rollback_source_refuses_without_modification(tmp_path, kind):
    import os

    from git_harness.harnesses.antigravity import preview

    path = tmp_path / "source.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE controlled(k INTEGER PRIMARY KEY,v TEXT)")
        db.commit()
    wal = Path(str(path) + "-wal")
    if kind == "fifo":
        os.mkfifo(wal)
    elif kind == "symlink":
        wal.symlink_to(path)
    else:
        Path(str(path) + "-journal").write_bytes(b"unverified journal")
    with pytest.raises(HistoryConflict):
        preview.read(path, Budget(1))
