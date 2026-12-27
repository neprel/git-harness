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
    assert report["controller"]["fresh_timer_exited_after_native_exit"]
    assert report["controller"]["clear_sid"] != report["controller"]["first_sid"]
    assert report["controller"]["known_remaining"] == []
    assert 2 <= report["provider_requests"] <= 4
    assert report["controller"]["managed_resume_inbox_turn"]
    assert set(report["controller"]["managed_inbox"]) == {"fresh", "resume"}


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
    assert controller["canonical_identities_preserved_with_two_new_events"]
    assert controller["native_prefix_preserved"]
    assert controller["reuse_after_normal_finalization"]
    assert controller["known_remaining"] == []
    assert 1 <= report["provider_requests"] <= 2


def test_channels_existing_tui(request, monkeypatch, tmp_path):
    # Stable existing node identity; Channels is the superseded fixture transport.
    with tempfile.TemporaryDirectory(prefix="gh-claude-inbox-", dir="/tmp") as directory:
        report = exercise(
            request,
            monkeypatch,
            tmp_path / "inbox-evidence",
            Path(directory) / "native",
            direct=True,
        )
    assert report["result"] == "passed", report
    assert report["controller"]["native_exit"] == 0
    assert report["controller"]["explicit_history_pair"]
    assert report["controller"]["callbacks_no_bulk_history"]
    assert report["controller"]["external_timer_explicit_cleanup"]
