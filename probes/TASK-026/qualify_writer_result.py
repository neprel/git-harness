"""Offline qualification of one known synthetic Native receiving case; no Native run."""

import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path.cwd())]
from configured_probe import expected_turns  # noqa: E402
from semantic_probe import complete_trace  # noqa: E402

from git_harness.harnesses.antigravity.history import decode  # noqa: E402
from git_harness.harnesses.antigravity.wire import fields, one  # noqa: E402
from git_harness.history import decode_event  # noqa: E402
from tests.support.native_isolation import audit_network  # noqa: E402

probe = Path(__file__).parent
result = probe / "writer-result"
driver = json.loads((result / "driver.json").read_text())
capsule = json.loads((result / "capsule.json").read_text())
report = json.loads((result / "terms.json").read_text())
trace = (result / "network.trace").read_bytes()
audit_network(trace.decode())
assert complete_trace(trace, capsule["controller_exit"], capsule)
assert driver["execution_attempts"] == 1 and driver["exit"] == 0
assert driver["export_exit"] == driver["remove_exit"] == 0 and driver["removal_verified"]
assert capsule["completed_send_turn"] and capsule["native_turns_verified"]
sid = report["candidate"]["native_id"]
original = decode((result / "candidate.db").read_bytes(), sid)
final_bytes = (result / "admission-final-native-snapshot.db").read_bytes()
final = decode(final_bytes, sid)
delta = decode(final_bytes, sid, original.cursor)
assert [{"role": e.role.value, "text": e.content.text} for e in final.events] == expected_turns()
assert [{"role": e.role.value, "text": e.content.text} for e in delta.events] == expected_turns()[
    2:
]
assert original.cursor.record_count == 2 and final.cursor.record_count == 5
assert any(
    x.reason == "antigravity.omitted_runtime_system_message" and x.count == 1 for x in delta.losses
)
assert report["native_prefix_same"] and report["completed_prefix_rows"] == 2
assert report["core_readback"]["events"] == expected_turns()
copy = bytearray(final_bytes)
copy[18:20] = b"\x01\x01"
with closing(sqlite3.connect(":memory:")) as db:
    db.deserialize(copy)
    payload = db.execute("SELECT data FROM executor_metadata ORDER BY idx DESC LIMIT 1").fetchone()[
        0
    ]
    planner = fields(one(fields(one(fields(payload), 10, 2)), 1, 2))
    actual_model = {"id": one(planner, 28, 2).decode(), "plan_model": one(planner, 1, 0)}
assert actual_model == report["initialization"]["next_model"] == report["receiving_executor_model"]
assert actual_model != report["initialization"]["initial_model"]
stops = [json.loads(p.read_text()) for p in result.glob("hook-Stop-*.json")]
assert any(
    s.get("origin_verified")
    and s.get("ppid") == report["owner"]["pid"]
    and s.get("fully_idle") is True
    and s.get("continuation_active") is False
    and s.get("conversation_id") == sid
    for s in stops
)
provider = report["provider"]
assert provider["main"] == 1 and not provider["rejected"]
assert len(provider["requests"]) == 1
markers = [r["controlled_markers"] for r in provider["requests"][0]["structure"]["contents"]]
assert [next((k for k, v in r.items() if v), None) for r in markers] == [
    "seed",
    "reply",
    "second",
    None,
]
assert (result / "admission-final-native-snapshot.db").read_bytes() == final_bytes
core_import = json.loads((result / "core-import.json").read_text())
core_final = json.loads((result / "core-final.json").read_text())
assert core_import["interrupted_before_completion"] and core_import["pending_cleared"]
assert core_import["recovered_session"] == core_import["reused_session"] == sid
assert core_import["native_candidates"] == 1 and core_import["reuse_index_bytes_unchanged"]

initial_events = tuple(
    decode_event(line)
    for line in (result / "candidate.jsonl").read_bytes().splitlines(keepends=True)
)
final_events = tuple(
    decode_event(line)
    for line in (result / "core-final.jsonl").read_bytes().splitlines(keepends=True)
)
assert len(initial_events) == 2 and len(final_events) == 4
assert final_events[:2] == initial_events
assert [{"role": e.role.value, "text": e.content.text} for e in final_events] == expected_turns()
assert core_final["added_messages"] == 2 and core_final["repeat_added_messages"] == 0
assert core_final["original_prefix_unchanged"] and core_final["repeat_index_bytes_unchanged"]
pending = json.loads((result / "core-pending-result.json").read_text())
assert pending["candidate"]["verified"] is True
assert pending["candidate"]["source"] == {"harness": "antigravity", "session_id": sid}
ledger = {
    p.name: {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    for p in sorted(result.iterdir())
}
(probe / "writer-result-hashes.json").write_text(json.dumps(ledger, indent=2) + "\n")
qualified = {
    "native_executions": 0,
    "actual_exit": 0,
    "audit_passed": True,
    "trace_complete": True,
    "trace_bytes": len(trace),
    "artifacts": len(ledger),
    "original_prefix_verified": True,
    "portable_messages": 4,
    "delta_messages": 2,
    "cursor_records": [2, 5],
    "hidden_runtime_loss": 1,
    "actual_receiving_model": actual_model,
    "fully_idle_current_stop": True,
    "mock_main": 1,
    "mock_rejected": 0,
    "export_exit": 0,
    "remove_exit": 0,
    "removal_verified": True,
    "duration_seconds": (driver["finished_at_ns"] - driver["started_at_ns"]) / 1e9,
    "core_recorded_result_recovery": True,
    "core_reuse_one_native_write": True,
    "core_canonical_prefix_verified": True,
    "core_suffix_added": 2,
    "core_repeat_added": 0,
    "core_repeat_index_bytes_unchanged": True,
    "full_task_acceptance": False,
}
(probe / "writer-offline.json").write_text(json.dumps(qualified, indent=2) + "\n")
print(json.dumps(qualified))
