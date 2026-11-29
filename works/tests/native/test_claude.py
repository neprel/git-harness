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
    assert report["provider_requests"] == 2
