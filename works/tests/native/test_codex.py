"""Opt-in pinned Linux ARM Docker acceptance of the current Codex adapter.

Promoted from TASK-011's independently accepted full composition. The test uses
current package code, not a historical archive, wheel or passing report.
"""

import tempfile
from pathlib import Path

import pytest

from tests.native.codex.capsule import exercise

pytestmark = pytest.mark.native


def test_owned_core_composition(request, monkeypatch, tmp_path):
    with tempfile.TemporaryDirectory(prefix="gh-codex-suite-", dir="/tmp") as directory:
        report = exercise(
            request, monkeypatch, tmp_path / "codex-evidence", Path(directory) / "native"
        )
    assert report["result"] == "passed"
    controller = report["controller"]
    assert controller["late_original_checkpoint_has_no_successor_effects"]
    assert controller["native_import_config_no_provider_HTTP"]
    assert controller["A_C_same_native_cwd_intentionally_shared_canonical_distinct_descriptors"]
    assert controller["other_native_connection_survives_view_exit"]
    assert any(
        view.get("parent_restored_worker_stopped_with_backend_alive")
        for view in controller["views"]
    )


def test_ordinary_shared_daemon_gate(request, monkeypatch, tmp_path):
    with tempfile.TemporaryDirectory(prefix="gh-co-", dir="/tmp") as directory:
        report = exercise(
            request,
            monkeypatch,
            tmp_path / "codex-ordinary-evidence",
            Path(directory) / "native",
            ordinary=True,
        )
    assert report["result"] == "passed"
    assert report["controller"]["ordinary_shared_daemon_gate"] is True
