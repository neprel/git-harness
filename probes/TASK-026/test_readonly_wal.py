"""Compare probe-only overlays to real SQLite commits; no Native client or source writes."""

import hashlib
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from readonly_wal import overlay  # noqa: E402

from git_harness.activation import Budget  # noqa: E402
from git_harness.history import HistoryConflict  # noqa: E402


def files(directory):
    return {
        p.name: (p.stat().st_size, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
        for p in directory.iterdir()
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
