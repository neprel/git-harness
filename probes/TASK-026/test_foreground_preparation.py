import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from foreground_probe import completed_lifecycle, expected_turns  # noqa: E402


def test_lifecycle_gate_requires_actual_normal_exit_and_original_cleanup_facts():
    report = {
        "native_send": {"result": {"status": "accepted"}},
        "completed_send_turn": True,
        "native_prefix_same": True,
        "saw_api_reply": True,
        "saw_user_status": True,
        "history": {"codec": {"events": expected_turns()}},
        "verified_ids": ["fixture-id"],
        "forced": False,
        "exit_before_fixture_cleanup": 0,
        "lifecycle": {
            "exit_eof": True,
            "automatic_finalization_verified": True,
            "native_original_process_ended": True,
            "original_worker_pids_ended": True,
        },
    }
    assert completed_lifecycle(report)
    for key in report["lifecycle"]:
        changed = copy.deepcopy(report)
        changed["lifecycle"][key] = False
        assert not completed_lifecycle(changed)
    changed = copy.deepcopy(report)
    changed["forced"] = True
    assert not completed_lifecycle(changed)
    changed = copy.deepcopy(report)
    changed["exit_before_fixture_cleanup"] = 137
    assert not completed_lifecycle(changed)
