"""Experimental visible observations only; no native client or terminal input."""

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent
SPEC = importlib.util.spec_from_file_location(
    "task012_composer_candidate", ROOT / "composer-candidate.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)
RECORDS = json.loads((ROOT / "composer-candidate-fixtures.json").read_text())["records"]


def observe(record, **changes):
    arguments = {key: record[key] for key in ("text", "width", "height", "cursor_x", "cursor_y")}
    arguments["expected_input"] = record["expected"]
    arguments.update(changes)
    return MODULE.match_visible(**arguments)


@pytest.mark.parametrize("record", RECORDS, ids=lambda row: row.get("label", row["selector"]))
def test_exact_actual_native_observations(record):
    value = observe(record)
    if record["visible"]:
        assert value is not None and value.text == (record["expected"] or "")
    else:
        assert value is None


def test_fixture_values_are_exact_selected_native_data():
    for record in RECORDS:
        path = ROOT / record["source"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["source_sha256"]
        if record["selector"].startswith("line "):
            raw = json.loads(path.read_text().splitlines()[int(record["selector"][5:]) - 1])
        else:
            raw = json.loads(path.read_text())
            for part in record["selector"].split("."):
                raw = raw[part]
        assert raw["text"] == record["text"]
        assert [int(raw["fields"][i]) for i in (6, 7, 4, 5)] == [
            record[key] for key in ("width", "height", "cursor_x", "cursor_y")
        ]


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
