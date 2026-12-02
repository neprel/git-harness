"""Exact observed default layout, preserving modal/paste/cursor refusals."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from foreground_fixture import MODEL, SELECTOR  # noqa: E402
from foreground_oracle import composer_candidate, inspect_composer  # noqa: E402
from terms_probe import composer_candidate as previous_candidate  # noqa: E402

FRAME = "Gemini API key\n> \nGemini 3.1 Pro · low"


def test_exact_default_and_old_fixture_remain_distinct():
    assert composer_candidate(FRAME)
    assert not previous_candidate(FRAME)
    old = FRAME.replace("Gemini 3.1 Pro", "Gemini 3.8 Flash")
    assert previous_candidate(old)
    assert not composer_candidate(old)
    assert not composer_candidate(FRAME.replace("3.1", "unknown"))
    assert SELECTOR == "gemini-3.1-pro-low"
    assert MODEL == "gemini-3.1-pro-preview"


@pytest.mark.parametrize(
    "modal",
    [
        "approve",
        "permission request",
        "Terms of Service",
        "trust this",
        "sign in",
        "esc to interrupt",
    ],
)
def test_default_model_does_not_bypass_modals(modal):
    assert not composer_candidate(FRAME + "\n" + modal)


def test_exact_empty_readback_still_requires_cursor_and_paste():
    assert inspect_composer(FRAME, (2, 1), b"\x1b[?2004h", "")["verified"]
    assert not inspect_composer(FRAME, (1, 1), b"\x1b[?2004h", "")["verified"]
    assert not inspect_composer(FRAME, (2, 1), b"", "")["verified"]
    assert not inspect_composer(FRAME + "\n>", (2, 1), b"\x1b[?2004h", "")["verified"]
