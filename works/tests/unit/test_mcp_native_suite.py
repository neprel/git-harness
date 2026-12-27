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


@pytest.mark.parametrize(
    "exit_code,tool,observer_error",
    [
        (0, True, None),
        (1, False, None),
        (-15, True, None),
        (1, False, "observe"),
        (1, False, "copy"),
    ],
)
def test_actual_host_exit_guard_records_known_result_before_refusal(
    tmp_path, monkeypatch, exit_code, tool, observer_error
):
    import ast
    from pathlib import Path
    from types import SimpleNamespace

    from tests.native import mcp_tools

    tree = ast.parse(Path(mcp_tools.__file__).read_text())
    assignment = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Subscript)
        and isinstance(node.targets[0].value, ast.Name)
        and node.targets[0].value.id == "report"
        and isinstance(node.targets[0].slice, ast.Constant)
        and node.targets[0].slice.value == "failure_observation"
    )
    guard = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assert)
        and isinstance(node.msg, ast.Constant)
        and node.msg.value == "native host did not exit normally"
    )

    class Report(dict):
        def __setitem__(self, key, value):
            if observer_error == "observe" and key == "failure_observation":
                raise OSError("private observer unavailable")
            return super().__setitem__(key, value)

    out = tmp_path / "case"
    out.mkdir()
    original_write = Path.write_text

    def write(path, *args, **kwargs):
        if observer_error == "copy" and path.name == "provider-requests.json":
            raise OSError("private copy unavailable")
        return original_write(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", write)
    namespace = {
        "report": Report(observed_tool_result=tool),
        "result": SimpleNamespace(returncode=exit_code),
        "out": out,
        "json": json,
        "provider": SimpleNamespace(requests=[{"PRIVATE": "FIXTURE_ONLY"}]),
    }
    observation = next(
        node for node in ast.walk(tree) if isinstance(node, ast.With) and assignment in node.body
    )
    from contextlib import suppress

    namespace["suppress"] = suppress
    retention = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.BoolOp)
        and any(
            isinstance(item, ast.Constant) and item.value == "provider-requests.json"
            for item in ast.walk(node)
        )
    )
    tool_guard = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assert)
        and isinstance(node.msg, ast.Constant)
        and node.msg.value == "native host did not return the real MCP config preview"
    )
    namespace["observed"] = ["config-dry-run-result"] if tool else []
    code = compile(
        ast.Module(body=[observation, retention, guard, tool_guard], type_ignores=[]),
        mcp_tools.__file__,
        "exec",
    )
    if exit_code:
        with pytest.raises(AssertionError, match="native host did not exit normally"):
            exec(code, namespace)
    else:
        exec(code, namespace)
    failure_call = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "record_failure"
    )
    namespace.update(out=tmp_path / "case", record_failure=record_failure)
    facts = eval(compile(ast.Expression(failure_call), mcp_tools.__file__, "eval"), namespace)
    assert facts["observation"] == (
        {}
        if observer_error == "observe"
        else {"host_exit_status": exit_code, "host_tool_observed": tool}
    )
    retained = out / "provider-requests.json"
    assert retained.exists() is (exit_code != 0 and observer_error != "copy")
    assert "PRIVATE" not in json.dumps(facts)


@pytest.mark.parametrize("value", [True, 256, "PRIVATE_EXIT"])
def test_closed_exit_and_boolean_fields_refuse_wrong_types_or_bounds(tmp_path, value):
    facts = record_failure(
        tmp_path / "case",
        "mcp-tools",
        {
            "controller": {
                "failure_observation": {
                    "host_exit_status": value,
                    "foreground_exit_status": value,
                    "exit_requested": 1,
                    "exit_confirmed": 0,
                    "host_tool_observed": 1,
                }
            }
        },
    )
    assert facts["observation"] == {}
