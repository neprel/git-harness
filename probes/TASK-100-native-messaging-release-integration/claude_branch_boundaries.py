"""Read-only synthetic boundaries for the CURRENT selector, not a new selector.

Run from works/ with uv run python ../probes/.../claude_branch_boundaries.py.
All records are synthetic. Counterfactual markers stay in memory; no Native file
is read or changed. These checks do not establish Native selection authority.
"""

import copy
import json
import tempfile
from dataclasses import fields, replace
from pathlib import Path

from claude_channel_leaf_control import IDS, SID, encode, pair

from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.harnesses.claude.history import decode
from git_harness.history import HistoryConflict


def conflict(operation):
    try:
        operation()
    except HistoryConflict:
        return
    raise AssertionError("expected refusal")


def main():
    with tempfile.TemporaryDirectory() as directory:
        cwd = Path(directory).resolve()
        initial = pair(cwd, IDS[0], IDS[1], None, "synthetic first")
        marker = {"type": "last-prompt", "sessionId": SID, "leafUuid": IDS[1]}
        initial.append(marker)
        before = decode(encode(initial), SID, cwd)
        addition = pair(cwd, IDS[2], IDS[3], IDS[1], "synthetic second")
        addition[-1]["message"]["stop_reason"] = "end_turn"
        completed = initial + addition
        held = decode(encode(completed), SID, cwd, before.cursor)
        assert not held.events and held.cursor == before.cursor

        # A completed assistant and a unique edge still do not change current
        # selection. Naming the same bytes "lag" or "intentional selection"
        # supplies no machine-verifiable discriminator.
        interpretations = {"lag": encode(completed), "selection": encode(completed)}
        assert interpretations["lag"] == interpretations["selection"]
        assert all(len(decode(value, SID, cwd).events) == 2 for value in interpretations.values())

        pending = initial + addition[:1]
        assert not decode(encode(pending), SID, cwd, before.cursor).events
        incomplete_tool = copy.deepcopy(completed)
        incomplete_tool[-1]["message"]["content"] = [
            {"type": "tool_use", "id": "synthetic_pending", "name": "read", "input": {}}
        ]
        assert not decode(encode(incomplete_tool), SID, cwd, before.cursor).events
        conflict(lambda: decode(encode(completed)[:-1], SID, cwd, before.cursor))

        fork = copy.deepcopy(addition)
        fork[0]["uuid"] = "38000000-0000-4000-8000-000000000007"
        fork[1]["uuid"] = "38000000-0000-4000-8000-000000000008"
        fork[1]["parentUuid"] = fork[0]["uuid"]
        assert not decode(encode(completed + fork), SID, cwd, before.cursor).events
        # A newer explicit marker to the old anchor does not authorize its
        # descendants. An explicit marker to the new leaf advances selection.
        assert not decode(encode(completed + [marker]), SID, cwd, before.cursor).events
        selected = completed + [{**marker, "leafUuid": IDS[3]}]
        advanced = decode(encode(selected), SID, cwd, before.cursor)
        assert len(advanced.events) == 2
        assert not decode(encode(selected), SID, cwd, advanced.cursor).events
        conflict(lambda: decode(encode(selected + [marker]), SID, cwd, advanced.cursor))

        wrong = copy.deepcopy(completed)
        wrong[-1]["sessionId"] = "38000000-0000-4000-8000-000000000009"
        conflict(lambda: decode(encode(wrong), SID, cwd, before.cursor))
        changed = copy.deepcopy(selected)
        changed[0]["message"]["content"] += "changed prefix"
        conflict(lambda: decode(encode(changed), SID, cwd, before.cursor))
        legacy = replace(before.cursor, format_version="claude-2.1.209+2.1.295-graph-v2")
        conflict(lambda: decode(encode(selected), SID, cwd, legacy))

        # The decoder has no liveness argument, and the request has no explicit
        # closed-export attestation. An absent owner is not such an attestation.
        assert "closed" not in {field.name for field in fields(ReadHistoryRequest)}
        print(json.dumps({"current_selector_boundaries": "PASS", "new_selection_authority": False}))


if __name__ == "__main__":
    main()
