"""Initial readiness waits for state while preserving original registration/owner."""

import json
from types import SimpleNamespace

import pytest

from tests.native.opencode.readiness import wait_initial

pytestmark = pytest.mark.unit


@pytest.fixture
def case(tmp_path, monkeypatch):
    target = SimpleNamespace(path=tmp_path / "record", runtime_directory=tmp_path / "runtime")
    target.runtime_directory.mkdir()
    data = {
        "agent_id": "controlled-agent",
        "harness": "opencode",
        "opencode": {"session_id": "controlled-session"},
    }
    target.path.write_text(json.dumps(data))
    (target.runtime_directory / "owners.json").write_text("original owner")
    original = target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes()
    monkeypatch.setattr("tests.native.opencode.readiness.time.sleep", lambda delay: None)
    payload = dict(
        target=str(target.path),
        agent_id=data["agent_id"],
        harness="opencode",
        session_id="controlled-session",
        available=True,
        status="idle",
    )

    def wait(check, *, idle=False):
        return wait_initial(target, data, "controlled-session", original, check, idle=idle)

    return SimpleNamespace(target=target, payload=payload, wait=wait)


@pytest.mark.parametrize("idle", [False, True])
@pytest.mark.parametrize("first", [(5, None, "unknown"), (3, False, "offline")])
def test_readiness_awaits_required_state_without_a_runner_speed_limit(case, first, idle):
    calls = []

    def check():
        calls.append(True)
        code, available, status = first if len(calls) < 400 else (0, True, "idle")
        return SimpleNamespace(
            returncode=code,
            stdout=json.dumps({**case.payload, "available": available, "status": status}),
        )

    assert case.wait(check, idle=idle).returncode == 0
    assert len(calls) == 400


def test_available_busy_is_ready_for_cases_and_family_but_send_waits_for_idle(case):
    calls = []

    def check():
        calls.append(True)
        return SimpleNamespace(
            returncode=0,
            stdout=json.dumps({**case.payload, "status": "busy" if len(calls) < 3 else "idle"}),
        )

    case.wait(check)
    assert len(calls) == 1
    calls.clear()
    case.wait(check, idle=True)
    assert len(calls) == 3


@pytest.mark.parametrize(
    "kind",
    [
        "bad-json",
        "list",
        "missing",
        "status",
        "availability",
        "exit",
        "target",
        "agent_id",
        "harness",
        "session_id",
        "registration",
        "owner",
    ],
)
def test_malformed_or_foreign_state_fails_before_any_message_or_second_check(case, kind):
    calls = []

    def check():
        calls.append(True)
        value = dict(case.payload)
        if kind == "registration":
            case.target.path.write_text("changed")
        elif kind == "owner":
            (case.target.runtime_directory / "owners.json").write_text("changed")
        elif kind == "missing":
            del value["available"]
        elif kind in {"target", "agent_id", "harness", "session_id", "status"}:
            value[kind] = "foreign"
        elif kind == "availability":
            value["available"] = 1
        stdout = "not JSON" if kind == "bad-json" else json.dumps([] if kind == "list" else value)
        return SimpleNamespace(returncode=5 if kind == "exit" else 0, stdout=stdout)

    with pytest.raises((AssertionError, json.JSONDecodeError, KeyError)):
        case.wait(check)
    assert calls == [True]


@pytest.mark.parametrize("fixture", ["cases", "family"])
def test_actual_initial_prefix_waits_for_verified_available_busy_without_message(
    case, tmp_path, monkeypatch, fixture
):
    import ast
    from pathlib import Path
    from unittest.mock import Mock

    source = Path(__file__).parents[1] / f"native/opencode/{fixture}_controller.py"
    function = next(
        n
        for n in ast.parse(source.read_text()).body
        if isinstance(n, ast.FunctionDef)
        and n.name == ("launch_case" if fixture == "cases" else "exercise")
    )
    start = next(
        i
        for i, n in enumerate(function.body)
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "data"
    )
    end = next(
        i
        for i, n in enumerate(function.body)
        if isinstance(n, ast.Assign)
        and ast.unparse(n.targets[0]) == ("connection" if fixture == "cases" else "timer")
    )
    prefix = ast.Module(body=function.body[start:end], type_ignores=[])
    calls = []

    def cli(arguments, *unused):
        calls.append(arguments)
        if fixture == "family":
            assert json.loads((tmp_path / "progress.json").read_text())["phase"] == "readiness"
        assert arguments == ["check", "--target", str(case.target.path), "--json"]
        return SimpleNamespace(
            returncode=5 if len(calls) == 1 else 0,
            stdout=json.dumps(
                {
                    **case.payload,
                    "available": None if len(calls) == 1 else True,
                    "status": "unknown" if len(calls) == 1 else "busy",
                }
            ),
        )

    data = json.loads(case.target.path.read_text())
    binding = Mock(
        return_value=SimpleNamespace(
            owner=SimpleNamespace(
                key=SimpleNamespace(
                    process=SimpleNamespace(pid=123),
                    target=str(case.target.path),
                    launch_directory=str(tmp_path),
                    token="original",
                )
            ),
            responder="original endpoint",
        )
    )
    namespace = dict(
        target=case.target,
        selected=case.target.path,
        cwd=tmp_path,
        env={},
        environment={},
        native={"pid": 123},
        record={},
        a="controlled-session",
        data=data,
        read_registration=lambda target: data,
        binding=binding,
        wait_initial=wait_initial,
        cli=cli,
    )
    if fixture == "family":
        from scripts.run_native import write_incomplete_report

        progress_function = next(
            n
            for n in ast.parse(source.read_text()).body
            if isinstance(n, ast.FunctionDef) and n.name == "progress"
        )
        namespace.update(
            progress_report=tmp_path / "progress.json",
            write_incomplete_report=write_incomplete_report,
        )
        exec(
            compile(ast.Module(body=[progress_function], type_ignores=[]), str(source), "exec"),
            namespace,
        )
    exec(compile(prefix, str(source), "exec"), namespace)
    assert len(calls) == 2
    binding.assert_called_once_with(case.target, data)
    if fixture == "family":
        assert json.loads((tmp_path / "progress.json").read_text()) == {
            "result": "incomplete",
            "case": "opencode-family",
            "phase": "timer",
        }
