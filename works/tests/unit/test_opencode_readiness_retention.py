"""Actual controller observer and readiness boundary with finite synthetic inputs."""

import ast
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native.opencode.readiness import registration_bytes, wait_initial
from tests.support.native_isolation import FAILURE_REPORT_LIMIT


def observer(tmp_path):
    source = Path(__file__).parents[1] / "native/opencode/send_controller.py"
    tree = ast.parse(source.read_text())
    functions = [
        x
        for x in tree.body
        if isinstance(x, ast.FunctionDef) and x.name in {"capture_readiness", "private_opener"}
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
