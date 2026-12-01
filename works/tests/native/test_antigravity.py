"""Opt-in pinned Antigravity; current wheel, private Docker and fixed replies."""

import pytest

from tests.native.antigravity.capsule import exercise

pytestmark = pytest.mark.native


def test_existing_tui_core_and_completed_turns(request, tmp_path):
    result = exercise(request, tmp_path / "antigravity-evidence", checkpoint_only=True)
    assert result["result"] == "passed"
    state = result["controller"]
    assert state["diagnostic_managed_wrapper"] is False
    assert state["provider"]["main"] == 4 and not state["provider"]["rejected"]
    assert state["regular_original_owner_before_checkpoint_turn"]
    assert state["checkpoint_only"] and state["nested_public_sync_repeat_noop"]
    assert state["nested_automatic_checkpoint_before_explicit_sync"]
    assert state["regular_automatic_checkpoint_before_explicit_sync"]
    assert state["disabled_history_not_created"] and state["public_sync_repeat_noop"]
    assert state["primary_native_exit"] == state["receiving_native_exit"] == 0
