"""Controlled draft never belongs in the mock request; Native0."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from busy_probe import DRAFT  # noqa: E402
from configured_draft_fixture import classify, validate_seed  # noqa: E402
from resume_fixture import REPLY, SECOND, SEED  # noqa: E402


def test_ordered_context_accepts_only_the_submitted_message_and_reports_no_draft():
    value = {
        "contents": [
            {"role": role, "parts": [{"text": text}]}
            for role, text in [("user", SEED), ("model", REPLY), ("user", SECOND)]
        ]
    }
    validate_seed(value, 1)
    assert classify(value)["unsubmitted_draft_occurrences"] == 0
    value["contents"].append({"role": "user", "parts": [{"text": DRAFT}]})
    with pytest.raises(ValueError, match="unsubmitted draft"):
        validate_seed(value, 1)
