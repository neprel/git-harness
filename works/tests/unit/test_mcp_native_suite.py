"""Native-only fixture parsers reject model claims and require real structured results."""

import json

import pytest

from tests.native.mcp_tools import result_matches
from tests.support.native_isolation import record_failure

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("exit_code", [1, 5, -15])
def test_failed_host_exit_survives_closed_failure_export(tmp_path, exit_code):
    facts = record_failure(
        tmp_path,
        "mcp-tools",
        {
            "result": "failed",
            "error": "AssertionError",
            "native_exit": exit_code,
            "audited_exit": exit_code,
            "stdout": "PRIVATE_BUFFER",
            "stderr": "PRIVATE_BUFFER",
        },
    )
    assert facts["audited_exit"] == exit_code
    assert facts["error_type"] == "AssertionError"
    assert "PRIVATE_BUFFER" not in json.dumps(facts)


@pytest.mark.parametrize("wrapper", ["text", "array", "content", "output", "codex"])
def test_real_tool_result_survives_native_transport_wrapping(tmp_path, wrapper):
    value = {
        "exit_code": 0,
        "stdout": "create: " + str(tmp_path / "tool-preview/file"),
        "stderr": "",
    }
    text = json.dumps(value)
    value = {
        "text": text,
        "codex": "Wall time: 0.4059 seconds\nOutput:\n" + text,
        "array": json.dumps([{"type": "text", "text": text}]),
        "content": [{"type": "text", "text": text}],
        "output": {"functionResponse": {"response": {"output": text}}},
    }[wrapper]
    assert result_matches(value, tmp_path)


@pytest.mark.parametrize(
    "value",
    [
        "TASK080_TOOL_DONE",
        {"exit_code": 1, "stdout": "create: tool-preview"},
        {"exit_code": 0, "stdout": "not the selected directory"},
        "{invalid}",
    ],
)
def test_model_claims_and_failed_or_foreign_results_do_not_qualify(tmp_path, value):
    assert not result_matches(value, tmp_path)


@pytest.mark.parametrize(
    "prefix,suffix",
    [
        ("Output:\n", ""),
        ("claimed Wall time: 0.1 seconds\nOutput:\n", ""),
        ("Wall time: NaN seconds\nOutput:\n", ""),
        ("Wall time: 0.1 seconds\nOutput:\n", "garbage"),
    ],
)
def test_unobserved_or_non_json_envelopes_do_not_qualify(tmp_path, prefix, suffix):
    result = {"exit_code": 0, "stdout": "create: " + str(tmp_path / "tool-preview/file")}
    assert not result_matches(prefix + json.dumps(result) + suffix, tmp_path)


@pytest.mark.parametrize("code", [False, 0.0])
def test_non_integer_exit_does_not_qualify(tmp_path, code):
    assert not result_matches(
        {"exit_code": code, "stdout": "create: " + str(tmp_path / "tool-preview/file")}, tmp_path
    )


def test_lookalike_folder_or_embedded_claim_does_not_qualify(tmp_path):
    for text in (
        "create: " + str(tmp_path / "tool-preview-other/file"),
        "claimed create: " + str(tmp_path / "tool-preview/file"),
    ):
        assert not result_matches({"exit_code": 0, "stdout": text}, tmp_path)
