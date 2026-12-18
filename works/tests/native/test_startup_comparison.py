"""TASK059 explicitly selected isolated research, excluded from release acceptance map."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

pytestmark = pytest.mark.native
# The real autouse fixture clears the environment after collection. Retain only these
# two explicitly supplied research inputs; never preserve the caller's whole environment.
_SELECTED_AT_COLLECTION = os.environ.get("GIT_HARNESS_TASK059_COMPARISON") == "1"
_EVIDENCE_AT_COLLECTION = os.environ.get("GIT_HARNESS_TASK059_PRIVATE_EVIDENCE")


def test_codex_startup_comparison(request, monkeypatch, tmp_path):
    assert _SELECTED_AT_COLLECTION
    assert sys.platform == "linux" and Path("/.dockerenv").is_file()
    from tests.native.codex.capsule import exercise

    assert _EVIDENCE_AT_COLLECTION is not None
    evidence = Path(_EVIDENCE_AT_COLLECTION)
    assert evidence.is_absolute() and evidence.parent.is_dir() and not evidence.exists()
    with tempfile.TemporaryDirectory(prefix="gh-task059-codex-", dir="/tmp") as root:
        report = exercise(
            request,
            monkeypatch,
            evidence,
            Path(root) / "native",
            comparison=True,
        )
    assert report["result"] == "passed"


def test_claude_startup_comparison(request, monkeypatch, tmp_path):
    assert _SELECTED_AT_COLLECTION
    assert sys.platform == "linux" and Path("/.dockerenv").is_file()
    from tests.native.claude.channel_capsule import exercise

    assert _EVIDENCE_AT_COLLECTION is not None
    evidence = Path(_EVIDENCE_AT_COLLECTION)
    assert evidence.is_absolute() and evidence.parent.is_dir() and not evidence.exists()
    evidence.mkdir(mode=0o700)
    for name, plain in (("plain", True), ("opted-in", False)):
        with tempfile.TemporaryDirectory(prefix="gh-task059-claude-", dir="/tmp") as root:
            report = exercise(
                request,
                monkeypatch,
                evidence / name,
                Path(root) / "native",
                comparison_plain=plain,
                comparison_capture=True,
            )
        assert report["result"] == "passed"
