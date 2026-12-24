"""Only positive MESSAGE gets case remainder/root file capture; no Native."""

import os
import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from tests.native.claude import controller, import_controller


@pytest.mark.parametrize("kind", [controller.Scenario, import_controller.ImportedScenario])
@pytest.mark.parametrize(
    "command,expected,limit,spooled",
    [
        ("message", 0, 75, True),
        ("message", 3, 20, True),
        ("message", None, 8, True),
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
            return subprocess.CompletedProcess(argv, expected or 0)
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
        "claude", "original-sid", tmp_path, {"url": "http://127.0.0.1/owned"}, owner=owner
    )
    identity = {"descriptor": {"agent_id": owner.agent_id}, "native": native, "alive": True}
    case = controller.Scenario.__new__(controller.Scenario)
    case.target, case.state = SimpleNamespace(path=tmp_path / "target"), {"cli": []}
    case.view = Mock(return_value=(native, SimpleNamespace(available=True, status="idle")))

    def wait(predicate):
        for _ in range(5):
            if predicate({}):
                return
        raise RuntimeError("controlled observation ended")

    case.wait_screen = wait
    case.cli = Mock(
        return_value=subprocess.CompletedProcess(
            [], 5, "", "Delivery not confirmed. Check the conversation before retrying.\n"
        )
    )
    monkeypatch.setattr(controller, "read_registration", lambda _: identity["descriptor"].copy())
    monkeypatch.setattr(
        controller, "registered_owner", lambda *_: (identity["native"].owner, identity["alive"])
    )
    monkeypatch.setattr(controller, "native_session", lambda *_: identity["native"])
    return SimpleNamespace(case=case, native=native, identity=identity)


def test_native_notification_once_and_uncertainty_is_not_an_ack(positive_message):
    f = positive_message
    result = f.case.message_when_ready(f.native, "PAYLOAD")
    assert result.returncode == 5
    f.case.cli.assert_called_once_with("message", "PAYLOAD", expected=5)


def test_waits_for_current_native_idle_not_terminal_readiness(positive_message):
    f = positive_message
    f.case.view.side_effect = [
        (f.native, SimpleNamespace(available=a, status=s))
        for a, s in [(None, "unknown"), (True, "busy"), (True, "idle")]
    ]
    assert f.case.message_when_ready(f.native, "PAYLOAD").returncode == 5
    assert f.case.view.call_count == 3
    f.case.cli.assert_called_once()


@pytest.mark.parametrize("change", ["missing_url", "offline", "unknown", "busy"])
def test_unavailable_native_never_attempts_notification(positive_message, change):
    f = positive_message
    if change == "missing_url":
        f.native = replace(f.native, endpoints={})
        f.identity["native"] = f.native
    f.case.view.return_value = (
        f.native,
        SimpleNamespace(
            available=True if change in {"busy", "missing_url"} else None,
            status="busy" if change == "busy" else "idle",
        ),
    )
    with pytest.raises(RuntimeError, match="controlled observation"):
        f.case.message_when_ready(f.native, "PAYLOAD")
    f.case.cli.assert_not_called()


@pytest.mark.parametrize(
    "field", ["descriptor", "owner", "sid", "pid", "runtime_context", "endpoint"]
)
@pytest.mark.parametrize("when", ["before", "after"])
def test_changed_runtime_never_adopted_or_retried(positive_message, field, when):
    f = positive_message

    def change():
        if field == "descriptor":
            f.identity["descriptor"]["changed"] = True
        elif field == "owner":
            f.identity["native"] = replace(
                f.native, owner=replace(f.native.owner, runtime_id="successor")
            )
        elif field == "sid":
            f.identity["native"] = replace(f.native, session_id="successor")
        elif field == "pid":
            f.identity["native"] = replace(
                f.native, owner=replace(f.native.owner, process=ProcessIdentity(102, 2))
            )
        elif field == "runtime_context":
            f.identity["native"] = replace(f.native, runtime_context="other")
        else:
            f.identity["native"] = replace(f.native, endpoints={"url": "http://127.0.0.1/other"})

    if when == "before":
        f.case.wait_screen = lambda predicate: (change(), predicate({}))
    else:

        def cli(*args, **kwargs):
            change()
            return subprocess.CompletedProcess(
                [], 5, "", "Delivery not confirmed. Check the conversation before retrying.\n"
            )

        f.case.cli.side_effect = cli
    with pytest.raises(AssertionError):
        f.case.message_when_ready(f.native, "PAYLOAD")
    assert f.case.cli.call_count == (when == "after")


def test_notification_error_is_never_retried(positive_message):
    f = positive_message
    error = RuntimeError("actual native CLI failure")
    f.case.cli.side_effect = error
    with pytest.raises(RuntimeError) as caught:
        f.case.message_when_ready(f.native, "PAYLOAD")
    assert caught.value is error
    f.case.cli.assert_called_once()


@pytest.mark.parametrize("stdout,stderr", [("Message sent.\n", ""), ("", "unexpected detail")])
def test_wrong_native_result_text_is_not_success(positive_message, stdout, stderr):
    f = positive_message
    f.case.cli.return_value = subprocess.CompletedProcess([], 5, stdout, stderr)
    with pytest.raises(AssertionError):
        f.case.message_when_ready(f.native, "PAYLOAD")
    f.case.cli.assert_called_once()
