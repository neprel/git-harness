"""Synthetic current-behavior control; NEVER append markers to Native history.

Run from works/ with uv run python and this file path.
The second marker below is only an in-memory counterfactual demonstrating the
existing selector. It is not a repair, completion proof, or approved algorithm.
"""

import json
import tempfile
from pathlib import Path

from git_harness.harnesses.claude.history import decode

SID = "38000000-0000-4000-8000-000000000001"
IDS = [f"38000000-0000-4000-8000-{number:012d}" for number in range(2, 6)]


def encode(rows):
    return b"".join((json.dumps(row) + "\n").encode() for row in rows)


def pair(cwd, user, assistant, parent, text):
    common = {"sessionId": SID, "cwd": str(cwd), "version": "2.1.358"}
    return [
        {
            **common,
            "type": "user",
            "uuid": user,
            "parentUuid": parent,
            "isMeta": True,
            "isSidechain": False,
            "message": {
                "role": "user",
                "content": '<channel source="git-harness">\n' + text + "\n</channel>",
            },
        },
        {
            **common,
            "type": "assistant",
            "uuid": assistant,
            "parentUuid": user,
            "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": "fixed synthetic reply"}],
            },
        },
    ]


def main():
    with tempfile.TemporaryDirectory() as directory:
        cwd = Path(directory).resolve()
        prefix = pair(cwd, IDS[0], IDS[1], None, "first synthetic notification")
        prefix.append({"type": "last-prompt", "sessionId": SID, "leafUuid": IDS[1]})
        baseline = decode(encode(prefix), SID, cwd)
        suffix = pair(cwd, IDS[2], IDS[3], IDS[1], "resumed synthetic notification")
        raw = encode(prefix + suffix)
        held = decode(raw, SID, cwd)
        incremental = decode(raw, SID, cwd, baseline.cursor)
        assert len(held.events) == 2 and not incremental.events
        assert held.cursor.record_count == incremental.cursor.record_count == len(prefix)
        # Counterfactual synthetic marker only; never written to any Native file.
        selected = raw + encode([{"type": "last-prompt", "sessionId": SID, "leafUuid": IDS[3]}])
        advanced = decode(selected, SID, cwd, baseline.cursor)
        assert len(advanced.events) == 2
        print(
            json.dumps(
                {
                    "physical_records": len(prefix + suffix),
                    "held_records": held.cursor.record_count,
                    "full_events": len(held.events),
                    "incremental_events": len(incremental.events),
                    "counterfactual_marker_incremental_events": len(advanced.events),
                }
            )
        )


if __name__ == "__main__":
    main()
