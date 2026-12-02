"""Offline real candidate publication and Core bridge; no native process runs."""

import hashlib
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]

from indexed_candidate import install  # noqa: E402

from git_harness.history import HistoryConflict  # noqa: E402


def test_fresh_complete_candidate_matches_retained_original_and_refuses_replacement(tmp_path):
    root, output = tmp_path / "root", tmp_path / "out"
    (root / "work").mkdir(parents=True)
    output.mkdir()
    candidate = install(root, output)
    profile = root / "home/.gemini/antigravity-cli"
    assert len(candidate["selection_files"]) == 3
    for name, facts in candidate["selection_files"].items():
        actual = (
            profile / "conversations" / name
            if name.endswith(".db") and name != "conversation_summaries.db"
            else profile / name
        )
        raw = actual.read_bytes()
        assert len(raw) == facts["bytes"] and hashlib.sha256(raw).hexdigest() == facts["sha256"]
        retained = output / (
            "candidate.db" if name == candidate["native_id"] + ".db" else "candidate-" + name
        )
        assert retained.read_bytes() == raw
    assert not candidate["native_admission_verified"]
    import pytest

    with pytest.raises(HistoryConflict, match="already exist"):
        install(root, output, candidate["native_id"], candidate["trajectory_id"])

