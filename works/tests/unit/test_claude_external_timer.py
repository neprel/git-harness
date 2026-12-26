"""Post-exit pair proof precedes exact external fixture resource cleanup."""

import ast
import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.errors import ExitCode, GitHarnessError
from git_harness.session import Target
from tests.native.claude import controller


@pytest.mark.parametrize(
    "mode",
    [
        "closed",
        "missing",
        "unknown",
        "foreign",
        "replacement",
        "alias",
        "refused",
        "liveness",
        "history-change",
        "source-error",
        "capture-error",
    ],
)
def test_actual_fresh_run_order_and_exact_external_cleanup(tmp_path, monkeypatch, mode):
    timer = {
        "id": "11111111111141118111111111111111",
        "pid": 43,
        "created_at": 2.0,
        "agent_id": "logical",
        "command": ["captured-worker"],
        "cwd": str(tmp_path),
        "name": "fixture",
        "status": "running",
    }
    row = {**timer, "status": "stale"}
    if mode == "foreign":
        row["id"] = "22222222222242228222222222222222"
    if mode == "replacement":
        row["created_at"] = 3.0
    if mode == "unknown":
        row["status"] = "unknown"
    rows = [] if mode == "missing" else [row]
    proof = {"state": "closed", "captured-fixture-proof": True}
    case = controller.Scenario.__new__(controller.Scenario)
    case.target = Target(tmp_path / "agent.json", tmp_path)
    case.output = tmp_path / "evidence"
    case.output.mkdir()
    case.phase, case.state = "fresh", {"normal_core_exit": {"fresh": 0}}
    case._external_timer_handle = (controller._record(timer, "timers"), proof)
    case.remaining = lambda maximum: maximum
    calls, pin = [], [1]
    primary = GitHarnessError("controlled", "private fixture failure", ExitCode.CONFLICT)
    monkeypatch.setattr(
        controller, "same_process", lambda *a: None if mode == "liveness" else False
    )
    monkeypatch.setattr(controller, "read_workers", lambda *a: copy.deepcopy(rows))

    def read_proof(*args):
        if mode == "alias":
            raise primary
        return proof

    monkeypatch.setattr(controller, "_worker_state", read_proof)
    monkeypatch.setattr(controller, "HistoryStore", lambda _: SimpleNamespace(pin=lambda: pin[0]))

    def stop(target, handles, timeout):
        calls.append("cleanup")
        assert target is case.target and handles == (case._external_timer_handle,) and timeout > 0
        if mode == "refused":
            raise primary
        rows.clear()
        if mode == "history-change":
            pin[0] += 1
        return [timer["id"]]

    monkeypatch.setattr(controller, "stop_captured_workers", stop)
    case.exit = lambda: calls.append("Core0")

    def pair(native, payload, reply):
        calls.append("strict-pair")
        assert case.state["normal_core_exit"]["fresh"] == 0
        assert payload == controller.PAYLOAD and reply == controller.FIXED
        assert "external_timer_observation" in case.state
        if mode in {"source-error", "capture-error"}:
            raise primary
        return SimpleNamespace(events=("actual-user", "actual-assistant"))

    case.closed_channel_history = pair
    if mode == "capture-error":
        write = Path.write_text

        def broken(path, *args, **kwargs):
            if path.name == "owned-controller.json":
                raise OSError("observer unavailable")
            return write(path, *args, **kwargs)

        monkeypatch.setattr(Path, "write_text", broken)

    # Execute the owning run's actual post-exit block, not a duplicate orchestration.
    tree = ast.parse(Path(controller.__file__).read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Scenario")
    run = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "run")
    start = next(i for i, n in enumerate(run.body) if ast.unparse(n) == "self.exit()")
    finish = next(
        i for i, n in enumerate(run.body) if ast.unparse(n) == "self.verify_timer_stopped(timer)"
    )
    fragment = ast.Module(body=copy.deepcopy(run.body[start : finish + 1]), type_ignores=[])
    code = compile(ast.fix_missing_locations(fragment), str(controller.__file__), "exec")
    namespace = dict(
        self=case, first=object(), timer=timer, PAYLOAD=controller.PAYLOAD, FIXED=controller.FIXED
    )
    if mode in {"closed", "missing"}:
        exec(code, namespace)
        assert case.state["fresh_timer_exited_after_native_exit"]
        assert case.state["external_timer_explicit_cleanup"] == (mode == "closed")
    else:
        with pytest.raises((GitHarnessError, AssertionError)) as caught:
            exec(code, namespace)
        if mode in {"alias", "refused", "source-error", "capture-error"}:
            assert caught.value is primary
        assert "fresh_timer_exited_after_native_exit" not in case.state
    assert calls[:2] == ["Core0", "strict-pair"]
    if mode not in {"closed", "refused", "history-change"}:
        assert "cleanup" not in calls
    if mode not in {"source-error", "capture-error"}:
        assert case.state["canonical_event_count"] == 2
    if mode != "capture-error":
        recorded = json.loads((case.output / "owned-controller.json").read_text())
        observation = recorded["external_timer_observation"]
        assert observation["original"] == timer
        # Existing public failure projection must never export this private vector.
        from tests.support.native_isolation import record_failure

        public = record_failure(case.output, "claude-ordinary", {"controller": recorded})
        assert "captured-fixture-proof" not in json.dumps(public)
        assert timer["id"] not in json.dumps(public)
    else:
        assert case.state["timer_observer_error_type"] == "OSError"
