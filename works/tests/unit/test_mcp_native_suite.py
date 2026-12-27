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


@pytest.mark.parametrize(
    "mode",
    [
        "valid",
        "empty",
        "missing",
        "symlink",
        "directory",
        "fifo",
        "permission",
        "overbound",
        "changed",
        "replaced",
        "unknown-target",
    ],
)
def test_owned_window_failure_reads_only_bounded_known_diagnostics(tmp_path, monkeypatch, mode):
    import os

    from git_harness.session import Target
    from tests.integration.test_mcp_stdio import owned_window_failure_observation

    target = Target(tmp_path / ".harness/agent.json", tmp_path)
    target.path.parent.mkdir()
    path = target.path.parent / "diagnostics.log"
    raw = (
        b"PRIVATE_VALUE\nwarning: Native integration did not confirm the launched selection\n"
        b"warning: launched Native capture unconfirmed [child_ended]\n"
    )
    if mode == "directory":
        path.mkdir()
    elif mode == "fifo":
        os.mkfifo(path)
    elif mode == "symlink":
        other = tmp_path / "PRIVATE_OTHER"
        other.write_bytes(raw)
        path.symlink_to(other)
    elif mode != "missing":
        path.write_bytes(b"" if mode == "empty" else raw)
    reads = []
    original_open = os.fdopen

    class Observed:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.stream.close()

        def fileno(self):
            return self.stream.fileno()

        def read(self, size):
            reads.append(size)
            if mode == "permission":
                raise PermissionError("PRIVATE_ERROR")
            value = self.stream.read(size)
            if mode == "changed":
                path.write_bytes(raw + b"PRIVATE_NEW")
            elif mode == "replaced":
                path.unlink()
                path.write_bytes(raw)
            return b"x" * size if mode == "overbound" else value

    monkeypatch.setattr(
        os, "fdopen", lambda *args, **kwargs: Observed(original_open(*args, **kwargs))
    )
    facts = owned_window_failure_observation(
        [] if mode == "unknown-target" else [target], ["1:1", "1:0"]
    )
    category = {
        "valid": "readable",
        "empty": "readable",
        "missing": "missing",
        "symlink": "unsafe",
        "directory": "unsafe",
        "fifo": "unsafe",
        "permission": "read_error",
        "overbound": "overbound",
        "changed": "unknown",
        "replaced": "unknown",
        "unknown-target": "unknown",
    }[mode]
    assert facts["first_diagnostic_" + category] is True
    assert (
        sum(value is True for key, value in facts.items() if key.startswith("first_diagnostic_"))
        == 1
    )
    assert facts["first_retained_capture_unconfirmed"] == (
        True if mode == "valid" else False if mode == "empty" else None
    )
    assert (
        facts["first_retained_capture_child_ended"] == facts["first_retained_capture_unconfirmed"]
    )
    assert facts["second_diagnostic_unknown"] is True
    assert (facts["first_core_exit_status"], facts["second_core_exit_status"]) == (1, 0)
    assert reads == (
        [2 * 1024 * 1024 + 1]
        if mode in {"valid", "empty", "permission", "overbound", "changed", "replaced"}
        else []
    )
    public = record_failure(
        tmp_path, "mcp-owned-windows", {"controller": {"failure_observation": facts}}
    )
    assert public["observation"] == facts
    assert "PRIVATE" not in json.dumps(public) and str(tmp_path) not in json.dumps(public)


@pytest.mark.parametrize(
    "mode",
    [
        "pass",
        "failed",
        "observer-error",
        "observer-interrupt",
        "cleanup-error",
        "success-cleanup-error",
    ],
)
def test_actual_owned_window_failure_consumer_preserves_primary_and_success(
    tmp_path, monkeypatch, mode
):
    import ast
    import asyncio
    import fcntl
    import inspect
    from contextlib import suppress
    from types import SimpleNamespace

    from git_harness.session import Target
    from tests.integration import test_mcp_stdio

    tree = ast.parse(
        inspect.getsource(
            test_mcp_stdio.test_explicit_run_owns_new_windows_and_continues_after_mcp_eof
        )
    )
    outer = next(node for node in tree.body[0].body if isinstance(node, ast.Try))
    consumer = next(node for node in outer.body if isinstance(node, ast.With))
    code = ast.parse(
        "def consume():\n"
        "    last_states = []\n"
        "    failure_observation = {}\n"
        "    try:\n"
        "        pass\n"
        "    finally:\n"
        "        exported.update(failure_observation=failure_observation)\n"
    )
    code.body[0].body[2].body = [
        ast.Try(body=consumer.body, handlers=outer.handlers, orelse=[], finalbody=[])
    ]
    ast.fix_missing_locations(code)
    target = Target(tmp_path / ".harness/agent.json", tmp_path)
    target.path.parent.mkdir()
    (target.path.parent / "diagnostics.log").write_text("PRIVATE_DIAGNOSTIC\n")
    root = tmp_path / "evidence"
    root.mkdir()
    calls, observed = [], []
    failed = mode not in {"pass", "success-cleanup-error"}

    async def exercise():
        return None

    async def sleep(_):
        raise TimeoutError("PRIVATE_WAIT")

    def observe(targets, states):
        observed.append((targets, states.copy()))
        if mode == "observer-error":
            raise OSError("PRIVATE_OBSERVER")
        if mode == "observer-interrupt":
            raise KeyboardInterrupt("PRIVATE_OBSERVER")
        return test_mcp_stdio.owned_window_failure_observation(targets, states)

    cleanup = RuntimeError("PRIVATE_CLEANUP")

    def run(arguments, **kwargs):
        calls.append(arguments)
        if mode in {"cleanup-error", "success-cleanup-error"}:
            raise cleanup

    monkeypatch.setattr(fcntl, "flock", lambda *args: None)
    namespace = dict(
        asyncio=SimpleNamespace(run=asyncio.run, timeout=asyncio.timeout, sleep=sleep),
        fcntl=fcntl,
        gate=SimpleNamespace(),
        exercise=exercise,
        checkpoint=lambda *args: None,
        subprocess=SimpleNamespace(
            check_output=lambda *args, **kwargs: "1:1" if failed else "1:0", run=run
        ),
        binary="/owned/tmux",
        socket="/owned/private/socket",
        windows=["@1", "@2"],
        targets=[target, target],
        last_states=[],
        failure_observation={},
        exported={},
        root=root,
        owned_window_failure_observation=observe,
        suppress=suppress,
        traceback=__import__("traceback"),
        record_failure=record_failure,
    )
    exec(compile(code, "actual_owned_window_consumer", "exec"), namespace)
    if mode == "pass":
        namespace["consume"]()
        assert observed == [] and not (tmp_path / "native-failure.json").exists()
    else:
        with pytest.raises(
            RuntimeError if mode == "success-cleanup-error" else AssertionError
        ) as caught:
            namespace["consume"]()
        if mode == "success-cleanup-error":
            assert caught.value is cleanup and observed == []
        else:
            assert str(caught.value) == "owned window exit states: ['1:1', '1:1']"
            assert len(observed) == 1 and observed[0][1] == ["1:1", "1:1"]
        facts = json.loads((tmp_path / "native-failure.json").read_text())
        assert facts["observation"] == namespace["exported"]["failure_observation"]
        assert "PRIVATE" not in json.dumps(facts) and str(tmp_path) not in json.dumps(facts)
    assert len(calls) == 1 and calls[0][-1] == "kill-server"


@pytest.mark.parametrize(
    "state,dead,code",
    [
        ("1:0", True, 0),
        ("1:-15", True, -15),
        ("1:255", True, 255),
        ("1:256", True, None),
        ("0:", False, None),
        (True, None, None),
        ("PRIVATE", None, None),
    ],
)
def test_owned_window_observation_keeps_closed_signed_exit_bounds(state, dead, code):
    from tests.integration.test_mcp_stdio import owned_window_failure_observation

    facts = owned_window_failure_observation([], [state])
    assert facts["first_core_dead"] is dead
    assert facts["first_core_exit_status"] == code
    assert facts["first_diagnostic_unknown"] is True
    assert facts["first_retained_capture_unconfirmed"] is None
    assert "PRIVATE" not in json.dumps(facts)
