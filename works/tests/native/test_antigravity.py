"""Pinned Antigravity; current wheel, private OS confinement and fixed replies."""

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
    assert state["nested_explicit_checkpoint_before_repeat_sync"]
    assert state["regular_automatic_checkpoint_before_explicit_sync"]
    assert state["disabled_history_not_created"] and state["public_sync_reconciles_history"]
    assert state["primary_native_exit"] == state["receiving_native_exit"] == 0


def test_existing_tui_native_delivery_and_triggers(request, tmp_path):
    result = exercise(request, tmp_path / "antigravity-delivery", delivery_only=True)
    assert result["result"] == "passed"
    state = result["controller"]
    assert state["delivery_only"] and not state["checkpoint_only"]
    assert state["native_limit"] == 1 and state["fixed_main_limit"] == 5
    assert state["fixed_aux_limit"] == 2
    assert state["provider"]["main"] == 5 and not state["provider"]["rejected"]
    assert state["busy_from_admitted_once"] and state["watcher_and_timer_completed"]
    assert state["workers_stopped"] and state["managed_history_enabled"]
    assert state["default_managed_native_delivery"]
    assert state["primary_native_exit"] == 0 and "receiving_native_exit" not in state
    assert state["final_history_after_normal_exit"]
    assert state["persisted_native_core_equal"] and state["persisted_native_loss_counts_equal"]
    assert (
        state["primary_native_canonical_events"] + state["displayed_trigger_events_not_persisted"]
        == 10
    )
    assert state["diagnostic_managed_wrapper"] is False
