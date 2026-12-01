"""Exercise exact Native-case Core helper offline with real writer/files/transactions."""

import base64
import hashlib
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
import images_core_candidate as core_candidate  # noqa: E402
from images_fixture import (  # noqa: E402
    CALL_ID,
    REPLY,
    SECOND,
    SECOND_REPLY,
    SEED,
    TOOL_INPUT,
    TOOL_NAME,
    TOOL_OUTPUT,
)

from git_harness.harnesses.antigravity import history, native, runtime, selection  # noqa: E402
from git_harness.history import (  # noqa: E402
    EventKind,
    Image,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
    canonical_event_id,
)


def test_exact_core_import_recovery_reuse_and_suffix_helper(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    home, work, binary, output = (
        root / "home",
        root / "work/agents/developer/1",
        root / "bin",
        root / "evidence",
    )
    for p in (home, work, binary, output):
        p.mkdir(exist_ok=True, parents=True)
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
    from images_fixture import PICTURES

    pictures = {
        name: (Image("image/png", base64.b64encode(data).decode()),)
        for name, data in PICTURES.items()
    }
    events = []
    for i, (role, kind, content) in enumerate(
        [
            (Role.USER, EventKind.MESSAGE, MessageContent(SEED, pictures["prior_user"])),
            (Role.ASSISTANT, EventKind.MESSAGE, MessageContent(REPLY, pictures["prior_assistant"])),
            (
                Role.ASSISTANT,
                EventKind.TOOL_CALL,
                ToolCallContent(CALL_ID, TOOL_NAME, {"text": TOOL_INPUT}),
            ),
            (
                Role.TOOL,
                EventKind.TOOL_RESULT,
                ToolResultContent(CALL_ID, TOOL_OUTPUT, pictures["tool_result"], is_error=True),
            ),
            (Role.USER, EventKind.MESSAGE, MessageContent(SECOND)),
            (Role.ASSISTANT, EventKind.MESSAGE, MessageContent(SECOND_REPLY)),
        ]
    ):
        p = Provenance("fixture", "source", i)
        events.append(PortableEvent(canonical_event_id(p), p, kind, content, role))
    sid, trajectory = "11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222"
    raw = history.serialize_candidate(events[:4], sid, trajectory, work, "2026-11-30T00:00:00Z")[0]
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
        rows = additions.execute("SELECT * FROM steps WHERE idx>=4 ORDER BY idx").fetchall()
        db.executemany("INSERT INTO steps VALUES(?,?,?,?,?,?,?,?,?,?,?)", rows)
        db.commit()
    from images_history import snapshot

    observed = snapshot(profile / "conversations" / (sid + ".db"), prefix=imported["cursor"])
    assert len(observed["codec"]["events"]) == 6
    assert observed["codec"]["events"][3]["content"]["is_error"] is True
    assert observed["codec"]["provided_prefix_verified"] is True
    result = core_candidate.checkpoint(root, output, target, environment, 10)
    assert result == {
        "canonical_events": 6,
        "added_events": 2,
        "original_prefix_unchanged": True,
        "repeat_added_events": 0,
        "repeat_index_bytes_unchanged": True,
    }

    # All retained writer references remain mandatory: private fixture is not public support.
    import pytest

    from git_harness.errors import GitHarnessError
    from git_harness.harnesses import HARNESSES
    from git_harness.history import HistoryStore
    from git_harness.launch import guard

    with pytest.raises(GitHarnessError, match="saved harness is unsupported"):
        guard(target, None, HARNESSES, 2, store=HistoryStore(target))
