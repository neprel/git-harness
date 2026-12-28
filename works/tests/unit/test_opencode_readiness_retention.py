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
        "unknown-status",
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
    if change == "unknown-status":
        read = service.read_workers
        monkeypatch.setattr(
            service,
            "read_workers",
            lambda *args: [{**row, "status": "unknown"} for row in read(*args)],
        )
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
    observed = scope["report"]["failure_observation"]
    assert observed["timer_row_count"] == scope["report"]["external_timer_observation"]["row_count"]
    assert (
        observed["timer_process_alive"]
        is scope["report"]["external_timer_observation"]["process_alive"]
    )
    assert observed["timer_unknown_count"] == (1 if change in {"unknown-status", "unclosed"} else 0)
    public = record_failure(private, "opencode-family", {"controller": scope["report"]})
    assert public["observation"] == observed
    assert original["id"] not in json.dumps(public) and str(
        worker_spec.target.path
    ) not in json.dumps(public)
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


@pytest.mark.parametrize("retired", [True, False])
def test_actual_retired_send_guard_and_snapshot_precede_fixture_cleanup(
    tmp_path, workspace, monkeypatch, retired
):
    import contextlib
    import io

    from git_harness.delivery import DeliveryStatus
    from git_harness.harnesses.base import SendRequest
    from git_harness.harnesses.opencode import send as operation
    from git_harness.session import Target
    from tests.unit.test_opencode_witness import native_witness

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
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and ast.unparse(n.value.func) == "cleanup_external_timer"
    )
    primary = RuntimeError("controlled cleanup entry")
    handle = (object(), {})
    original_row = {}
    entered = []

    def cleanup(target, original, captured, native):
        assert original is original_row and captured is handle
        retained = json.loads((tmp_path / "controller.json").read_text())
        assert retained["transition_cli_exit"] == 0
        assert retained["retired_route_refused_without_queue"] is True
        entered.append(native)
        raise primary

    with native_witness(workspace, monkeypatch) as (native, state):
        state["value"] = "revoked" if retired else "current"
        scope["report"]["actual_view_revoked_after_real_receipt"] = True
        scope.update(
            contextlib=contextlib,
            exit_code=0,
            attempts=["accepted"],
            output=io.StringIO("Message sent.\n"),
            error=io.StringIO(),
            count=lambda: 1,
            before_count=1,
            operation=operation,
            original=operation.native_client,
            SendRequest=SendRequest,
            DeliveryStatus=DeliveryStatus,
            captured=native,
            target=Target(workspace.work / "agent.json", workspace.work),
            cleanup_external_timer=cleanup,
            workers=[original_row],
            timer_handle=handle,
        )
        with pytest.raises(RuntimeError if retired else AssertionError) as failure:
            exec(
                compile(
                    ast.Module(body=exercise.body[first : last + 1], type_ignores=[]),
                    str(source),
                    "exec",
                ),
                scope,
            )
        if retired:
            assert failure.value is primary and entered == [native]
        else:
            assert "retired route reached native queue client" in str(failure.value)
            assert not entered
    retained = json.loads((tmp_path / "controller.json").read_text()) if retired else {}
    assert "external_timer_explicit_fixture_cleanup" not in retained and "result" not in retained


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


@pytest.mark.parametrize(
    "change",
    [
        "active",
        "ended",
        "unknown-worker",
        "unknown-native",
        "replacement",
        "foreign-row",
        "refused",
    ],
)
def test_send_cleanup_uses_only_actual_original_fixture_handle(
    worker_spec, processes, tmp_path, monkeypatch, change
):
    import contextlib
    import copy
    import select
    import sys

    from git_harness import processes as service
    from git_harness import session
    from git_harness.errors import GitHarnessError
    from git_harness.history import HistoryStore
    from tests.support.worker_program import native_arguments

    script = (
        "import sys;sys.path.insert(0,sys.argv.pop(1));"
        "from tests.support.worker_program import main;main()"
    )
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            script,
            str(Path(__file__).parents[2]),
            "--target",
            str(worker_spec.target.path),
            "--kind",
            "timers",
            "--configuration",
            '{"every":3600}',
            *native_arguments(worker_spec.native),
        ]
    )
    assert select.select([child.stdout], [], [], 3)[0]
    public = json.loads(child.stdout.readline())
    original = service.read_workers(worker_spec.target, "timers")[0]
    record = service._record(original, "timers")
    assert public["id"] == record.identifier and original["status"] == "running"
    proof = copy.deepcopy(service._worker_state(worker_spec.target, record))
    assert proof["state"] == "running"
    captured = (record, proof)
    path = service._record_path(worker_spec.target, record)
    if change == "ended":
        child.terminate()
        child.wait(timeout=2)
    elif change == "replacement":
        value = json.loads(path.read_text())
        value["created_at"] += 1
        session.atomic_json(path, value)
    elif change == "foreign-row":
        session.atomic_json(
            path.with_name("22222222222242228222222222222222.pid"), json.loads(path.read_text())
        )
    actual_alive = session.process_alive
    if change in {"unknown-worker", "unknown-native"}:
        unknown = record.pid if change == "unknown-worker" else worker_spec.owner.process.pid
        monkeypatch.setattr(
            session,
            "process_alive",
            lambda process: None if process.pid == unknown else actual_alive(process),
        )
    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    function = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name == "cleanup_external_timer"
    )
    scope = dict(
        contextlib=contextlib, registration_bytes=registration_bytes, out=tmp_path, report={}
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), scope)
    descriptor = worker_spec.target.path.read_bytes()
    store = HistoryStore(worker_spec.target)
    pin = store.pin()
    before = {p: p.read_bytes() for p in path.parent.glob("*.pid")}
    stop = service.stop_captured_workers
    calls = []
    primary = GitHarnessError("controlled", "fixture stop refused")

    def cleanup(target, handles, timeout):
        facts = json.loads((tmp_path / "external-timer.private.json").read_text())
        assert type(facts["process_alive"]) is bool and facts["native_process_alive"] is True
        assert handles == [captured]
        calls.append(handles)
        if change == "refused":
            raise primary
        return stop(target, handles, timeout)

    monkeypatch.setattr(service, "stop_captured_workers", cleanup)
    if change in {"active", "ended"}:
        scope["cleanup_external_timer"](worker_spec.target, original, captured, worker_spec.native)
        assert (
            calls == [[captured]]
            and actual_alive(service.ProcessIdentity(record.pid, record.created_at)) is False
        )
        assert service.read_workers(worker_spec.target, "timers") == []
        assert scope["report"]["external_timer_explicit_fixture_cleanup"] is True
        assert actual_alive(worker_spec.native.owner.process) is True
    else:
        with pytest.raises((AssertionError, GitHarnessError)) as error:
            scope["cleanup_external_timer"](
                worker_spec.target, original, captured, worker_spec.native
            )
        if change == "refused":
            assert error.value is primary and calls == [[captured]]
        else:
            assert not calls
        assert all(p.read_bytes() == data for p, data in before.items())
        assert "external_timer_explicit_fixture_cleanup" not in scope["report"]
    assert worker_spec.target.path.read_bytes() == descriptor and store.pin() == pin
    assert (tmp_path / "external-timer.private.json").stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize(
    "label,code,cleanup_error",
    [
        ("initial", 0, None),
        ("initial", 7, None),
        ("resumed", 0, None),
        ("initial", 7, "join"),
        ("initial", 0, "write"),
    ],
)
def test_cold_exit_retains_actual_status_and_only_available_bounded_tail(
    tmp_path, processes, monkeypatch, label, code, cleanup_error
):
    import contextlib
    import errno
    import select
    import sys
    import threading

    source = Path(__file__).parents[1] / "native/opencode/cold_controller.py"
    function = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name == "finish_view"
    )
    reader, writer = os.pipe()
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import os,sys;os.write(1,b'PRIVATE_FINAL_TAIL');sys.exit(int(sys.argv[1]))",
            str(code),
        ],
        stdout=writer,
    )
    os.close(writer)
    drainer = threading.Thread(target=lambda: None)
    drainer.start()
    drainer.join()
    scope = dict(
        os=os,
        select=select,
        errno=errno,
        contextlib=contextlib,
        report={},
        out=tmp_path,
        transcript=bytearray(b"x" * 2_000_000),
        stop_io=threading.Event(),
        drainer=drainer,
        pid=child.pid,
        master=reader,
        progress=lambda phase: None,
        FAILURE_REPORT_LIMIT=FAILURE_REPORT_LIMIT,
    )

    def exit_tui():
        assert child.wait(timeout=3) == code
        scope["status"] = code << 8  # Actual owned child's exit represented as waitstatus.

    scope["exit_tui"] = exit_tui
    if cleanup_error == "join":

        def broken_join():
            raise RuntimeError("PRIVATE_CLEANUP")

        scope["drainer"] = SimpleNamespace(join=broken_join)
    elif cleanup_error == "write":
        original_write = Path.write_bytes

        def broken_write(path, value):
            if path == tmp_path / (label + ".tui.bin"):
                raise OSError("PRIVATE_CLEANUP")
            return original_write(path, value)

        monkeypatch.setattr(Path, "write_bytes", broken_write)
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), scope)
    try:
        if code or cleanup_error:
            with pytest.raises(AssertionError if code else OSError) as error:
                scope["finish_view"](label)
            if code:
                assert error.value.args == (code,)
        else:
            assert scope["finish_view"](label) == 0
        field = "first_exit" if label == "initial" else "second_exit"
        retained = json.loads((tmp_path / "controller.json").read_text())
        assert retained[field] == code and "result" not in retained
        assert (tmp_path / "controller.json").stat().st_mode & 0o777 == 0o600
        if cleanup_error is None:
            tail = (tmp_path / (label + ".tui.bin")).read_bytes()
            assert len(tail) == FAILURE_REPORT_LIMIT * 64
            assert tail.endswith(b"PRIVATE_FINAL_TAIL")
        assert child.poll() == code
    finally:
        with contextlib.suppress(OSError):
            os.close(reader)
