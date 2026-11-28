"""Private presentation checks against retained native captures, no live TUI."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.base import ProbeRequest
from git_harness.harnesses.codex.terminal import Snapshot, VisibleInput, match_input
from git_harness.session import NativeSession

pytestmark = pytest.mark.unit
FIXTURES = Path(__file__).parents[1] / "fixtures/codex/terminal"
CAPTURE = json.loads((FIXTURES / "capture.json").read_text())
SID = CAPTURE["session_id"]
DRAFT = CAPTURE["expected_draft"]


def snapshot(name="wide-empty"):
    meta = CAPTURE["snapshots"][name]
    return Snapshot(
        (FIXTURES / (name + ".txt")).read_text(),
        (FIXTURES / (name + "-styled.txt")).read_text(),
        int(meta["pane_width"]),
        int(meta["pane_height"]),
        int(meta["cursor_x"]),
        int(meta["cursor_y"]),
        meta["cursor_flag"] == "1",
        meta["pane_in_mode"] == "1",
        meta["pane_input_off"] == "1",
        meta["pane_dead"] == "1",
        meta["alternate_on"] == "1",
    )


def request(expected=None, *, sid=SID, harness="codex"):
    # No OS ownership is supplied: the result is visible-line evidence only.
    return ProbeRequest(NativeSession(harness, sid, Path("/tmp/task011-api/work")), 1, expected)


def edit_row(frame, index, plain, styled=None):
    rows, colors = frame.text.splitlines(), frame.styled.splitlines()
    rows[index], colors[index] = plain, plain if styled is None else styled
    return replace(frame, text="\n".join(rows) + "\n", styled="\n".join(colors) + "\n")


@pytest.mark.parametrize("name", ["wide-empty", "wide-cleared"])
@pytest.mark.parametrize("expected", [None, ""])
def test_actual_empty_captures(name, expected):
    assert match_input(snapshot(name), request(expected)) == VisibleInput(SID, "", 21)


def test_actual_ready_with_draft_is_not_empty():
    frame = snapshot("wide-unsent-draft")
    assert "Ready" in frame.text
    assert match_input(frame, request()) is None
    assert match_input(frame, request(DRAFT)) == VisibleInput(SID, DRAFT, 21)


@pytest.mark.parametrize("expected", [DRAFT[:-1], DRAFT + "x", "TASK011_UNSENT_Ω_你好 "])
def test_postpaste_requires_the_whole_expected_input(expected):
    assert match_input(snapshot("wide-unsent-draft"), request(expected)) is None


@pytest.mark.parametrize("name", ["narrow", "final"])
def test_actual_truncated_or_ended_capture_is_unknown(name):
    assert match_input(snapshot(name), request()) is None


def test_actual_restore_capture_and_cursor_metadata_are_not_coherent():
    frame = snapshot("wide-restored")
    assert frame.cursor_y == 21
    assert frame.text.splitlines()[30] == "› Ask Codex to do anything"
    assert match_input(frame, request()) is None


@pytest.mark.parametrize("sid", [SID[:-1] + "0", SID[:32], "not-a-uuid", None])
def test_full_native_identity_is_required(sid):
    assert match_input(snapshot(), request(sid=sid)) is None


def test_another_harness_is_not_a_codex_snapshot():
    assert match_input(snapshot(), request(harness="opencode")) is None


@pytest.mark.parametrize(
    "changes",
    [
        {"columns": True},
        {"rows": 0},
        {"columns": 0},
        {"columns": 28},
        {"rows": 39},
        {"cursor_x": -1},
        {"cursor_y": -1},
        {"cursor_x": 120},
        {"cursor_y": 40},
        {"cursor_y": 0},
        {"cursor_y": 39},
        {"cursor_visible": False},
        {"cursor_visible": 1},
        {"in_mode": True},
        {"input_off": True},
        {"dead": True},
        {"alternate": True},
        {"text": None},
        {"styled": None},
        {"styled": ""},
    ],
)
def test_unknown_geometry_or_pane_state_is_refused(changes):
    assert match_input(replace(snapshot(), **changes), request()) is None


@pytest.mark.parametrize(
    "expected", [123, "a\nb", "a\rb", "a\tb", "x\u200d", "e\u0301", "/new", "!ls"]
)
def test_unobserved_input_forms_are_unknown(expected):
    assert match_input(snapshot("wide-unsent-draft"), request(expected)) is None


def test_plain_and_styled_captures_must_agree():
    frame = snapshot()
    assert (
        match_input(replace(frame, styled=frame.styled.replace("Ready", "Working")), request())
        is None
    )


@pytest.mark.parametrize("input_text", ["↑", "[Image 1]", "[Pasted Content]", "hidden text"])
def test_other_visible_composer_content_is_not_empty(input_text):
    frame = snapshot()
    styled = frame.styled.splitlines()[21] + input_text
    frame = edit_row(frame, 21, frame.text.splitlines()[21] + input_text, styled)
    assert match_input(frame, request()) is None


@pytest.mark.parametrize("index", [20, 22, 39])
def test_visible_extra_rows_are_not_the_observed_layout(index):
    assert match_input(edit_row(snapshot(), index, "Unverified modal or input"), request()) is None


def test_a_blank_cursor_row_is_not_a_composer():
    assert match_input(edit_row(snapshot(), 21, ""), request()) is None


def test_prompt_spacing_must_match_the_observed_layout():
    frame = snapshot()
    plain = frame.text.splitlines()[21].replace("› ", "›x", 1)
    styled = frame.styled.splitlines()[21].replace("\x1b[49m ", "\x1b[49mx", 1)
    frame = edit_row(frame, 21, plain, styled)
    assert match_input(frame, request()) is None


@pytest.mark.parametrize("status", ["Working", "Thinking", "Waiting", "Starting"])
def test_only_the_observed_ready_footer_is_matched(status):
    frame = snapshot()
    assert (
        match_input(
            replace(
                frame,
                text=frame.text.replace("Ready", status),
                styled=frame.styled.replace("Ready", status),
            ),
            request(),
        )
        is None
    )


def test_an_unrecognized_footer_hint_is_unknown():
    frame = snapshot()
    plain, styled = frame.text.splitlines()[23], frame.styled.splitlines()[23]
    assert (
        match_input(
            edit_row(frame, 23, plain + " · Enter to allow", styled + " · Enter to allow"),
            request(),
        )
        is None
    )


def test_typed_placeholder_lookalike_is_not_empty():
    frame = snapshot()
    text = "Ask Codex to do anything"
    frame = edit_row(frame, 21, "› " + text, "\x1b[1m›\x1b[0m " + text)
    frame = replace(frame, cursor_x=2 + len(text))
    assert match_input(frame, request()) is None
    assert match_input(frame, request(text)) == VisibleInput(SID, text, 21)


def test_placeholder_is_not_exact_typed_input():
    assert match_input(snapshot(), request("Ask Codex to do anything")) is None


@pytest.mark.parametrize("prompt", ["!", "❯", ""])
def test_unknown_prompt_prefix_is_refused(prompt):
    frame = snapshot()
    assert (
        match_input(
            replace(
                frame,
                text=frame.text.replace("›", prompt),
                styled=frame.styled.replace("›", prompt),
            ),
            request(),
        )
        is None
    )


@pytest.mark.parametrize("code", ["2", "7", "8", "3", "4"])
def test_disabled_or_highlighted_prompt_is_refused(code):
    frame = snapshot()
    assert (
        match_input(
            replace(frame, styled=frame.styled.replace("\x1b[1m›", "\x1b[" + code + "m›")),
            request(),
        )
        is None
    )


@pytest.mark.parametrize("code", ["1", "2", "3", "4", "7", "8", "9"])
def test_styled_input_is_not_the_observed_plain_draft(code):
    frame = snapshot("wide-unsent-draft")
    frame = replace(frame, styled=frame.styled.replace(DRAFT, "\x1b[" + code + "m" + DRAFT))
    assert match_input(frame, request(DRAFT)) is None


@pytest.mark.parametrize("code", ["31", "38;5;123", "38;2;12;34;56", "48;5;1", "48;2;1;2;3"])
def test_colour_does_not_change_visible_identity(code):
    frame = snapshot()
    frame = replace(frame, styled=frame.styled.replace("\x1b[1m›", "\x1b[" + code + "m\x1b[1m›"))
    assert match_input(frame, request()) == VisibleInput(SID, "", 21)


def test_explicit_attribute_resets_preserve_the_observed_prompt_styles():
    frame = snapshot()
    style = "\x1b[1;2;3;4;5;6;7;8;9m\x1b[22;23;24;25;27;28;29m"
    frame = replace(frame, styled=frame.styled.replace("\x1b[1m›", style + "\x1b[1m›"))
    assert match_input(frame, request()) == VisibleInput(SID, "", 21)


@pytest.mark.parametrize(
    "control",
    [
        "\x1b]0;title\x07",
        "\x1b[H",
        "\x1b[",
        "\x1b[38m",
        "\x1b[38;5m",
        "\x1b[38;2;1;2m",
        "\x1b[38;5;256m",
        "\x1b[38;9;1m",
        "\x1b[51m",
        "\x1b[98m",
        "\x1b[99m",
        "\x00",
        pytest.param("\x1b[" + "9" * 5000 + "m", id="oversized_sgr_number"),
    ],
)
def test_unsupported_capture_controls_are_unknown(control):
    frame = snapshot()
    assert match_input(replace(frame, styled=control + frame.styled), request()) is None


def test_controls_in_plain_capture_are_not_text():
    frame = snapshot()
    assert match_input(replace(frame, text="\x00" + frame.text), request()) is None
