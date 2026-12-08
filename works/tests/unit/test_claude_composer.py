"""Retained Claude visible observations only; no native client or terminal input."""

import json
from pathlib import Path

import pytest

from git_harness.harnesses.claude.composer import match_visible

pytestmark = pytest.mark.unit
RECORDS = json.loads(
    (Path(__file__).parents[1] / "fixtures/claude/composer/observations.json").read_text()
)["records"]


def observe(record, **changes):
    arguments = {key: record[key] for key in ("text", "width", "height", "cursor_x", "cursor_y")}
    arguments["expected_input"] = record["expected"]
    arguments.update(changes)
    return match_visible(**arguments)


@pytest.mark.parametrize("record", RECORDS, ids=lambda row: row.get("label", row["selector"]))
def test_exact_actual_native_observations(record):
    value = observe(record)
    if record["visible"]:
        assert value is not None and value.text == (record["expected"] or "")
    else:
        assert value is None


@pytest.mark.parametrize(
    "changes",
    [
        {"cursor_x": 17},
        {"cursor_y": 36},
        {"width": 100},
        {"height": True},
        {"expected_input": "other input"},
        {"expected_input": 42},
        {"expected_input": "end\t"},
        {"expected_input": "emoji🙂"},
    ],
)
def test_unverified_input_or_layout_remains_unknown(changes):
    assert observe(RECORDS[1], **changes) is None


def test_unknown_footer_and_changed_composer_border_refuse():
    record = RECORDS[0]
    lines = record["text"].splitlines()
    lines[-1] = "  Unverified dialog"
    assert observe(record, text="\n".join(lines) + "\n") is None
    lines = record["text"].splitlines()
    lines[36] = "-" * record["width"]
    assert observe(record, text="\n".join(lines) + "\n") is None


def test_nbsp_inside_expected_text_is_not_normalized_to_space():
    record = RECORDS[1]
    text = record["text"].replace("TASK012_UNSENT", "A\u00a0B")
    assert observe(record, text=text, expected_input="A B", cursor_x=5) is None


def test_extra_visible_input_cannot_match_empty_prompt():
    assert observe(RECORDS[1], expected_input=None, cursor_x=2) is None


@pytest.mark.parametrize("record", [RECORDS[0], RECORDS[1], RECORDS[3]])
def test_observed_footer_without_agents_hint_preserves_exact_input(record):
    # TASK-044 latest native observation: only the optional agents hint is absent.
    lines = record["text"].splitlines()
    lines[-1] = "  ⏸ manual mode on · ? for shortcuts"
    text = "\n".join(lines) + "\n"
    value = observe(record, text=text)
    assert value is not None and value.text == (record["expected"] or "")
    assert observe(record, text=text, expected_input="different") is None
    assert observe(record, text=text, cursor_x=record["cursor_x"] + 1) is None
    lines[-1] += " · unknown dialog"
    assert observe(record, text="\n".join(lines) + "\n") is None
