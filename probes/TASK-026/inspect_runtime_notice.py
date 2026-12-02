"""Pinned AgentMessage type + known synthetic hidden notice; DATA ONLY/Native0."""

import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from inspect_incoming_schema import PIN, descriptors

from git_harness.harnesses.antigravity import history
from git_harness.harnesses.antigravity.wire import fields, one


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    matches = list(descriptors(raw, "AgentMessage"))
    assert len(matches) == 1
    offset, descriptor, row = matches[0]
    selected = []
    for n, k, value in row:
        if (n, k) != (2, 2):
            continue
        item = fields(value)
        if one(item, 3, 0) in (3, 4, 11):
            selected.append(
                {
                    "name": one(item, 1, 2).decode(),
                    "number": one(item, 3, 0),
                    "type": one(item, 5, 0),
                }
            )
    assert selected == [
        {"name": "sender", "number": 3, "type": 9},
        {"name": "hide_from_user", "number": 11, "type": 8},
        {"name": "content", "number": 4, "type": 9},
    ]
    probe = Path(__file__).parent
    artifact = probe / "configured-label-result/admission-final-native-snapshot.db"
    before = artifact.read_bytes()
    data = bytearray(before)
    data[18:20] = b"\x01\x01"
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(data)
        payload = db.execute(
            "SELECT step_payload FROM steps WHERE idx=3 AND step_type=101"
        ).fetchone()[0]
    message = fields(one(fields(one(fields(payload), 114, 2)), 4, 2))
    sender, hidden, content = one(message, 3, 2), one(message, 11, 0), one(message, 4, 2)
    assert sender == b"system" and hidden == 1 and len(content) == 249
    sid = json.loads((probe / "configured-label-result/terms.json").read_text())["candidate"][
        "native_id"
    ]
    original = history.decode((probe / "configured-label-result/candidate.db").read_bytes(), sid)
    projected = history.decode(before, sid, original.cursor)
    from resume_fixture import SECOND

    assert len(projected.events) == 1 and projected.events[0].content.text == SECOND
    assert projected.cursor.record_count == 4 and original.cursor.record_count == 2
    assert any(
        x.reason == "antigravity.omitted_runtime_system_message" and x.count == 1
        for x in projected.losses
    )
    assert artifact.read_bytes() == before
    return {
        "native_executions": 0,
        "artifact_sha256": PIN,
        "descriptor": {
            "offset": hex(offset),
            "sha256": hashlib.sha256(descriptor).hexdigest(),
            "fields": selected,
        },
        "corrected_projection": {
            "source_sha256": hashlib.sha256(Path(history.__file__).read_bytes()).hexdigest(),
            "format": projected.cursor.format_version,
            "imported_prefix_verified": True,
            "exact_new_user_only": True,
            "initial_records": 2,
            "final_records": 4,
            "hidden_runtime_loss": 1,
        },
        "known_notice": {
            "snapshot_sha256": hashlib.sha256(before).hexdigest(),
            "index": 3,
            "sender": "system",
            "hide_from_user": True,
            "content_bytes": len(content),
            "content_sha256": hashlib.sha256(content).hexdigest(),
        },
        "limits": (
            "only hidden+system runtime note; not all hidden/external agent messages; "
            "no body export"
        ),
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
