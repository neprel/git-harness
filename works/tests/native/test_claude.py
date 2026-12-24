"""Opt-in current-runtime ordinary Claude Core gate; import acceptance stays open."""

import tempfile
from pathlib import Path

import pytest

from tests.native.claude.capsule import exercise

pytestmark = pytest.mark.native


def test_owned_core_ordinary(request, monkeypatch, tmp_path):
    with tempfile.TemporaryDirectory(prefix="gh-claude-suite-", dir="/tmp") as directory:
        report = exercise(
            request, monkeypatch, tmp_path / "claude-evidence", Path(directory) / "native"
        )
    assert report["result"] == "passed", report
    assert report["controller"]["normal_core_exit"] == {"fresh": 0, "resume": 0}
    assert report["controller"]["fresh_timer_stopped_by_normal_finalizer"]
    assert report["controller"]["clear_sid"] != report["controller"]["first_sid"]
    assert report["controller"]["known_remaining"] == []
    assert 3 <= report["provider_requests"] <= 4
    assert report["controller"]["managed_resume_channel_turn"]
    assert report["controller"]["managed_channels_selected"] == ["fresh", "resume"]
    assert set(report["controller"].get("managed_channels_consent", [])) <= {"fresh", "resume"}


def test_imported_core_context(request, monkeypatch, tmp_path):
    from tests.native.claude.import_capsule import exercise

    with tempfile.TemporaryDirectory(prefix="gh-claude-import-", dir="/tmp") as directory:
        report = exercise(
            request, monkeypatch, tmp_path / "claude-import-evidence", Path(directory) / "native"
        )
    assert report["result"] == "passed", report
    controller = report["controller"]
    assert controller["normal_core_exit"] == {"import": 0}
    assert controller["import_admitted_and_reused"]
    assert controller["canonical_prefix_preserved_with_two_new_events"]
    assert controller["native_prefix_preserved"]
    assert controller["reuse_after_normal_finalization"]
    assert controller["known_remaining"] == []
    assert 1 <= report["provider_requests"] <= 2


def test_channels_existing_tui(request, monkeypatch, tmp_path):
    from tests.native.claude.channel_capsule import exercise

    with tempfile.TemporaryDirectory(prefix="gh-claude-channel-", dir="/tmp") as directory:
        report = exercise(
            request, monkeypatch, tmp_path / "channels-evidence", Path(directory) / "native"
        )
    assert report["result"] == "passed", report
    lifecycle = report["managed_lifecycle"]
    if lifecycle.get("mode") == "darwin_functional_automatic_end":
        assert lifecycle["original_worker_exit_status"] in (0, 6)
        assert lifecycle["original_worker_exit_zero"] is (
            lifecycle["original_worker_exit_status"] == 0
        )
        assert lifecycle["automatic_end_before_manual_sync"]
        assert lifecycle["normal_native_exit_before_fixture_cleanup"]
        assert lifecycle["signal_sender"] == "not observed"
        assert lifecycle["kernel_exit_order"] == "not inferred"
    else:
        assert lifecycle["original_worker_signalled_by_hook"]
        assert lifecycle["hook_exit_zero_before_parent"]
    assert report["controller"]["history"]["after_automatic_end"]["events"]
