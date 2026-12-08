"""Opt-in latest Pi Linux ARM/macOS Intel current-runtime acceptance; fixed local responses only."""

import tempfile
from pathlib import Path

import pytest

from tests.native.pi.capsule import exercise

pytestmark = pytest.mark.native


def test_owned_core_composition(request, monkeypatch, tmp_path):
    with tempfile.TemporaryDirectory(prefix="gh-pi-suite-", dir="/tmp") as directory:
        report = exercise(
            request, monkeypatch, tmp_path / "pi-evidence", Path(directory).resolve() / "native"
        )
    assert report["result"] == "passed"
    assert report["provider_requests"] == 3 and report["auxiliary_requests"] == 0
