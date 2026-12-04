"""Actual fixture functions loaded as AST; no Native top-level code is executed."""

import ast
import copy
import json
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.cli import build_parser

SOURCE = Path(__file__).parents[1] / "native/opencode/send_controller.py"


@pytest.fixture
def case(tmp_path):
    tree = ast.parse(SOURCE.read_text())
    functions = [
        n
        for n in tree.body
        if isinstance(n, ast.FunctionDef) and n.name in {"cli", "wait_initial_idle"}
    ]
    assert len(functions) == 2
    clock = [64.0]
    namespace = {
        "json": json,
        "Decimal": Decimal,
        "time": SimpleNamespace(
            monotonic=lambda: clock[0],
            sleep=lambda delay: clock.__setitem__(0, clock[0] + delay),
        ),
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(SOURCE), "exec"), namespace)
    target = SimpleNamespace(path=tmp_path / "record", runtime_directory=tmp_path / "runtime")
    target.runtime_directory.mkdir()
    data = {
        "agent_id": "controlled-agent",
        "harness": "opencode",
        "opencode": {"session_id": "controlled-session"},
    }
    target.path.write_text(json.dumps(data))
    (target.runtime_directory / "owners.json").write_text("controlled original owner")
    original = target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes()

    def payload(available=True, status="idle"):
        return {
            "target": str(target.path),
            "agent_id": data["agent_id"],
            "harness": "opencode",
            "session_id": "controlled-session",
            "available": available,
            "status": status,
        }

    def wait():
        return namespace["wait_initial_idle"](
            target,
            {"OPENCODE_PASSWORD": "unrelated-caller-password"},
            65,
            data,
            "controlled-session",
            original,
        )

    return SimpleNamespace(
        namespace=namespace,
        clock=clock,
        target=target,
        data=data,
        original=original,
        payload=payload,
        wait=wait,
        tree=tree,
    )


@pytest.mark.parametrize("first", [(5, None, "unknown"), (0, True, "busy"), (3, False, "offline")])
def test_actual_exercise_prefix_only_sends_once_after_fully_verified_idle(case, first):
    node = copy.deepcopy(
        next(n for n in case.tree.body if isinstance(n, ast.FunctionDef) and n.name == "exercise")
    )
    cut = next(
        i
        for i, n in enumerate(node.body)
        if isinstance(n, ast.Assign)
        and any(
            isinstance(t, ast.Subscript) and ast.unparse(t) == "report['idle_cli_admission_exit']"
            for t in n.targets
        )
    )
    node.body = [n for n in node.body[: cut + 1] if not isinstance(n, (ast.Import, ast.ImportFrom))]
    requests, messages = [], []

    def cli(args, caller, *, timeout=10):
        requests.append(args[0])
        if args[0] == "message":
            assert requests == ["check", "check", "message"]
            messages.append(args)
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        assert caller["OPENCODE_PASSWORD"] == "unrelated-caller-password"
        parsed = build_parser().parse_args(args)
        assert 0 < parsed.timeout <= 65 - case.clock[0] and parsed.timeout == timeout
        code, available, status = first if len(requests) == 1 else (0, True, "idle")
        case.clock[0] += 0.2
        return SimpleNamespace(
            returncode=code, stdout=json.dumps(case.payload(available, status)), stderr=""
        )

    case.namespace.update(
        cli=cli,
        read_registration=lambda target: case.data,
        binding=Mock(return_value="controlled original binding"),
        Path=SimpleNamespace(cwd=lambda: case.target.path.parent),
        report={},
    )
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), "exec"), case.namespace)
    case.namespace["exercise"]("never-contacted", "controlled-session", case.target, {}, 65)
    assert len(messages) == 1 and case.clock[0] == pytest.approx(64.45)
    assert messages[0][-1] == "SEND_IDLE 世界\nquotes ' and $(data)\n"
    assert case.namespace["report"]["idle_cli_admission_exit"] == 0


@pytest.mark.parametrize("state", [(5, None, "unknown"), (0, True, "busy"), (3, False, "offline")])
def test_permanent_nonready_fails_at_same_end_without_message(case, state):
    calls = []

    def cli(args, caller, *, timeout):
        assert args[0] == "check" and 0 < timeout <= 65 - case.clock[0]
        calls.append(args)
        case.clock[0] += 0.2
        return SimpleNamespace(
            returncode=state[0], stdout=json.dumps(case.payload(*state[1:])), stderr=""
        )

    case.namespace["cli"] = cli
    with pytest.raises(TimeoutError):
        case.wait()
    assert len(calls) == 4 and case.clock[0] <= 65.2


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
        "agent",
        "harness",
        "session",
        "registration",
        "owner",
    ],
)
def test_malformed_or_foreign_observation_fails_without_second_check_or_message(case, kind):
    def cli(args, caller, *, timeout):
        assert args[0] == "check"
        payload = case.payload()
        code = 0
        if kind == "registration":
            case.target.path.write_text("different registration")
        elif kind == "owner":
            (case.target.runtime_directory / "owners.json").write_text("different owner")
        elif kind == "missing":
            del payload["available"]
        elif kind == "status":
            payload["status"] = "unrecognized"
        elif kind == "availability":
            payload["available"] = 1
        elif kind == "exit":
            code = 5
        elif kind in {"target", "agent", "harness", "session"}:
            payload[{"agent": "agent_id", "session": "session_id"}.get(kind, kind)] = "foreign"
        stdout = "not JSON" if kind == "bad-json" else json.dumps([] if kind == "list" else payload)
        return SimpleNamespace(returncode=code, stdout=stdout, stderr="")

    probe = Mock(side_effect=cli)
    case.namespace["cli"] = probe
    with pytest.raises((AssertionError, ValueError, KeyError)):
        case.wait()
    assert probe.call_count == 1


@pytest.mark.parametrize("which", ["registration", "owner", "session"])
def test_already_changed_original_identity_fails_before_query(case, which):
    if which == "registration":
        case.target.path.write_text("foreign")
    elif which == "owner":
        (case.target.runtime_directory / "owners.json").write_text("foreign")
    else:
        case.data["opencode"]["session_id"] = "foreign"
    probe = Mock()
    case.namespace["cli"] = probe
    with pytest.raises(AssertionError):
        case.wait()
    probe.assert_not_called()


def test_late_idle_rejected_and_expired_phase_never_queries(case):
    def cli(*args, **kwargs):
        case.clock[0] = 65
        return SimpleNamespace(returncode=0, stdout=json.dumps(case.payload()), stderr="")

    probe = Mock(side_effect=cli)
    case.namespace["cli"] = probe
    with pytest.raises(TimeoutError):
        case.wait()
    assert probe.call_count == 1
    probe.reset_mock()
    with pytest.raises(TimeoutError):
        case.wait()
    probe.assert_not_called()


def test_original_cli_exception_is_not_swallowed_or_retried(case):
    import subprocess

    error = subprocess.TimeoutExpired("controlled check", 0.1)
    probe = Mock(side_effect=error)
    case.namespace["cli"] = probe
    with pytest.raises(subprocess.TimeoutExpired) as caught:
        case.wait()
    assert caught.value is error and probe.call_count == 1


@pytest.mark.parametrize("remaining", [60, 1, 0.4, 0.000000001])
def test_readiness_probe_budget_uses_valid_public_duration_and_remaining_process_bound(
    case, remaining
):
    case.clock[0] = 65 - remaining
    requests = []

    def cli(args, caller, *, timeout):
        parsed = build_parser().parse_args(args)
        assert parsed.timeout == timeout and 0 < timeout <= min(10, 65 - case.clock[0])
        requests.append(args)
        return SimpleNamespace(returncode=0, stdout=json.dumps(case.payload()), stderr="")

    case.namespace["cli"] = cli
    assert case.wait().returncode == 0 and len(requests) == 1


@pytest.mark.parametrize("supplied", [None, 0.25])
def test_actual_cli_preserves_default_ten_and_only_clamps_explicit_call(case, supplied):
    requests = []

    def run(argv, **kwargs):
        requests.append((argv, kwargs))
        return SimpleNamespace(returncode=0)

    case.namespace.update(
        subprocess=SimpleNamespace(run=run),
        sys=SimpleNamespace(executable="controlled-python"),
        transcript=bytearray(),
        report={},
    )
    function = case.namespace["cli"]
    function(["check"], {}, **({} if supplied is None else {"timeout": supplied}))
    assert requests[0][0] == ["controlled-python", "-I", "-m", "git_harness", "check"]
    assert requests[0][1]["timeout"] == (10 if supplied is None else supplied)
    assert requests[0][1]["capture_output"] is True
    assert case.namespace["report"]["cli_io"][0]["command"] == "check"
