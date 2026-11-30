"""Reduced graph regression using r7 captured channel USER flags/content.

The retained bundle has selected rows, not complete native JSONL. This fixture
supplies normal pin/cwd/SID envelopes and reduces assistant ancestry to the user;
it is an independent codec reproduction, not byte-for-byte upstream evidence.
"""
import json
from pathlib import Path

from git_harness.harnesses.claude.history import decode


def test_observed_channel_user_is_preserved_with_its_assistant():
    rows = json.loads((Path(__file__).parent.parent / "observation-native-result-r7/synthetic-transcript-rows.json").read_text())
    sid = "27000000-0000-4000-8000-000000000001"
    cwd = Path("/tmp/task027-observation/work")
    records = []
    for index, row in enumerate(rows):
        record = {
            "type": row["type"], "uuid": row["uuid"],
            "parentUuid": rows[index - 1]["uuid"] if index else None,
            "sessionId": sid, "cwd": str(cwd), "version": "2.1.295",
            "message": {"role": row["message_role"], "content": row["synthetic_content"][0] if row["content_type"] == "str" else [{"type": "text", "text": text} for text in row["synthetic_content"]]},
        }
        if row["isMeta"] is not None:
            record["isMeta"] = row["isMeta"]
        records.append(record)
    raw = b"".join((json.dumps(row, ensure_ascii=False) + "\n").encode() for row in records)
    snapshot = decode(raw, sid, cwd)
    actual = [(event.role.value, event.content.text) for event in snapshot.events]
    assert actual == [("user", rows[0]["synthetic_content"][0]), ("assistant", rows[1]["synthetic_content"][0])]
