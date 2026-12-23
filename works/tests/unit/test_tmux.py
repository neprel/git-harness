"""Tmux commands are mocked; no user panes or native clients are contacted."""

import subprocess
from dataclasses import replace

import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.session import NativeSession
from git_harness.tmux import TmuxTransport

pytestmark = pytest.mark.unit


def state(expected_input=None):
    return ProbeResult(True, Activity.IDLE, "verified prompt", safe_terminal=True)


@pytest.fixture
def transport(workspace, monkeypatch):
    transport = TmuxTransport()
    calls = []

    def run(socket, args, timeout, data=None, environment=None):
        calls.append((socket, args, data))
        if args[0] == "display-message":
            if args[-1] == "#{socket_path}":
                return "/custom/socket\n"
            return "%7\t123\t0\t0\t0\t/dev/tty-test\t/custom/socket\n"
        if args[0] == "list-commands":
            return "paste-buffer (pasteb) [-dpr] [-s separator] [-b buffer-name] [-t target-pane]\n"
        return ""

    monkeypatch.setattr(transport, "_run", run)
    monkeypatch.setattr(transport, "_foreground", lambda *args: True)
    return transport, calls


def native(workspace):
    return NativeSession(
        "fake", "A", workspace.work, {"tmux_pane_id": "%7", "tmux_socket": "/custom/socket"}
    )


def test_multiline_literal_buffer_custom_socket_and_submission(workspace, transport):
    tmux, calls = transport
    message = "世界\n$(false); quoted ' text\n"
    result = tmux.send(native(workspace), message, 1, state)
    assert result.status == DeliveryStatus.ACCEPTED
    assert all(socket == "/custom/socket" for socket, _, _ in calls)
    load = next(call for call in calls if call[1][0] == "load-buffer")
    assert load[2] == "\x1b[200~" + message + "\x1b[201~"
    paste = next(call for call in calls if call[1][0] == "paste-buffer")
    assert "-p" not in paste[1] and "-r" in paste[1]
    assert [c[1][0] for c in calls].count("display-message") == 3
    assert calls[-2][1] == ["send-keys", "-t", "%7", "Enter"]
    assert calls[-1][1][0] == "delete-buffer"


def test_explicit_frame_still_verifies_original_input_before_enter(workspace, transport):
    tmux, calls = transport
    message = "ASCII\n世界\tend\n"
    expected = []

    def verify(value=None):
        expected.append(value)
        return state()

    assert tmux.send(native(workspace), message, 1, verify).status == DeliveryStatus.ACCEPTED
    assert expected == [None, None, message]
    operations = [args[0] for _, args, _ in calls]
    assert operations.index("paste-buffer") < operations.index("send-keys")
    load = next(data for _, args, data in calls if args[0] == "load-buffer")
    assert load.encode("utf8") == b"\x1b[200~" + message.encode("utf8") + b"\x1b[201~"


def test_extra_input_after_framed_paste_prevents_enter(workspace, transport, monkeypatch):
    tmux, calls = transport
    message = "世界\nsecond line"
    input_text = [""]
    original = tmux._run

    def run(socket, args, timeout, data=None, **kwargs):
        result = original(socket, args, timeout, data)
        if args[0] == "paste-buffer":
            input_text[0] = message + "unexpected"
        return result

    def verify(expected=None):
        return ProbeResult(
            True,
            Activity.IDLE,
            "exact input check",
            safe_terminal=input_text[0] == (expected or ""),
        )

    monkeypatch.setattr(tmux, "_run", run)
    assert tmux.send(native(workspace), message, 1, verify).status == DeliveryStatus.UNCERTAIN
    assert not any(args[0] == "send-keys" for _, args, _ in calls)
    assert calls[-1][1][0] == "delete-buffer"


@pytest.mark.parametrize(
    "bad",
    [
        ProbeResult(True, Activity.WAITING, "approval", safe_terminal=True),
        ProbeResult(True, Activity.IDLE, "no safe proof"),
        None,
    ],
)
def test_approval_or_unverified_prompt_never_loads(workspace, transport, bad):
    tmux, calls = transport
    assert (
        tmux.send(native(workspace), "hello", 1, lambda expected=None: bad).status
        == DeliveryStatus.DEFERRED
    )
    assert not calls


@pytest.mark.parametrize("text", ["escape\x1b[201~\n", "carriage\r", "delete\x7f"])
def test_terminal_controls_defer_without_input(workspace, transport, text):
    tmux, calls = transport
    assert tmux.send(native(workspace), text, 1, state).status == DeliveryStatus.DEFERRED
    assert not calls


@pytest.mark.parametrize(
    "change_at,expected", [(1, DeliveryStatus.DEFERRED), (2, DeliveryStatus.UNCERTAIN)]
)
def test_state_changes_no_enter(workspace, transport, change_at, expected):
    tmux, calls = transport
    states = iter([state()] * change_at + [ProbeResult(True, Activity.WAITING, "approval")])
    assert (
        tmux.send(native(workspace), "hello", 1, lambda expected=None: next(states)).status
        == expected
    )
    assert not any(c[1][0] == "send-keys" for c in calls)
    assert calls[-1][1][0] == "delete-buffer"


@pytest.mark.parametrize(
    "field,value",
    [(0, "%8"), (1, "bad"), (2, "1"), (3, "1"), (4, "1"), (6, "/another/socket")],
)
def test_reused_dead_unsafe_or_wrong_socket_pane(workspace, transport, monkeypatch, field, value):
    tmux, calls = transport
    fields = ["%7", "123", "0", "0", "0", "/dev/tty-test", "/custom/socket"]
    fields[field] = value
    monkeypatch.setattr(tmux, "_run", lambda *a, **k: "\t".join(fields))
    assert tmux.send(native(workspace), "hello", 1, state).status == DeliveryStatus.DEFERRED


@pytest.mark.parametrize(
    "operation,expected",
    [
        ("load-buffer", DeliveryStatus.UNAVAILABLE),
        ("paste-buffer", DeliveryStatus.UNCERTAIN),
        ("send-keys", DeliveryStatus.UNCERTAIN),
    ],
)
def test_failure_or_timeout_never_retries(workspace, transport, monkeypatch, operation, expected):
    tmux, calls = transport
    original = tmux._run

    def fail(socket, args, timeout, data=None, **kwargs):
        if args[0] == operation:
            calls.append((socket, args, data))
            raise subprocess.TimeoutExpired("tmux", 1)
        return original(socket, args, timeout, data)

    monkeypatch.setattr(tmux, "_run", fail)
    assert tmux.send(native(workspace), "hello", 1, state).status == expected
    assert sum(c[1][0] == operation for c in calls) == 1
    assert calls[-1][1][0] == "delete-buffer"


def test_discovery_uses_actual_server_socket(transport):
    tmux, calls = transport
    assert tmux.discover({}, 1) == {}
    assert tmux.discover({"TMUX_PANE": "%7"}, 1) == {
        "tmux_pane_id": "%7",
        "tmux_socket": "/custom/socket",
    }
    assert calls[-1][1][-1] == "#{socket_path}"


def test_foreground_requires_owner_ancestry_tty_and_group(workspace, monkeypatch):
    from git_harness import tmux as module
    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner

    session = replace(
        native(workspace), owner=RuntimeOwner("agent", ProcessIdentity(77, 100), "run")
    )

    class Process:
        pid = 77

        def create_time(self):
            return 100

        def parents(self):
            return [type("Parent", (), {"pid": 123})()]

        def terminal(self):
            return "/dev/tty-test"

    # Other POSIX systems retain the legacy ioctl branch. Linux/Darwin kernel
    # readers and their full foreground guards have dedicated controls.
    monkeypatch.setattr(module.sys, "platform", "freebsd")
    monkeypatch.setattr(module, "process_alive", lambda identity: True)
    monkeypatch.setattr(module.psutil, "Process", lambda pid: Process())
    monkeypatch.setattr(module.os, "open", lambda *args: 42)
    closed = []
    monkeypatch.setattr(module.os, "close", closed.append)
    monkeypatch.setattr(module.os, "tcgetpgrp", lambda fd: 7)
    monkeypatch.setattr(module.os, "getpgid", lambda pid: 7)
    tmux = TmuxTransport()
    assert tmux._foreground(session, 123, "/dev/tty-test")
    assert closed == [42]
    assert not tmux._foreground(session, 999, "/dev/tty-test")
    assert not tmux._foreground(session, 123, "/dev/wrong")
    monkeypatch.setattr(module.os, "getpgid", lambda pid: 8)
    assert not tmux._foreground(session, 123, "/dev/tty-test")
    assert not tmux._foreground(replace(session, owner=None), 123, "/dev/tty-test")


def test_real_subprocess_wrapper_passes_stdin_and_arguments_without_shell(workspace):
    workspace.executable(
        "tmux", "import sys,json; print(json.dumps({'args':sys.argv[1:], 'text':sys.stdin.read()}))"
    )
    import json

    literal = "世界\n$(false); quoted ' text"
    output = TmuxTransport()._run(
        "/custom/socket", ["load-buffer", "-b", "private", "-"], None, literal
    )
    assert json.loads(output) == {
        "args": ["-u", "-N", "-S", "/custom/socket", "load-buffer", "-b", "private", "-"],
        "text": literal,
    }


def test_current_pane_discovery_requires_live_native_association(workspace, transport, monkeypatch):
    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner

    tmux, calls = transport
    assert tmux.discover_current(native(workspace), {"TMUX_PANE": "%7"}, 1) == {}
    assert not calls
    current = replace(native(workspace), owner=RuntimeOwner("a", ProcessIdentity(1, 1), "runtime"))
    assert tmux.discover_current(current, {"TMUX_PANE": "%7"}, 1)["tmux_socket"] == "/custom/socket"
    monkeypatch.setattr(tmux, "_foreground", lambda *args: False)
    assert tmux.discover_current(current, {"TMUX_PANE": "%7"}, 1) == {}


@pytest.mark.parametrize("flags,expected", [("dpr", ["-r"]), ("dprS", ["-r", "-S"])])
def test_paste_preserves_frame_with_supported_flags(
    workspace, transport, monkeypatch, flags, expected
):
    tmux, calls = transport
    original = tmux._run

    def run(socket, args, timeout, data=None, **kwargs):
        if args[0] == "list-commands":
            calls.append((socket, args, data))
            return (
                f"paste-buffer (pasteb) [-{flags}] "
                "[-s separator] [-b buffer-name] [-t target-pane]\n"
            )
        return original(socket, args, timeout, data)

    monkeypatch.setattr(tmux, "_run", run)
    assert (
        tmux.send(native(workspace), "世界\nsecond line", 1, state).status
        == DeliveryStatus.ACCEPTED
    )
    operations = [args[0] for _, args, _ in calls]
    assert operations.index("list-commands") < operations.index("load-buffer")
    assert operations.index("paste-buffer") < operations.index("send-keys")
    paste = next(args for _, args, _ in calls if args[0] == "paste-buffer")
    assert paste[1 : 1 + len(expected)] == expected
    assert "-p" not in paste


@pytest.mark.parametrize(
    "syntax",
    ["", "paste-buffer (pasteb) [-dpS]\n", "unknown\n", "paste-buffer (pasteb) [-dprS]\nextra\n"],
)
def test_unknown_paste_syntax_prevents_input(workspace, transport, monkeypatch, syntax):
    tmux, calls = transport
    original = tmux._run

    def run(socket, args, timeout, data=None, **kwargs):
        if args[0] == "list-commands":
            calls.append((socket, args, data))
            return syntax
        return original(socket, args, timeout, data)

    monkeypatch.setattr(tmux, "_run", run)
    assert tmux.send(native(workspace), "text", 1, state).status == DeliveryStatus.UNAVAILABLE
    assert not any(args[0] in {"load-buffer", "paste-buffer", "send-keys"} for _, args, _ in calls)
