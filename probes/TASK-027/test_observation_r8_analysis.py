"""Offline parser counterexamples and retained actual evidence; no Native calls."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
from observation_capsule import lifecycle_ordering  # noqa: E402
from observation_r8_analysis import analyze, exit_zero, trace_rows  # noqa: E402


def test_split_exit_is_not_lost_but_needs_resume_and_external_status():
    rows = trace_rows(
        "10 100.100 exit_group(0 <unfinished ...>\n10 100.200 <... exit_group resumed>) = ?"
    )
    stamp, form = exit_zero(rows, 10, confirmed_status=0)
    assert str(stamp) == "100.100" and form.startswith("split")
    with pytest.raises(AssertionError):
        exit_zero(rows[:1], 10, confirmed_status=0)
    with pytest.raises(AssertionError):
        exit_zero(rows, 10, confirmed_status=1)


def test_wrong_pid_resume_and_nonzero_exit_are_not_promoted():
    with pytest.raises(AssertionError):
        exit_zero(
            trace_rows(
                "10 100.100 exit_group(0 <unfinished ...>\n11 100.200 <... exit_group resumed>) = ?"
            ),
            10,
            confirmed_status=0,
        )
    with pytest.raises(AssertionError):
        exit_zero(trace_rows("10 100.100 exit_group(1) = ?"), 10, confirmed_status=0)


def test_retained_actual_r8_qualified_proofs_preserve_failed_capsule():
    folder = Path(__file__).parent / "observation-native-result-r8"
    with pytest.raises(ValueError, match="min"):
        lifecycle_ordering(
            (folder / "observation.trace").read_text(),
            json.loads((folder / "controller.json").read_text()),
        )
    result = analyze(folder)
    assert result["capsule_result"] == "failed" and result["driver_exit"] == 1
    assert result["original_timer_signalled_by_managed_hook"] is True
    assert result["canonical_roles_after_automatic_end"] == ["user", "assistant"]
    assert result["full_graph_rows"] == 22
    assert len(result["actual_assistant_to_user_chain"]) == 6
