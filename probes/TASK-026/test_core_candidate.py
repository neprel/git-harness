"""Exercise exact Native-case Core helper offline with real writer/files/transactions."""

import hashlib
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
import core_candidate  # noqa: E402
from resume_fixture import REPLY, SECOND, SECOND_REPLY, SEED  # noqa: E402

from git_harness.harnesses.antigravity import history, native, runtime, selection  # noqa: E402
from git_harness.history import (  # noqa: E402
    EventKind,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    canonical_event_id,
)


def test_exact_core_import_recovery_reuse_and_suffix_helper(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    home, work, binary, output = root / "home", root / "work", root / "bin", root / "evidence"
    for p in (home, work, binary, output):
        p.mkdir(exist_ok=True)
    client = binary / "agy"
    client.write_bytes(b"data only, never execute")
    client.chmod(0o700)
    monkeypatch.setattr(native, "PIN", hashlib.sha256(client.read_bytes()).hexdigest())
    monkeypatch.setattr(native, "SUPPORTED", True)
    monkeypatch.setattr(runtime.psutil, "process_iter", lambda *args: iter(()))
    environment = {
        "HOME": str(home),
        "PATH": str(binary),
        "GIT_HARNESS_DIR": ".sessions",
        "GIT_HARNESS_FILE": "chosen.json",
    }
    events = []
    for i, (role, text) in enumerate(
        [
            (Role.USER, SEED),
            (Role.ASSISTANT, REPLY),
            (Role.USER, SECOND),
            (Role.ASSISTANT, SECOND_REPLY),
        ]
    ):
        p = Provenance("fixture", "source", i)
        events.append(
            PortableEvent(canonical_event_id(p), p, EventKind.MESSAGE, MessageContent(text), role)
        )
    sid, trajectory = "11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222"
    raw = history.serialize_candidate(events[:2], sid, trajectory, work, "2026-11-30T00:00:00Z")[0]
    index, _ = selection.render(raw, sid, trajectory, work, "2026-11-30T00:00:00Z")
    profile = home / ".gemini/antigravity-cli"
    profile.mkdir(parents=True)
    (profile / "conversations").mkdir()
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(index)
        db.execute("DELETE FROM conversation_summaries")
        db.commit()
        (profile / "conversation_summaries.db").write_bytes(db.serialize())
    (profile / "jetbox_summaries_proto.pb").write_bytes(b"")
    target = runtime.selected(work, environment)
    imported = core_candidate.install(root, output, lambda: None, 10, target, environment)
    assert imported["core_import"]["pending_cleared"]
    assert imported["core_import"]["native_candidates"] == 1
    sid, trajectory = imported["native_id"], imported["trajectory_id"]
    append = history.serialize_candidate(events, sid, trajectory, work, "2026-11-30T00:00:00Z")[0]
    with (
        closing(sqlite3.connect(":memory:")) as additions,
        closing(sqlite3.connect(profile / "conversations" / (sid + ".db"))) as db,
    ):
        additions.deserialize(append)
        rows = additions.execute("SELECT * FROM steps WHERE idx>=2 ORDER BY idx").fetchall()
        db.executemany("INSERT INTO steps VALUES(?,?,?,?,?,?,?,?,?,?,?)", rows)
        db.commit()
    result = core_candidate.checkpoint(root, output, target, environment, 10)
    assert result == {
        "canonical_messages": 4,
        "added_messages": 2,
        "original_prefix_unchanged": True,
        "repeat_added_messages": 0,
        "repeat_index_bytes_unchanged": True,
    }
