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


def test_codex_fixture_requires_selected_server_without_changing_product_config(tmp_path):
    import tomllib

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.invocation import installed_invocation
    from tests.native import mcp_tools
    from tests.support.workspace import Workspace

    workspace = Workspace(tmp_path / "fixture")
    directory = workspace.work / "agents/assistant/1"
    directory.mkdir(parents=True)
    environment = dict(workspace.environment)
    HARNESSES["codex"].configure(
        ConfigureRequest(directory, directory, environment, installed_invocation())
    )
    path = directory / ".codex/config.toml"
    configured = tomllib.loads(path.read_text())
    assert "required" not in configured["mcp_servers"][mcp_tools.NAME]
    command = mcp_tools.native_command(
        "codex",
        {"executable": "/owned/codex"},
        None,
        workspace,
        directory,
        environment,
        "http://127.0.0.1:12345",
    )
    assert command == [
        "/owned/codex",
        "--ask-for-approval",
        "never",
        "--sandbox",
        "read-only",
        "-c",
        "mcp_servers.git-harness-tools.required=true",
        "exec",
        "--json",
        mcp_tools.PROMPT,
    ]
    overrides = tomllib.loads(command[command.index("-c") + 1])
    assert overrides == {"mcp_servers": {mcp_tools.NAME: {"required": True}}}
    # No generated global/default requirement or weakened request/result guard.
    project = tomllib.loads(path.read_text())
    assert "required" not in project["mcp_servers"][mcp_tools.NAME]
    assert "required" not in project
    assert (
        project["mcp_servers"][mcp_tools.NAME]["command"]
        == configured["mcp_servers"][mcp_tools.NAME]["command"]
    )
    assert (
        project["mcp_servers"][mcp_tools.NAME]["args"]
        == configured["mcp_servers"][mcp_tools.NAME]["args"]
    )
    profile = tomllib.loads((workspace.root / "home/.codex/config.toml").read_text())
    assert "mcp_servers" not in profile
    assert profile["model"] == "fixture-model"
    assert profile["model_provider"] == "fixture"
    assert not mcp_tools.result_matches(
        {"exit_code": 1, "stdout": "create: " + str(directory / "tool-preview/file")}, directory
    )
