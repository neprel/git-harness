"""Observe actual CLI errors without changing the failed stop or exposing text."""

import json
import subprocess
from unittest.mock import Mock

import pytest

from tests.integration.test_sync_command import context as sync_context_fixture
from tests.native.antigravity import controller
from tests.support.native_isolation import record_failure
from tests.unit.test_watcher_command import registered as watcher_context_fixture

sync_context = sync_context_fixture
watcher_context = watcher_context_fixture


@pytest.mark.parametrize("code,expected", [("lock_timeout", 1), ("uncertain_worker", 2)])
def test_actual_stop_boundary_distinguishes_equal_exit_five_and_retains_closed_fact(
    tmp_path, monkeypatch, code, expected
):
    result = subprocess.CompletedProcess([], 5, "PRIVATE_STDOUT", code + ": PRIVATE_DETAIL\n")
    run = Mock(return_value=result)
    monkeypatch.setattr(controller.subprocess, "run", run)
    clock = iter([10.0, 10.25])
    monkeypatch.setattr(controller.time, "monotonic", lambda: next(clock))
    arguments = ["stop", "--timer", "PRIVATE_ID", "--timeout", "3s"]
    with pytest.raises(AssertionError, match="public command failed: stop") as caught:
        controller.call(tmp_path, {}, arguments)
    observation = caught.value.observation
    assert observation == {
        "failed_command": "stop",
        "command_returncode": 5,
        "command_elapsed_ms": 250,
        "command_timeout": False,
        "command_status": 0,
        "command_reason": 0,
        "command_error_code": expected,
    }
    run.assert_called_once()
    assert run.call_args.args[0][-len(arguments) :] == arguments
    saved = record_failure(
        tmp_path / "case",
        "antigravity-delivery",
        {"controller": {"error_type": "AssertionError", "failure_observation": observation}},
    )
    assert saved["observation"]["command_error_code"] == expected
    assert json.loads((tmp_path / "native-failure.json").read_text()) == saved
    assert "PRIVATE" not in json.dumps(saved)
    assert result.stdout == "PRIVATE_STDOUT" and result.stderr == code + ": PRIVATE_DETAIL\n"


@pytest.mark.parametrize(
    "stderr",
    [
        "",
        "PRIVATE",
        "PRIVATE_CODE: PRIVATE_DETAIL",
        "lock_timeout:",
        "lock_timeout: ",
        "lock_timeout: \t",
        "lock_timeout PRIVATE_DETAIL",
        "PRIVATE lock_timeout: PRIVATE_DETAIL",
        "lock_timeout: PRIVATE\nuncertain_worker: PRIVATE\n",
        "lock_timeout: PRIVATE\nPRIVATE",
        "lock_timeout: " + "PRIVATE" * 11000,
    ],
)
def test_unknown_or_malformed_errors_remain_unknown_and_private(tmp_path, monkeypatch, stderr):
    result = subprocess.CompletedProcess([], 5, "uncertain_worker: PRIVATE_STDOUT", stderr)
    run = Mock(return_value=result)
    monkeypatch.setattr(controller.subprocess, "run", run)
    with pytest.raises(AssertionError, match="public command failed: stop") as caught:
        controller.call(tmp_path, {}, ["stop", "--timer", "PRIVATE_ID"])
    assert caught.value.observation["command_error_code"] == 0
    assert caught.value.observation["command_returncode"] == 5
    assert "PRIVATE" not in json.dumps(caught.value.observation)
    run.assert_called_once()


def test_known_prefix_with_wrong_exit_is_not_a_verified_category(tmp_path, monkeypatch):
    monkeypatch.setattr(
        controller.subprocess,
        "run",
        Mock(return_value=subprocess.CompletedProcess([], 1, "PRIVATE", "lock_timeout: PRIVATE")),
    )
    with pytest.raises(AssertionError) as caught:
        controller.call(tmp_path, {}, ["stop"])
    assert caught.value.observation["command_returncode"] == 1
    assert caught.value.observation["command_error_code"] == 0


def test_success_result_is_unchanged_without_failure_collection(tmp_path, monkeypatch):
    result = subprocess.CompletedProcess([], 0, "PRIVATE_STDOUT", "lock_timeout: PRIVATE_DETAIL")
    run = Mock(return_value=result)
    monkeypatch.setattr(controller.subprocess, "run", run)
    assert controller.call(tmp_path, {}, ["stop"]) is result
    run.assert_called_once()


@pytest.mark.parametrize("verbose", [False, True])
def test_actual_sync_conflict_preserves_primary_and_closed_code(
    workspace, monkeypatch, sync_context, verbose
):
    import ast
    import io
    from contextlib import redirect_stderr, redirect_stdout
    from pathlib import Path

    from git_harness.cli import main
    from git_harness.history import HistoryStore

    target, adapter, _ = sync_context
    argv = ["sync", "--target", str(target.path), "--timeout", "3s"]
    tree = ast.parse(Path(controller.__file__).read_text())
    emitted = [
        eval(compile(ast.Expression(node.args[2]), controller.__file__, "eval"), {"target": target})
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "call"
        and len(node.args) == 3
        and isinstance(node.args[2], ast.List)
        and isinstance(node.args[2].elts[0], ast.Constant)
        and node.args[2].elts[0].value == "sync"
        and any(
            isinstance(arg, ast.Constant) and arg.value == "--verbose" for arg in node.args[2].elts
        )
    ]
    assert emitted == [[*argv, "--verbose"], [*argv, "--verbose"]]
    calls = []

    def actual_cli(command, **kwargs):
        assert command[1:5] == ["-I", "-B", "-m", "git_harness"]
        assert kwargs["cwd"] == target.launch_directory
        assert kwargs["env"] == workspace.environment
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = main(command[5:])
        result = subprocess.CompletedProcess(command, status, out.getvalue(), err.getvalue())
        calls.append(result)
        return result

    monkeypatch.setattr(controller.subprocess, "run", actual_cli)
    controller.call(target.launch_directory, workspace.environment, emitted[0])
    store = HistoryStore(target)
    pin, descriptor = store.pin(), target.path.read_bytes()
    before_reads = len(adapter.reads)
    controller.call(target.launch_directory, workspace.environment, emitted[1])
    assert len(adapter.reads) == before_reads + 1 and store.pin() == pin
    changed = adapter.data("A")
    changed["records"][0]["content"]["text"] = "PRIVATE_CHANGED_NATIVE_CONTENT"
    adapter.save("A", changed)
    native_bytes = adapter.path("A").read_bytes()
    before_reads = len(adapter.reads)
    selected = emitted[0] if verbose else argv
    with pytest.raises(AssertionError, match="public command failed: sync") as caught:
        controller.call(target.launch_directory, workspace.environment, selected)
    assert len(calls) == 3 and len(adapter.reads) == before_reads + 1
    assert calls[-1].returncode == 6 and store.pin() == pin
    assert target.path.read_bytes() == descriptor and adapter.path("A").read_bytes() == native_bytes
    if verbose:
        assert (
            calls[-1].stderr
            == "history_conflict: event identity has conflicting content or provenance\n"
        )
        assert caught.value.observation["command_error_code"] == 3
        assert caught.value.observation["command_reason"] > 0
    else:
        assert calls[-1].stderr == "Cannot continue: session or history conflict.\n"
        assert caught.value.observation["command_error_code"] == 0
        assert caught.value.observation["command_reason"] == 0
    saved = record_failure(
        workspace.root / "evidence",
        "antigravity-checkpoint",
        {"controller": {"failure_observation": caught.value.observation}},
    )
    assert saved["observation"]["command_returncode"] == 6
    assert "PRIVATE" not in json.dumps(saved) and str(workspace.root) not in json.dumps(saved)


@pytest.mark.parametrize(
    "status,stderr",
    [
        (6, "history_conflict: PRIVATE_REASON"),
        (5, "history_conflict: PRIVATE_REASON"),
        (6, "history_conflict:"),
        (6, "history_conflict: PRIVATE\nPRIVATE"),
    ],
)
def test_sync_unknown_reason_and_malformed_code_stay_closed(monkeypatch, tmp_path, status, stderr):
    monkeypatch.setattr(
        controller.subprocess,
        "run",
        Mock(return_value=subprocess.CompletedProcess([], status, "PRIVATE", stderr)),
    )
    with pytest.raises(AssertionError) as caught:
        controller.call(tmp_path, {}, ["sync", "--verbose"])
    assert caught.value.observation["command_error_code"] == (
        3 if status == 6 and stderr == "history_conflict: PRIVATE_REASON" else 0
    )
    assert caught.value.observation["command_reason"] == 0
    assert "PRIVATE" not in json.dumps(caught.value.observation)


def test_actual_watcher_callback_conflict_stays_six_without_start_or_definition_write(
    workspace, watcher_context, fake_harness, monkeypatch
):
    import ast
    import io
    from contextlib import redirect_stderr, redirect_stdout
    from pathlib import Path

    from git_harness import session
    from git_harness.cli import main
    from git_harness.commands import watcher

    target = watcher_context
    tree = ast.parse(Path(controller.__file__).read_text())
    emitted = next(
        eval(
            compile(ast.Expression(node.args[2]), controller.__file__, "eval"),
            {**vars(controller), "target": target, "root": workspace.root},
        )
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "call"
        and len(node.args) == 3
        and isinstance(node.args[2], ast.List)
        and isinstance(node.args[2].elts[0], ast.Constant)
        and node.args[2].elts[0].value == "watcher"
    )
    assert emitted.count("--verbose") == 1
    original = fake_harness.discover
    before = session.read_registration(target)
    discoveries, calls = [], []

    def callback(request):
        discoveries.append(request)
        result = original(request)
        changed = session.read_registration(target)
        changed["agent_id"] = "foreign-logical-selection"
        session.atomic_json(target.path, changed)
        return result

    fake_harness.discover = callback
    start = Mock(side_effect=AssertionError("foreign callback must not launch worker"))
    monkeypatch.setattr(watcher, "start_background", start)

    def actual_cli(command, **options):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = main(command[5:])
        result = subprocess.CompletedProcess(command, status, out.getvalue(), err.getvalue())
        calls.append(result)
        return result

    monkeypatch.setattr(controller.subprocess, "run", actual_cli)
    with pytest.raises(AssertionError, match="public command failed: watcher") as caught:
        controller.call(target.launch_directory, workspace.environment, emitted)
    assert len(calls) == len(discoveries) == 1
    assert calls[0].returncode == 6
    assert calls[0].stderr == "owner_changed: selected conversation changed\n"
    assert caught.value.observation["command_error_code"] == 4
    start.assert_not_called()
    data = session.read_registration(target)
    assert data == {**before, "agent_id": "foreign-logical-selection"}
    assert not (workspace.root / "watcher.log").exists()
    facts = record_failure(
        workspace.root / "evidence",
        "antigravity-delivery",
        {"controller": {"failure_observation": caught.value.observation}},
    )
    assert facts["observation"]["command_returncode"] == 6
    assert facts["observation"]["command_error_code"] == 4
    assert "foreign-logical-selection" not in json.dumps(facts)
    assert str(workspace.root) not in json.dumps(facts)
