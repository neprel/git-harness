"""Actual controller observer and readiness boundary with finite synthetic inputs."""

import ast
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native.opencode.readiness import registration_bytes, wait_initial
from tests.support.native_isolation import FAILURE_REPORT_LIMIT
from tests.unit.test_workers import closed_worker as closed_worker_fixture
from tests.unit.test_workers import worker_spec as worker_spec_fixture

closed_worker = closed_worker_fixture
worker_spec = worker_spec_fixture


def observer(tmp_path):
    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    tree = ast.parse(source.read_text())
    functions = [
        x
        for x in tree.body
        if isinstance(x, ast.FunctionDef)
        and x.name in {"capture_readiness", "private_opener", "write_private"}
    ]
    descriptor = {
        "agent_id": "logical",
        "harness": "opencode",
        "opencode": {"session_id": "selected"},
    }
    target = SimpleNamespace(path=tmp_path / "record", runtime_directory=tmp_path / "runtime")
    target.path.write_text(json.dumps(descriptor))
    scope = {
        "out": tmp_path,
        "report": {},
        "transcript": bytearray(b"x" * 2_000_000),
        "registration_bytes": registration_bytes,
        "FAILURE_REPORT_LIMIT": FAILURE_REPORT_LIMIT,
        "json": json,
        "os": os,
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), scope)
    native = SimpleNamespace(
        session_id="selected",
        endpoints={"socket": "private-native"},
        owner=SimpleNamespace(process=SimpleNamespace(pid=123, created_at=1)),
    )
    return scope, target, descriptor, native


def test_actual_observer_overwrites_bounded_last_private_bytes(tmp_path):
    scope, target, _, native = observer(tmp_path)
    call = scope["capture_readiness"]
    call(
        SimpleNamespace(returncode=5, stdout="λ" * 30_000, stderr="ERROR" * 20_000), target, native
    )
    value = json.loads((tmp_path / "controller.json").read_text())["readiness"]
    assert value["exit"] == 5 and value["stdout_truncated"] and value["stderr_truncated"]
    assert len(value["stdout"].encode()) <= FAILURE_REPORT_LIMIT // 2 + 3
    assert (tmp_path / "tui.bin").read_bytes() == bytes(
        scope["transcript"][-FAILURE_REPORT_LIMIT * 64 :]
    )
    for name in ("controller.json", "tui.bin"):
        assert (tmp_path / name).stat().st_mode & 0o777 == 0o600
    call(SimpleNamespace(returncode=0, stdout="LATEST", stderr=""), target, native)
    value = json.loads((tmp_path / "controller.json").read_text())["readiness"]
    assert value["stdout"] == "LATEST" and not value["stdout_truncated"]
    assert isinstance(value, dict)  # One last observation, not a list of prior polls.


def test_readiness_captures_invalid_primary_before_validation(tmp_path):
    scope, target, descriptor, native = observer(tmp_path)

    def capture(result):
        scope["capture_readiness"](result, target, native)

    with pytest.raises(json.JSONDecodeError):
        wait_initial(
            target,
            descriptor,
            "selected",
            registration_bytes(target),
            lambda: SimpleNamespace(returncode=5, stdout="INVALID PRIMARY", stderr="reason"),
            observe=capture,
        )
    value = json.loads((tmp_path / "controller.json").read_text())["readiness"]
    assert value["stdout"] == "INVALID PRIMARY" and value["stderr"] == "reason"


def test_observer_failure_does_not_replace_readiness_result_or_primary(tmp_path, monkeypatch):
    scope, target, descriptor, native = observer(tmp_path)
    monkeypatch.setitem(
        scope,
        "registration_bytes",
        lambda target: (_ for _ in ()).throw(OSError("PRIVATE_OBSERVER")),
    )
    scope["capture_readiness"](SimpleNamespace(returncode=0, stdout="x", stderr=""), target, native)
    assert scope["report"]["readiness_observer_error_type"] == "OSError"

    def broken(result):
        raise RuntimeError("PRIVATE_OBSERVER")

    result = SimpleNamespace(
        returncode=0,
        stdout=json.dumps(
            {
                "target": str(target.path),
                "agent_id": "logical",
                "harness": "opencode",
                "session_id": "selected",
                "available": True,
                "status": "idle",
            }
        ),
    )
    assert (
        wait_initial(
            target,
            descriptor,
            "selected",
            registration_bytes(target),
            lambda: result,
            observe=broken,
        )
        is result
    )
    with pytest.raises(json.JSONDecodeError):
        wait_initial(
            target,
            descriptor,
            "selected",
            registration_bytes(target),
            lambda: SimpleNamespace(returncode=5, stdout="INVALID"),
            observe=broken,
        )


def test_existing_send_readiness_wires_actual_target_and_captured_native(tmp_path):
    from unittest.mock import Mock

    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    tree = ast.parse(source.read_text())
    exercise = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "exercise")
    call = next(
        n
        for n in ast.walk(exercise)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "wait_initial"
    )
    callback = next(k.value for k in call.keywords if k.arg == "observe")
    observed, target, native, result = Mock(), object(), object(), object()
    capture = eval(
        compile(ast.Expression(callback), str(source), "eval"),
        {
            "capture_readiness": observed,
            "target": target,
            "captured": native,
        },
    )
    capture(result)
    observed.assert_called_once_with(result, target, native)


@pytest.mark.parametrize(
    "change",
    [
        None,
        "unknown-process",
        "replacement",
        "foreign-row",
        "refused",
        "observer-error",
        "unclosed",
    ],
)
def test_family_timer_retirement_requires_exact_ended_fixture_resource(
    worker_spec, closed_worker, tmp_path, monkeypatch, change
):
    import contextlib
    import copy

    from git_harness import processes as service
    from git_harness import session
    from git_harness.errors import GitHarnessError
    from tests.support.native_isolation import record_failure

    source = Path(__file__).parents[1] / "native/opencode/family_controller.py"
    tree = ast.parse(source.read_text())
    function = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "retire_external_timer"
    )
    child, _, record, pid_path = closed_worker
    original = service.read_workers(worker_spec.target, "timers")[0]
    proof = service._worker_state(worker_spec.target, record)
    captured = (record, copy.deepcopy(proof))
    descriptor = worker_spec.target.path.read_bytes()
    private = tmp_path / "family-private"
    private.mkdir()
    scope = dict(
        contextlib=contextlib,
        time=SimpleNamespace(sleep=None),
        report={},
        out=private,
        closed=False,
        registration_bytes=registration_bytes,
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), scope)
    original_bytes = pid_path.read_bytes()
    if change == "replacement":
        value = json.loads(original_bytes)
        value["created_at"] += 1
        session.atomic_json(pid_path, value)
    elif change == "foreign-row":
        session.atomic_json(
            pid_path.with_name("22222222222242228222222222222222.pid"), json.loads(original_bytes)
        )
    if change == "unclosed":
        value = json.loads(original_bytes)
        value["runtime"]["state"] = "running"
        session.atomic_json(pid_path, value)
    if change == "unknown-process":
        monkeypatch.setattr(session, "process_alive", lambda _: None)
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        assert seconds == 0.02
        child.stdin.write(b"x")
        child.stdin.flush()
        child.wait(timeout=2)

    scope["time"].sleep = sleep
    calls = []
    stop = service.stop_captured_workers
    primary = GitHarnessError("controlled", "private fixture primary")

    def cleanup(target, handles, timeout):
        calls.append(handles)
        if change != "observer-error":
            assert (
                json.loads((private / "controller.json").read_text())["external_timer_observation"][
                    "process_alive"
                ]
                is False
            )
        assert handles == [captured] and child.poll() == 0
        if change in {"refused", "observer-error"}:
            raise primary
        return stop(target, handles, timeout)

    if change == "observer-error":
        monkeypatch.setattr(
            session,
            "atomic_json",
            lambda *a, **kw: (_ for _ in ()).throw(OSError("observer unavailable")),
        )
    monkeypatch.setattr(service, "stop_captured_workers", cleanup)
    if change is None:
        scope["retire_external_timer"](worker_spec.target, original, captured)
        assert calls == [[captured]] and sleeps == [0.02]
        assert (
            not pid_path.exists()
            and scope["report"]["external_timer_explicit_fixture_cleanup"] is True
        )
        assert session.process_alive(worker_spec.owner.process) is True
        assert (private / "controller.json").stat().st_mode & 0o777 == 0o600
        public = record_failure(private, "opencode-family", {"controller": scope["report"]})
        assert original["id"] not in json.dumps(
            public
        ) and "external_timer_observation" not in json.dumps(public)
    else:
        with pytest.raises((AssertionError, GitHarnessError)) as caught:
            scope["retire_external_timer"](worker_spec.target, original, captured)
        if change in {"refused", "observer-error"}:
            assert caught.value is primary and calls == [[captured]]
        else:
            assert not calls
        assert (
            pid_path.exists() and "external_timer_explicit_fixture_cleanup" not in scope["report"]
        )
    assert worker_spec.target.path.read_bytes() == descriptor


@pytest.mark.parametrize("observer_error", [False, True])
def test_real_receipt_is_retained_before_the_controller_view_wait(
    tmp_path, monkeypatch, observer_error
):
    import contextlib

    scope, _, _, native = observer(tmp_path)
    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    tree = ast.parse(source.read_text())
    exercise = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "exercise")
    wrapped = next(
        n for n in exercise.body if isinstance(n, ast.FunctionDef) and n.name == "wrapped_client"
    )
    primary = RuntimeError("controlled blocked view")

    def interrupted():
        raise primary

    def broken():
        raise OSError("PRIVATE_OBSERVER")

    attempts = []
    scope.update(
        original=lambda captured: (
            SimpleNamespace(
                queue=lambda *args: SimpleNamespace(status=SimpleNamespace(value="accepted"))
            ),
            object(),
        ),
        attempts=attempts,
        Path=Path,
        contextlib=contextlib,
        pump=interrupted,
    )
    if observer_error:
        scope["write_private"] = broken
    monkeypatch.setenv("TASK013_ROUTE_HOME", str(tmp_path / "route-home"))
    exec(compile(ast.Module(body=[wrapped], type_ignores=[]), str(source), "exec"), scope)
    client, _ = scope["wrapped_client"](native)
    with pytest.raises(RuntimeError) as failure:
        client.queue("literal payload")
    assert failure.value is primary and attempts == ["accepted"]
    if not observer_error:
        report = json.loads((tmp_path / "controller.json").read_text())
        assert report["transition_native_api_attempts"] == 1
        assert "actual_view_revoked_after_real_receipt" not in report
        assert "result" not in report


def test_observed_retirement_is_retained_before_exact_worker_end_wait(tmp_path):
    import contextlib
    import io

    from git_harness.processes import ProcessIdentity

    scope, _, _, _ = observer(tmp_path)
    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    tree = ast.parse(source.read_text())
    exercise = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "exercise")
    first = next(
        i
        for i, n in enumerate(exercise.body)
        if isinstance(n, ast.Assert) and "exit_code" in ast.unparse(n)
    )
    last = next(
        i
        for i, n in enumerate(exercise.body)
        if isinstance(n, ast.While) and "process_alive" in ast.unparse(n.test)
    )
    primary = RuntimeError("controlled worker wait")

    def interrupted(process):
        raise primary

    scope["report"]["actual_view_revoked_after_real_receipt"] = True
    scope.update(
        contextlib=contextlib,
        exit_code=0,
        attempts=["accepted"],
        output=io.StringIO("Message sent.\n"),
        error=io.StringIO(),
        count=lambda: 1,
        before_count=1,
        timer_record=SimpleNamespace(pid=os.getpid(), created_at=1),
        ProcessIdentity=ProcessIdentity,
        process_alive=interrupted,
    )
    with pytest.raises(RuntimeError) as failure:
        exec(
            compile(
                ast.Module(body=exercise.body[first : last + 1], type_ignores=[]),
                str(source),
                "exec",
            ),
            scope,
        )
    assert failure.value is primary
    report = json.loads((tmp_path / "controller.json").read_text())
    assert report["actual_view_revoked_after_real_receipt"] is True
    assert report["transition_cli_exit"] == 0 and report["transition_native_api_attempts"] == 1
    assert "external_timer_ended_and_fixture_cleaned" not in report and "result" not in report


def test_original_controller_failure_is_retained_before_cleanup_can_fail(tmp_path):
    import contextlib

    scope, _, _, _ = observer(tmp_path)
    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    tree = ast.parse(source.read_text())
    lifecycle = next(n for n in reversed(tree.body) if isinstance(n, ast.Try))
    primary = RuntimeError("controlled cleanup failure")

    def broken(stage):
        assert stage == "cleanup"
        raise primary

    scope.update(contextlib=contextlib, progress=broken)
    scope["report"].update(result="failed", error="PRIVATE_ORIGINAL")
    with pytest.raises(RuntimeError) as failure:
        exec(
            compile(ast.Module(body=lifecycle.finalbody, type_ignores=[]), str(source), "exec"),
            scope,
        )
    assert failure.value is primary
    assert json.loads((tmp_path / "controller.json").read_text())["error"] == "PRIVATE_ORIGINAL"
