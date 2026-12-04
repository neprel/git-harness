"""Same resume assertion frame, fixed synthetic history only, no new Native reads."""

import ast
import copy
import json
from contextlib import suppress
from pathlib import Path
from unittest.mock import Mock

import pytest

from tests.native.claude import controller
from tests.native.claude import failure_projection as projection
from tests.support.native_isolation import record_failure
from tests.unit.test_claude_failure_stdout import emit, fact


def both(monkeypatch, tmp_path, history):
    saved = record_failure(
        tmp_path / "case", "claude-ordinary", {"controller": {"resume_history": history}}
    )
    row = fact()
    row["case"] = "claude-ordinary"
    row["observation"].update(saved["observation"])
    stdout = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert "PRIVATE" not in json.dumps(saved) and "PRIVATE" not in json.dumps(stdout)
    return saved["observation"], stdout


@pytest.mark.parametrize(
    "user,reply,expected_user,expected_reply",
    [
        ("❯ ", "● ", True, True),
        ("❯\u00a0", "● ", False, True),
        ("❯ ", "⏺ ", True, True),
        ("", "", False, False),
    ],
)
def test_exact_original_predicates_and_unknown_punctuation_spacing_preserved(
    monkeypatch, tmp_path, user, reply, expected_user, expected_reply
):
    first, second, fixed = projection._RESUME_HISTORY_TOKENS
    rows = [user + first, "  " + second, reply + fixed]
    text = "\n".join(["PRIVATE config/chat", *rows, "PRIVATE after"])
    history = projection.resume_history_facts(text)
    assert history["user_block_match"] is expected_user
    assert history["reply_row_match"] is expected_reply
    assert history["exact_match"] == controller.resumed_content_visible(text)
    assert history["token_rows"] == rows
    for observation in both(monkeypatch, tmp_path, history):
        assert observation["resume_history"] == history


@pytest.mark.parametrize("missing", [0, 1, 2])
def test_missing_synthetic_content_remains_false(monkeypatch, tmp_path, missing):
    rows = [
        "❯ " + projection._RESUME_HISTORY_TOKENS[0],
        "  " + projection._RESUME_HISTORY_TOKENS[1],
        "● " + projection._RESUME_HISTORY_TOKENS[2],
    ]
    rows.pop(missing)
    history = projection.resume_history_facts("\n".join(rows))
    assert history["exact_match"] is False
    for observation in both(monkeypatch, tmp_path, history):
        assert observation["resume_history"]["exact_match"] is False


@pytest.mark.parametrize("invalid", ["PRIVATE ", "a", "7", "❯" * 17, "\0", "\ud800"])
def test_only_fixed_synthetic_rows_without_paths_or_chat_are_exported(invalid):
    text = invalid + projection._RESUME_HISTORY_TOKENS[0]
    history = projection.resume_history_facts(text)
    assert history["token_rows"] == []
    assert history["first_user_token_visible"] is True
    forged = copy.deepcopy(history)
    forged["token_rows"] = [text]
    assert "resume_history" not in projection.closed_text_facts({"resume_history": forged})


@pytest.mark.parametrize("change", ["extra", "booltype", "inconsistent", "oversize", "suffix"])
def test_invalid_nested_history_is_rejected_at_both_boundaries(monkeypatch, tmp_path, change):
    history = projection.resume_history_facts("❯ " + projection._RESUME_HISTORY_TOKENS[0])
    if change == "extra":
        history["PRIVATE"] = True
    elif change == "booltype":
        history["user_block_match"] = 1
    elif change == "inconsistent":
        history["exact_match"] = True
    elif change == "oversize":
        history["token_rows"] *= 7
    else:
        history["token_rows"][0] += " PRIVATE"
    for observation in both(monkeypatch, tmp_path, history):
        assert "resume_history" not in observation


def test_oversize_selected_rows_unavailable_without_truncation():
    line = "❯ " + projection._RESUME_HISTORY_TOKENS[0]
    history = projection.resume_history_facts("\n".join([line] * 7))
    assert history["token_rows"] is None
    assert projection.closed_text_facts({"resume_history": history})["resume_history"] == history


def test_same_one_existing_capture_and_assertion_survive_optional_diagnostic_failure():
    tree = ast.parse(Path(controller.__file__).read_text())
    scenario = next(
        node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Scenario"
    )
    run = next(
        node for node in scenario.body if isinstance(node, ast.FunctionDef) and node.name == "run"
    )
    index = next(
        i
        for i, node in enumerate(run.body)
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "resume_screen"
    )
    wrapper = ast.parse("def check(self): pass").body[0]
    wrapper.body = copy.deepcopy(run.body[index : index + 3])
    row = {
        "text": "\n".join(
            [
                "❯ " + controller.PAYLOAD.split("\n")[0],
                "  " + controller.PAYLOAD.split("\n")[1],
                "● " + controller.FIXED,
            ]
        )
    }
    screen = Mock(return_value=row)
    namespace = {
        "suppress": suppress,
        "resume_history_facts": Mock(side_effect=RuntimeError("PRIVATE")),
        "resumed_content_visible": controller.resumed_content_visible,
    }
    exec(
        compile(
            ast.fix_missing_locations(ast.Module(body=[wrapper], type_ignores=[])),
            "<same-resume-assertion>",
            "exec",
        ),
        namespace,
    )
    namespace["check"](type("Fixture", (), {"screen": staticmethod(screen), "state": {}})())
    screen.assert_called_once_with()


@pytest.mark.parametrize("marker", ["● ", "⏺ "])
def test_known_assistant_markers_keep_exact_user_and_reply_content(marker):
    first, second, fixed = projection._RESUME_HISTORY_TOKENS
    text = "\n".join(["❯ " + first, "  " + second, marker + fixed])
    assert controller.resumed_content_visible(text)
    assert projection.resume_history_facts(text)["exact_match"] is True


@pytest.mark.parametrize(
    "reply",
    [
        "◉ TASK012_FIXED_REPLY",
        "⏺ WRONG_REPLY",
        "⏺ TASK012_FIXED_REPLY extra",
        " ⏺ TASK012_FIXED_REPLY",
    ],
)
def test_marker_correction_never_accepts_unknown_marker_or_changed_reply(reply):
    first, second, _ = projection._RESUME_HISTORY_TOKENS
    text = "\n".join(["❯ " + first, "  " + second, reply])
    assert not controller.resumed_content_visible(text)
    assert projection.resume_history_facts(text)["reply_row_match"] is False
