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


def test_cursor_composer_allows_old_user_rows_and_still_refuses_modals_duplicates_and_wrong_text():
    from draft_oracle import inspect_composer

    frame = (
        "Gemini API key\n> earlier user question\n  prior reply\n> "
        + DRAFT
        + "\nGemini 3.8 Flash · low"
    )
    cursor = (len(DRAFT) + 2, 3)
    output = b"\x1b[?2004h"
    facts = inspect_composer(frame, cursor, output, DRAFT)
    assert facts["verified"] and facts["prefixed_rows"] == 2 and facts["exact_composer_rows"] == 1
    assert not inspect_composer(frame + "\napprove", cursor, output, DRAFT)["verified"]
    assert not inspect_composer(frame + "\n> " + DRAFT, cursor, output, DRAFT)["verified"]
    assert not inspect_composer(frame, cursor, output, "different")["verified"]
    assert not inspect_composer(frame, (1, 3), output, DRAFT)["verified"]
    assert not inspect_composer(frame, cursor, output + b"\x1b[?2004l", DRAFT)["verified"]
