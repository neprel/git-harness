"""Offline qualification of current configured actual tmux draft-preservation evidence; Native0."""

import hashlib
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path.cwd())]
from configured_draft_probe import expected_turns  # noqa: E402
from semantic_probe import complete_trace  # noqa: E402

from tests.support.native_isolation import audit_network  # noqa: E402

probe = Path(__file__).parent
root = probe / "configured-tmux-corrected-result"
driver = json.loads((root / "driver.json").read_text())
capsule = json.loads((root / "capsule.json").read_text())
report = json.loads((root / "terms.json").read_text())
raw = (root / "network.trace").read_bytes()
audit_network(raw.decode())
assert complete_trace(raw, capsule["controller_exit"], report)
assert driver["execution_attempts"] == 1 and driver["exit"] == capsule["exit"] == 0
assert driver["export_exit"] == driver["remove_exit"] == 0 and driver["removal_verified"]
assert report["current_core_idle_with_draft"]
assert report["draft_readback_before_send"] and report["draft_retained_after_turns"]
assert report["draft_oracle_before"]["verified"] and report["draft_oracle_after"]["verified"]
assert all(
    x["structure"]["unsubmitted_draft_occurrences"] == 0 for x in report["provider"]["requests"]
)
assert report["native_send"]["result"]["status"] == "accepted"
assert report["native_send"]["result"]["installed_common_message"]
assert report["native_send"]["result"]["different_caller_home"]
assert report["completed_send_turn"] and report["native_prefix_same"]
assert report["history"]["codec"]["events"] == expected_turns()
assert report["provider"]["main"] == 2 and not report["provider"]["rejected"]
sid = report["native_send"]["native_id"]
stops = [json.loads(p.read_text()) for p in root.glob("hook-Stop-*.json")]
assert any(
    s.get("origin_verified")
    and s.get("ppid") == report["owner"]["pid"]
    and s.get("fully_idle") is True
    and s.get("continuation_active") is False
    and s.get("conversation_id") == sid
    for s in stops
)
tmux = report["native_tmux"]
assert tmux["native_pane_environment"] and tmux["native_pid_differs_from_client"]
assert tmux["native_executable_verified"]
assert tmux["native_pid"] == report["owner"]["pid"]
assert tmux["native_birth"] == report["owner"]["birth"]
assert tmux["attached_client_pid"] != tmux["native_pid"]
ledger = {
    p.name: {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    for p in sorted(root.iterdir())
}
(probe / "configured-tmux-corrected-result-hashes.json").write_text(
    json.dumps(ledger, indent=2) + "\n"
)
qualified = {
    "native_executions": 0,
    "actual_exit": 0,
    "audit_passed": True,
    "trace_complete": True,
    "trace_bytes": len(raw),
    "artifacts": len(ledger),
    "current_core_idle_with_draft": True,
    "exact_unsubmitted_draft_before_after": True,
    "draft_occurrences_in_requests": 0,
    "installed_different_home": True,
    "mock_main": 2,
    "mock_rejected": 0,
    "portable_messages": 4,
    "original_prefix_verified": True,
    "current_fully_idle_stop": True,
    "remove_exit": 0,
    "removal_verified": True,
    "duration_seconds": (driver["finished_at_ns"] - driver["started_at_ns"]) / 1e9,
    "actual_native_tmux_pane_verified": True,
    "terminal_fallback_acceptance": False,
    "native_exit_acceptance": False,
    "full_task_acceptance": False,
}
(probe / "configured-tmux-corrected-offline.json").write_text(
    json.dumps(qualified, indent=2) + "\n"
)
print(json.dumps(qualified))
