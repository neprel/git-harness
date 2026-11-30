"""Actual r8 graph/exit metadata regression; no Native execution or old product."""

import json
from pathlib import Path

import pytest

from git_harness.harnesses.claude import history
from tests.native.claude import channel_trace

pytestmark = pytest.mark.unit
FIXTURES = Path(__file__).parents[1] / "fixtures/claude"


def test_actual_full_channel_graph_preserves_attachments_and_canonical_user():
    graph = json.loads((FIXTURES / "channel-2.1.295-graph.json").read_text())
    extra = {
        "index",
        "line_sha256",
        "keys",
        "omitted_fields_sha256",
        "message_role",
        "content_type",
        "content_sha256",
        "synthetic_content",
    }
    records = []
    for row in graph:
        record = {key: value for key, value in row.items() if key not in extra}
        if "message_role" in row:
            # Only unrelated message bytes were redacted; every actual edge and
            # selected synthetic text survives. No linear graph is substituted.
            record["message"] = {
                "role": row["message_role"],
                "content": row.get("synthetic_content", "redacted metadata"),
            }
        records.append(record)
    raw = b"".join(json.dumps(record).encode() + b"\n" for record in records)
    user, assistant = graph[5], graph[10]
    result = history.decode(raw, user["sessionId"], Path(user["cwd"]))
    assert [event.role for event in result.events] == ["user", "assistant"]
    assert [event.provenance.record_index for event in result.events] == [5, 10]
    assert [event.provenance.source_id for event in result.events] == [
        user["uuid"],
        assistant["uuid"],
    ]
    assert result.events[0].content.text == user["synthetic_content"]
    assert result.events[1].content.text == assistant["synthetic_content"][0]["text"]
    assert all(row["type"] == "attachment" for row in graph[6:10])
    assert result.cursor.record_count == 20
    assert not history.decode(raw, user["sessionId"], Path(user["cwd"]), result.cursor).events


def test_actual_split_exit_and_original_worker_signal_survive_current_parser():
    state = json.loads((FIXTURES / "channel-2.1.295-shutdown.json").read_text())
    trace = (FIXTURES / "channel-2.1.295-shutdown.trace").read_text()
    proof = channel_trace.lifecycle_ordering(trace, state)
    assert proof["managed_hook_seconds"] == "0.731798"
    assert proof["parent_exit_syntax"].startswith("split")
    assert proof["original_worker_signalled_by_hook"]
    assert proof["stdin_eof"] == "not inferred"


@pytest.mark.parametrize("bad", ["no_resume", "foreign_resume", "nonzero", "wrong_worker"])
def test_current_parser_rejects_missing_or_foreign_evidence(bad):
    state = json.loads((FIXTURES / "channel-2.1.295-shutdown.json").read_text())
    trace = (FIXTURES / "channel-2.1.295-shutdown.trace").read_text()
    if bad == "no_resume":
        trace = "\n".join(line for line in trace.splitlines() if "exit_group resumed" not in line)
    elif bad == "foreign_resume":
        trace = trace.replace("61    1796006551.862434", "999   1796006551.862434")
    elif bad == "nonzero":
        state["native_exit"] = 1
    else:
        state["timer"]["pid"] = 999
    with pytest.raises((AssertionError, ValueError, StopIteration)):
        channel_trace.lifecycle_ordering(trace, state)
