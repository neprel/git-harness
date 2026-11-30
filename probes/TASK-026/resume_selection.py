"""Bounded facts for the two MIT-documented picker/cache paths; no value export."""

import hashlib
import sqlite3
from contextlib import closing


def observe(root):
    profile = root / "home/.gemini/antigravity-cli"
    result = {}
    database = profile / "conversation_summaries.db"
    result[database.name] = {"exists": database.exists()}
    if database.exists():
        assert database.is_file() and not database.is_symlink()
        assert database.stat().st_size <= 32 * 1024 * 1024
        with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            found = db.execute(
                "SELECT type FROM sqlite_master WHERE name='conversation_summaries'"
            ).fetchall()
            if found == [("table",)]:
                result[database.name]["columns"] = db.execute(
                    "PRAGMA table_info(conversation_summaries)"
                ).fetchall()
                result[database.name]["count"] = db.execute(
                    "SELECT count(*) FROM conversation_summaries"
                ).fetchone()[0]
    cache = profile / "jetbox_summaries_proto.pb"
    result[cache.name] = {"exists": cache.exists()}
    if cache.exists():
        assert cache.is_file() and not cache.is_symlink()
        assert cache.stat().st_size <= 2 * 1024 * 1024
        raw = cache.read_bytes()
        result[cache.name].update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    return result
