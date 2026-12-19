"""Only positive MESSAGE gets case remainder/root file capture; no Native."""

import os
import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from tests.native.claude import controller, import_controller
from tests.unit.test_tmux import state
from tests.unit.test_tmux import transport as transport


@pytest.mark.parametrize("kind", [controller.Scenario, import_controller.ImportedScenario])
@pytest.mark.parametrize(
    "command,expected,limit,spooled",
    [
        ("message", 0, 75, True),
        ("message", 3, 20, False),
        ("message", None, 8, False),
        ("check", 0, 20, False),
        ("sync", 0, 20, False),
    ],
)
def test_actual_inherited_cli_bound_arguments_stdio_and_single_clock(
    monkeypatch, tmp_path, kind, command, expected, limit, spooled
):
    case = kind.__new__(kind)
    case.started, case.deadline = 0, 80
    case.output, case.target = tmp_path, SimpleNamespace(path=tmp_path / "target")
    case.state = {"cli": []}
    clock = Mock(return_value=5)
    monkeypatch.setattr(controller.time, "monotonic", clock)
    stdout, stderr = "世界\r\nnext\r".encode(), b"PRIVATE_ERROR\r\n"

    def run(argv, **kwargs):
        assert argv == [
            sys.executable,
            "-I",
            "-B",
            "-m",
            "git_harness",
            command,
            "PRIVATE_PAYLOAD",
            "--target",
            str(case.target.path),
            "--timeout",
            "5s" if expected is None else "15s",
        ]
        assert "timeout" not in kwargs and kwargs["text"] is True and kwargs["input"] == ""
        if spooled:
            assert set(kwargs) == {"stdout", "stderr", "text", "input"}
            os.write(kwargs["stdout"].fileno(), stdout)
            os.write(kwargs["stderr"].fileno(), stderr)
            return subprocess.CompletedProcess(argv, 0)
        assert set(kwargs) == {"capture_output", "text", "input"}
        assert kwargs["capture_output"] is True
        return subprocess.CompletedProcess(argv, expected or 0, "original", "original error")

    monkeypatch.setattr(controller.subprocess, "run", run)
    result = case.cli(command, "PRIVATE_PAYLOAD", expected=expected)
    assert result.stdout == ("世界\nnext\n" if spooled else "original")
    assert result.stderr == ("PRIVATE_ERROR\n" if spooled else "original error")
    assert case.state["cli"][0]["argv"] == (command, "PRIVATE_PAYLOAD")
    clock.assert_not_called()


@pytest.mark.parametrize("read_fails", [False, True])
def test_original_timeout_identity_cause_and_byte_partial_output_survive_optional_capture_failure(
    monkeypatch, tmp_path, read_fails
):
    original = subprocess.TimeoutExpired(["PRIVATE"], 3, output=b"old", stderr=b"old error")
    cause = ValueError("PRIVATE_CAUSE")
    original.__cause__ = cause

    def run(argv, **kwargs):
        os.write(kwargs["stdout"].fileno(), b"PARTIAL\r\n")
        os.write(kwargs["stderr"].fileno(), b"ERROR\r\n")
        raise original

    monkeypatch.setattr(controller.subprocess, "run", run)
    if read_fails:
        monkeypatch.setattr(controller.os, "pread", Mock(side_effect=OSError("capture failed")))
    with pytest.raises(subprocess.TimeoutExpired) as caught:
        controller._message_command(["PRIVATE"], tmp_path)
    assert caught.value is original and original.__cause__ is cause
    assert original.output == (b"old" if read_fails else b"PARTIAL\r\n")
    assert original.stderr == (b"old error" if read_fails else b"ERROR\r\n")


def test_completed_root_does_not_wait_for_descendant_pipe_eof_or_kill_descendant(tmp_path):
    import psutil

    pidfile = tmp_path / "ordinary-child"
    code = """import subprocess,sys
from pathlib import Path
p=subprocess.Popen([sys.executable,"-I","-B","-c","import threading;threading.Event().wait()"])
Path(sys.argv[1]).write_text(str(p.pid))
sys.stdout.write("ROOT\\r\\n");sys.stdout.flush()
sys.stderr.write("ERROR\\r\\n");sys.stderr.flush()
"""
    try:
        result = controller._message_command(
            [sys.executable, "-I", "-B", "-c", code, str(pidfile)], tmp_path
        )
        child = psutil.Process(int(pidfile.read_text()))
        assert result.returncode == 0 and result.stdout == "ROOT\n" and result.stderr == "ERROR\n"
        assert child.is_running()
    finally:
        if pidfile.exists():
            child = psutil.Process(int(pidfile.read_text()))
            child.terminate()
            child.wait()


def test_incomplete_success_snapshot_cannot_be_accepted(monkeypatch, tmp_path):
    def run(argv, **kwargs):
        os.write(kwargs["stdout"].fileno(), b"complete")
        return subprocess.CompletedProcess(argv, 0)

    monkeypatch.setattr(controller.subprocess, "run", run)
    monkeypatch.setattr(controller.os, "pread", lambda *args: b"")
    with pytest.raises(OSError, match="snapshot is incomplete"):
        controller._message_command(["fixture"], tmp_path)


@pytest.mark.parametrize("ends", [False, True])
def test_native_command_waits_for_input_echo_and_never_enters_after_terminal_end(monkeypatch, ends):
    case = controller.Scenario.__new__(controller.Scenario)
    case.remaining = lambda maximum: maximum
    writes = []
    frames = iter(
        [
            {"text": "partial /ex", "fields": ["1", "0"]},
            {"text": "❯\u00a0/exit", "fields": ["1", "1" if ends else "0"]},
        ]
    )
    case.keys = lambda *args: writes.append(args)
    case.wait_empty = lambda: None
    case.screen = lambda: next(frames)
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    if ends:
        with pytest.raises(RuntimeError, match="ended before"):
            case.native_command("/exit")
    else:
        case.native_command("/exit")
    assert writes == [("type-native-command", "-l", "/exit")] + (
        [] if ends else [("submit-native-command", "Enter")]
    )


@pytest.fixture
def positive_message(tmp_path, monkeypatch):
    owner = RuntimeOwner("original-agent", ProcessIdentity(101, 1), "original-runtime")
    native = NativeSession(
        "claude",
        "original-sid",
        tmp_path,
        {"tmux_socket": "/controlled/socket", "tmux_pane_id": "%0"},
        owner=owner,
    )
    identity = {"descriptor": {"agent_id": owner.agent_id}, "native": native, "alive": True}
    case = controller.Scenario.__new__(controller.Scenario)
    case.target, case.state = SimpleNamespace(path=tmp_path / "target"), {"cli": []}
    case.remaining = Mock(return_value=1)
    case.screen = Mock(return_value={"fields": ["1", "0"], "text": "controlled"})
    case.view = Mock(
        return_value=(native, SimpleNamespace(available=True, status="idle", safe_terminal=True))
    )
    monkeypatch.setattr(controller, "read_registration", lambda _: identity["descriptor"].copy())
    monkeypatch.setattr(
        controller, "registered_owner", lambda *_: (identity["native"].owner, identity["alive"])
    )
    monkeypatch.setattr(controller, "native_session", lambda *_: identity["native"])
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    calls, replies = [], []

    def cli(*args):
        calls.append(args)
        code, transport, reason, change = replies.pop(0)
        result = subprocess.CompletedProcess(
            [],
            code,
            "tmux accepted" if code == 0 else "",
            "" if code == 0 else f"deferred: {case.target.path} via {transport}: {reason}\n",
        )
        case.state["cli"].append(
            dict(argv=args, exit=code, stdout=result.stdout, stderr=result.stderr)
        )
        if change:
            change()
        if code:
            raise RuntimeError("actual common CLI result differs")
        return result

    case.cli = cli
    return SimpleNamespace(
        case=case, native=native, identity=identity, calls=calls, replies=replies
    )


@pytest.mark.parametrize(
    "reason", ["pane or input state changed", "safe foreground pane is unverified"]
)
def test_positive_definite_pre_paste_refusal_waits_then_accepts_once(positive_message, reason):
    fixture = positive_message
    fixture.replies.extend([(3, "tmux", reason, None), (0, None, None, None)])
    result = fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    assert result.returncode == 0 and fixture.calls == [("message", "PAYLOAD")] * 2
    assert fixture.case.view.call_count == fixture.case.screen.call_count == 2
    assert not fixture.replies


def test_positive_does_not_send_until_fresh_exact_idle(positive_message):
    fixture = positive_message
    fixture.replies.append((0, None, None, None))
    states = [(None, "unknown", False), (True, "busy", False), (True, "idle", True)]

    def view():
        assert fixture.calls == []
        available, status, safe = states.pop(0)
        return fixture.native, SimpleNamespace(
            available=available, status=status, safe_terminal=safe
        )

    fixture.case.view.side_effect = view
    assert fixture.case.message_when_ready(fixture.native, "PAYLOAD").returncode == 0
    assert fixture.calls == [("message", "PAYLOAD")] and not states


@pytest.mark.parametrize(
    "code,transport,reason",
    [
        (5, "tmux", "pane or input state changed"),
        (3, "native", "pane or input state changed"),
        (3, "tmux", "text pasted; submission unverified"),
        (3, "tmux", "pane or input state changed\nEXTRA"),
        (1, "tmux", "pane or input state changed"),
        (5, "tmux", "safe foreground pane is unverified"),
        (3, "native", "safe foreground pane is unverified"),
        (3, "tmux", "safe foreground pane is unverified\nEXTRA"),
        (3, "tmux", "unrecognized refusal"),
    ],
)
def test_other_outcome_never_retries_positive_message(positive_message, code, transport, reason):
    fixture = positive_message
    fixture.replies.append((code, transport, reason, None))
    with pytest.raises(RuntimeError):
        fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    assert fixture.calls == [("message", "PAYLOAD")]


@pytest.mark.parametrize(
    "field", ["descriptor", "owner", "sid", "pid", "runtime_context", "endpoint"]
)
@pytest.mark.parametrize("accepted", [False, True])
def test_runtime_change_after_attempt_never_adopts_or_retries(positive_message, field, accepted):
    fixture = positive_message

    def change():
        if field == "descriptor":
            fixture.identity["descriptor"]["changed"] = True
        elif field == "owner":
            fixture.identity["native"] = replace(
                fixture.native, owner=replace(fixture.native.owner, agent_id="changed")
            )
        elif field == "sid":
            fixture.identity["native"] = replace(fixture.native, session_id="changed")
        elif field == "pid":
            fixture.identity["native"] = replace(
                fixture.native, owner=replace(fixture.native.owner, process=ProcessIdentity(102, 2))
            )
        elif field == "runtime_context":
            fixture.identity["native"] = replace(fixture.native, runtime_context="another source")
        else:
            fixture.identity["native"] = replace(fixture.native, endpoints={"tmux_pane_id": "%1"})

    fixture.replies.append((0 if accepted else 3, "tmux", "pane or input state changed", change))
    with pytest.raises(AssertionError):
        fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    assert fixture.calls == [("message", "PAYLOAD")]


def test_stale_deferral_record_does_not_authorize_retry(positive_message):
    fixture = positive_message
    fixture.case.state["cli"].append(
        dict(
            argv=("message", "PAYLOAD"),
            exit=3,
            stdout="",
            stderr=f"deferred: {fixture.case.target.path} via tmux: pane or input state changed\n",
        )
    )
    fixture.case.cli = Mock(side_effect=RuntimeError("no newly captured CLI result"))
    with pytest.raises(RuntimeError):
        fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    assert fixture.case.cli.call_count == 1


def test_native_end_or_changed_owner_before_positive_attempt_sends_nothing(positive_message):
    fixture = positive_message
    fixture.case.screen.return_value["fields"][1] = "1"
    with pytest.raises(RuntimeError, match="ended"):
        fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    assert fixture.calls == []
    fixture.case.screen.return_value["fields"][1] = "0"
    fixture.identity["alive"] = False
    with pytest.raises(AssertionError):
        fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    assert fixture.calls == []


@pytest.mark.parametrize("refusal", ["initial", "before_paste", "after_paste"])
def test_actual_transport_preinput_wait_never_retries_uncertain(
    positive_message, transport, monkeypatch, refusal
):
    fixture = positive_message
    tmux, commands = transport
    original = tmux._run
    pane, socket = fixture.native.endpoints["tmux_pane_id"], fixture.native.endpoints["tmux_socket"]

    def run(sock, args, timeout, data=None, environment=None):
        raw = original(sock, args, timeout, data, environment)
        if args[0] == "display-message":
            return f"{pane}\t101\t0\t0\t0\t/dev/tty-test\t{socket}\n"
        return raw

    monkeypatch.setattr(tmux, "_run", run)
    calls, expected_inputs = [], []

    def cli(*args):
        calls.append(args)
        if len(calls) > 1:
            sequence = [state(), state(), state()]
        elif refusal == "initial":
            sequence = [None]
        elif refusal == "before_paste":
            sequence = [state(), ProbeResult(None, Activity.UNKNOWN, "controlled preinput")]
        else:
            sequence = [state(), state(), ProbeResult(None, Activity.UNKNOWN, "controlled pasted")]
        checks = iter(sequence)

        def verify(expected=None):
            expected_inputs.append(expected)
            return next(checks)

        delivered = tmux.send(fixture.native, args[1], 15, verify)
        code = {
            DeliveryStatus.ACCEPTED: 0,
            DeliveryStatus.DEFERRED: 3,
            DeliveryStatus.UNCERTAIN: 5,
        }[delivered.status]
        result = subprocess.CompletedProcess(
            [],
            code,
            "tmux accepted" if code == 0 else "",
            ""
            if code == 0
            else f"{delivered.status}: {fixture.case.target.path} via tmux: {delivered.reason}\n",
        )
        fixture.case.state["cli"].append(
            dict(argv=args, exit=code, stdout=result.stdout, stderr=result.stderr)
        )
        if code:
            raise RuntimeError("actual common CLI result differs")
        return result

    fixture.case.cli = cli
    if refusal == "after_paste":
        with pytest.raises(RuntimeError):
            fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    else:
        assert fixture.case.message_when_ready(fixture.native, "PAYLOAD").returncode == 0
    operations = [args[0] for _, args, _ in commands]
    assert len(calls) == (1 if refusal == "after_paste" else 2)
    assert operations.count("paste-buffer") == 1
    assert operations.count("send-keys") == (0 if refusal == "after_paste" else 1)
    assert (
        operations.count("load-buffer")
        == operations.count("delete-buffer")
        == (2 if refusal == "before_paste" else 1)
    )
    assert expected_inputs[-1] == "PAYLOAD"
    assert fixture.case.view.call_count == len(calls)


def test_first_safe_refusal_after_owner_change_never_retries(positive_message):
    fixture = positive_message

    def change():
        fixture.identity["native"] = replace(
            fixture.native, owner=replace(fixture.native.owner, agent_id="changed")
        )

    fixture.replies.append((3, "tmux", "safe foreground pane is unverified", change))
    with pytest.raises(AssertionError):
        fixture.case.message_when_ready(fixture.native, "PAYLOAD")
    assert fixture.calls == [("message", "PAYLOAD")]
