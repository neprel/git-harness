"""Messages use disposable registrations and a synthetic adapter, no inference."""

import io
import json
import sys
from dataclasses import replace

import psutil
import pytest

from git_harness.cli import main
from git_harness.delivery import DeliveryResult, DeliveryStatus, deliver, message_payload
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Activity,
    Capability,
    DiscoverResult,
    ProbeResult,
    Unsupported,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register

pytestmark = pytest.mark.integration


@pytest.fixture
def recipient(workspace, fake_harness, monkeypatch):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    target = Target(workspace.work / "recipient/agent.json", workspace.work)
    data = register(
        target,
        NativeSession(
            "fake",
            "A",
            workspace.work,
            owner=owner,
            endpoints={"tmux_pane_id": "%7", "tmux_socket": "/private/tmux"},
        ),
        fake_harness,
        1,
    )
    captured = NativeSession(
        "fake",
        "A",
        workspace.work,
        endpoints={"tmux_pane_id": "%7", "tmux_socket": "/private/tmux"},
        owner=replace(owner, agent_id=data["agent_id"]),
    )
    monkeypatch.setattr(
        fake_harness,
        "discover",
        lambda request: DiscoverResult(captured, ("caller Native capture",)),
    )
    monkeypatch.setitem(HARNESSES, "fake", fake_harness)
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    return target


def test_unicode_multiline_stdin_sender_and_reply_from_different_cwd(
    workspace, recipient, fake_harness, monkeypatch, capsys
):
    sender = workspace.work / "sender/.harness/agent.json"
    sender.parent.mkdir(parents=True)
    sender.write_text(
        json.dumps(
            {"agent_id": "offline", "harness": "codex", "codex": {"session_id": "offline-B"}}
        )
    )
    text = "世界\nquotes ' ; $(false)\n"
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))
    assert main(["message", "--target", str(recipient.path), "--from", "sender"]) == 0
    payload = json.loads(fake_harness.sent[-1])
    assert payload == {"from": str(sender), "message": text}
    assert text not in capsys.readouterr().out
    elsewhere = workspace.work / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    # The envelope's absolute target routes the reply even from a different cwd.
    # The saved sender is offline/unowned, so delivery must refuse to contact it.
    assert main(["message", "--target", payload["from"], "reply"]) == 5
    assert len(fake_harness.sent) == 1


def test_no_sender_preserves_exact_text(recipient, fake_harness, capsys):
    text = "héllo\n世界\n"
    assert main(["message", "--target", str(recipient.path), text]) == 0
    assert fake_harness.sent == [text]
    output = capsys.readouterr().out
    assert output == "Message sent.\n" and text not in output


def test_invalid_sender_and_ambiguous_input_prevent_send(recipient, fake_harness, monkeypatch):
    assert main(["message", "--target", str(recipient.path), "--from", "missing", "hello"]) == 2
    monkeypatch.setattr(sys, "stdin", io.StringIO("piped"))
    assert main(["message", "--target", str(recipient.path), "argument"]) == 2
    monkeypatch.setattr(sys, "stdin", io.StringIO(" \n"))
    assert main(["message", "--target", str(recipient.path)]) == 2
    assert fake_harness.sent == []


@pytest.mark.parametrize("status", list(DeliveryStatus))
def test_native_result_routing_no_duplicate(recipient, fake_harness, monkeypatch, status):
    sent = []
    monkeypatch.setattr(fake_harness, "send", lambda r: DeliveryResult(status, "test", "native"))

    class Fallback:
        def send(self, native, payload, timeout, verify):
            sent.append(payload)
            return DeliveryResult(DeliveryStatus.ACCEPTED, "test", "tmux")

    result = deliver(recipient, "literal", HARNESSES, 1, fallback=Fallback())
    assert sent == []
    assert result.status == status


@pytest.mark.parametrize(
    "probe",
    [
        ProbeResult(False, Activity.OFFLINE, "off"),
        ProbeResult(None, Activity.UNKNOWN, "unknown"),
        ProbeResult(True, Activity.WAITING, "approval"),
        ProbeResult(True, Activity.BUSY, "busy"),
        Unsupported(Capability.PROBE, "not verified"),
    ],
)
def test_inactive_unknown_or_unsafe_never_send(recipient, fake_harness, monkeypatch, probe):
    monkeypatch.setattr(fake_harness, "probe", lambda r: probe)
    result = deliver(recipient, "hello", HARNESSES, 1)
    assert result.status in {
        DeliveryStatus.UNAVAILABLE,
        DeliveryStatus.UNCERTAIN,
        DeliveryStatus.DEFERRED,
    }
    assert not fake_harness.sent


def test_busy_safe_native_queue_is_allowed(recipient, fake_harness, monkeypatch):
    monkeypatch.setattr(
        fake_harness, "probe", lambda r: ProbeResult(True, Activity.BUSY, "queue", True)
    )
    assert deliver(recipient, "hello", HARNESSES, 1).status == DeliveryStatus.ACCEPTED


def test_native_timeout_is_uncertain_never_fallback(recipient, fake_harness, monkeypatch):
    import subprocess

    def timeout(request):
        raise subprocess.TimeoutExpired("fake", 1)

    monkeypatch.setattr(fake_harness, "send", timeout)
    assert deliver(recipient, "hello", HARNESSES, 1).status == DeliveryStatus.UNCERTAIN


def test_owner_change_and_dead_owner_refuse(recipient, fake_harness, monkeypatch):
    from git_harness import session

    owner = session.current_session(recipient, HARNESSES, 1).owner
    result = deliver(
        recipient, "hello", HARNESSES, 1, expected_owner=replace(owner, agent_id="old")
    )
    assert result.status == DeliveryStatus.UNAVAILABLE
    monkeypatch.setattr(session, "process_alive", lambda identity: False)
    assert deliver(recipient, "hello", HARNESSES, 1).status == DeliveryStatus.UNCERTAIN
    assert fake_harness.sent == []


def test_sender_payload_does_not_require_liveness(recipient):
    payload = message_payload("hello", recipient)
    assert set(json.loads(payload)) == {"from", "message"}


def test_envelope_is_identical_for_native_and_tmux(recipient, fake_harness, monkeypatch):
    payload = message_payload("世界\noriginal\n", recipient)
    assert deliver(recipient, payload, HARNESSES, 1).status == DeliveryStatus.ACCEPTED
    monkeypatch.setattr(
        fake_harness, "send", lambda r: Unsupported(Capability.SEND, "not delivered")
    )
    monkeypatch.setattr(
        fake_harness,
        "capabilities",
        replace(
            fake_harness.capabilities,
            supported=fake_harness.capabilities.supported - {Capability.SEND},
        ),
    )
    seen = []

    class Fallback:
        def send(self, native, text, timeout, verify):
            seen.append(text)
            return DeliveryResult(DeliveryStatus.ACCEPTED, "mock admission", "tmux")

    assert (
        deliver(recipient, payload, HARNESSES, 1, fallback=Fallback()).status
        == DeliveryStatus.ACCEPTED
    )
    assert seen == fake_harness.sent == [payload]


def test_successful_reply_uses_absolute_from_in_other_directory(
    workspace, recipient, fake_harness, monkeypatch
):
    second = Target(workspace.work / "second/agent.json", workspace.work)
    from git_harness.session import current_session

    second_native = replace(current_session(recipient, HARNESSES, 1), session_id="B")
    register(second, second_native, fake_harness, 1)
    monkeypatch.setattr(
        fake_harness,
        "discover",
        lambda request: DiscoverResult(second_native, ("second caller capture",)),
    )
    envelope = json.loads(message_payload("hello", second))
    monkeypatch.chdir(workspace.environment["HOME"])
    assert main(["message", "--target", envelope["from"], "reply text"]) == 0
    assert fake_harness.sent == ["reply text"]


@pytest.mark.parametrize("transition", ["clean", "malformed", "unrelated-input", "approval"])
def test_stateful_tmux_prompt_verifies_expected_pasted_input(
    recipient, fake_harness, monkeypatch, transition
):
    from git_harness.tmux import TmuxTransport

    prompt = {"text": "", "approval": False}
    expected_inputs = []
    operations = []
    payload = "世界\nknown pasted text\n"
    buffer = []

    def probe(request):
        expected_inputs.append(request.expected_input)
        status = Activity.WAITING if prompt["approval"] else Activity.IDLE
        return ProbeResult(
            True,
            status,
            "stateful fake prompt",
            safe_terminal=(
                not prompt["approval"] and prompt["text"] == (request.expected_input or "")
            ),
        )

    def run(self, socket, arguments, timeout, data=None):
        operation = arguments[0]
        operations.append(operation)
        if operation == "list-commands":
            return (
                "paste-buffer (pasteb) [-dprS] [-s separator] [-b buffer-name] [-t target-pane]\n"
            )
        if operation == "load-buffer":
            buffer.append(data)
        elif operation == "paste-buffer":
            assert "-r" in arguments and "-p" not in arguments
            assert buffer[-1].startswith("\x1b[200~") and buffer[-1].endswith("\x1b[201~")
            # The synthetic receiving composer consumes the framing protocol;
            # its editable input contains the original message only.
            prompt["text"] = buffer[-1][6:-6]
            if transition == "malformed":
                recipient.path.write_text("{")
            elif transition == "unrelated-input":
                prompt["text"] += "unrelated text"
            elif transition == "approval":
                prompt["approval"] = True
        return ""

    monkeypatch.setattr(fake_harness, "probe", probe)
    monkeypatch.setattr(
        fake_harness,
        "capabilities",
        replace(
            fake_harness.capabilities,
            supported=fake_harness.capabilities.supported - {Capability.SEND},
        ),
    )
    monkeypatch.setattr(
        fake_harness, "send", lambda r: Unsupported(Capability.SEND, "definite non-delivery")
    )
    monkeypatch.setattr(TmuxTransport, "_pane", lambda *args: ("%7", "/private/tmux"))
    monkeypatch.setattr(TmuxTransport, "_run", run)
    result = deliver(recipient, payload, HARNESSES, 1)
    if transition == "clean":
        assert result.status == DeliveryStatus.ACCEPTED
        assert operations.count("send-keys") == 1
    else:
        assert result.status == DeliveryStatus.UNCERTAIN
        assert "send-keys" not in operations
    assert operations.count("paste-buffer") == 1 and operations[-1] == "delete-buffer"
    if transition != "malformed":
        assert expected_inputs == [None, None, None, payload]
    assert prompt["text"].startswith(payload)


def test_config_error_before_paste_remains_invalid(recipient, fake_harness, monkeypatch):
    from git_harness.errors import GitHarnessError
    from git_harness.tmux import TmuxTransport

    operations = []
    monkeypatch.setattr(
        fake_harness,
        "capabilities",
        replace(
            fake_harness.capabilities,
            supported=fake_harness.capabilities.supported - {Capability.SEND},
        ),
    )
    monkeypatch.setattr(
        fake_harness,
        "probe",
        lambda r: ProbeResult(True, Activity.IDLE, "safe", safe_terminal=True),
    )
    monkeypatch.setattr(
        fake_harness, "send", lambda r: Unsupported(Capability.SEND, "definite non-delivery")
    )
    monkeypatch.setattr(TmuxTransport, "_pane", lambda *args: ("%7", "/private/tmux"))

    def run(self, socket, arguments, timeout, data=None):
        operations.append(arguments[0])
        if arguments[0] == "list-commands":
            return (
                "paste-buffer (pasteb) [-dprS] [-s separator] [-b buffer-name] [-t target-pane]\n"
            )
        if arguments[0] == "load-buffer":
            recipient.path.write_text("{")
        return ""

    monkeypatch.setattr(TmuxTransport, "_run", run)
    with pytest.raises(GitHarnessError) as error:
        deliver(recipient, "hello", HARNESSES, 1)
    assert error.value.exit_code == 2
    assert operations == ["list-commands", "load-buffer", "delete-buffer"]


def test_native_capability_refusal_cannot_enable_fallback(recipient, fake_harness, monkeypatch):
    monkeypatch.setattr(fake_harness, "send", lambda r: Unsupported(Capability.SEND, "denied"))
    fallback = type("NoTerminal", (), {"send": lambda *a: pytest.fail("terminal fallback")})()
    result = deliver(recipient, "literal", HARNESSES, 1, fallback=fallback)
    assert result.status is DeliveryStatus.UNSUPPORTED and result.reason == "denied"


def test_no_send_adapter_skips_native_mutator(recipient, fake_harness, monkeypatch):
    monkeypatch.setattr(
        fake_harness,
        "capabilities",
        replace(
            fake_harness.capabilities,
            supported=fake_harness.capabilities.supported - {Capability.SEND},
        ),
    )
    monkeypatch.setattr(fake_harness, "send", lambda r: pytest.fail("undeclared native mutator"))
    calls = []
    fallback = type(
        "Terminal",
        (),
        {
            "send": lambda *a: (
                calls.append(a[2]),
                DeliveryResult(DeliveryStatus.ACCEPTED, "submitted", "tmux"),
            )[1]
        },
    )()
    assert (
        deliver(recipient, "literal", HARNESSES, 1, fallback=fallback).status
        is DeliveryStatus.ACCEPTED
    )
    assert calls == ["literal"]


def test_all_builtins_declare_native_send():
    for name in ("codex", "claude", "opencode", "pi", "antigravity"):
        assert Capability.SEND in HARNESSES[name].capabilities.supported


@pytest.mark.parametrize("mode", [[], ["--quiet"], ["--verbose"]])
@pytest.mark.parametrize("status", list(DeliveryStatus))
def test_common_delivery_output_streams_and_safe_details(
    recipient, fake_harness, monkeypatch, capsys, status, mode
):
    from git_harness.delivery import delivery_exit

    detail = "synthetic adapter protocol at /private/synthetic/registration"
    payload = "PRIVATE_SYNTHETIC_MESSAGE"
    monkeypatch.setattr(fake_harness, "send", lambda r: DeliveryResult(status, detail, "native"))
    assert main(["message", "--target", str(recipient.path), *mode, payload]) == delivery_exit(
        status
    )
    captured = capsys.readouterr()
    stream = captured.out if status is DeliveryStatus.ACCEPTED else captured.err
    assert not (captured.err if status is DeliveryStatus.ACCEPTED else captured.out)
    assert payload not in captured.out + captured.err
    if status is DeliveryStatus.ACCEPTED and mode == ["--quiet"]:
        assert stream == ""
    elif status is DeliveryStatus.ACCEPTED:
        assert stream.startswith("Message sent.\n")
    elif status is DeliveryStatus.UNCERTAIN:
        assert stream.startswith(
            "Delivery not confirmed. Check the conversation before retrying.\n"
        )
    else:
        assert stream.startswith("Message not sent:")
    if mode == ["--verbose"]:
        assert detail in stream and str(recipient.path) in stream and "native" in stream
    else:
        assert detail not in stream and str(recipient.path) not in stream


def test_busy_offline_and_missing_agent_have_distinct_actions(
    recipient, fake_harness, monkeypatch, capsys
):
    monkeypatch.setattr(
        fake_harness, "probe", lambda r: ProbeResult(True, Activity.BUSY, "diagnosis")
    )
    assert main(["message", "--target", str(recipient.path), "text", "--quiet"]) == 3
    assert "busy" in capsys.readouterr().err
    monkeypatch.setattr(
        fake_harness, "probe", lambda r: ProbeResult(False, Activity.OFFLINE, "diagnosis")
    )
    assert main(["message", "--target", str(recipient.path), "text"]) == 3
    assert "offline" in capsys.readouterr().err
    recipient.path.unlink()
    assert main(["message", "--target", str(recipient.path), "text"]) == 2
    assert capsys.readouterr().err == "Agent not found. Start it in the target directory.\n"
    assert fake_harness.sent == []


def test_check_human_readiness_is_short_and_json_keeps_diagnostics(
    recipient, fake_harness, monkeypatch, capsys
):
    monkeypatch.setattr(
        fake_harness, "probe", lambda r: ProbeResult(True, Activity.BUSY, "bounded diagnosis")
    )
    assert main(["check", "--target", str(recipient.path)]) == 0
    output = capsys.readouterr().out
    assert "busy" in output and "Finish or interrupt" in output
    assert str(recipient.path) not in output and "bounded diagnosis" not in output
    assert main(["check", "--target", str(recipient.path), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["target"] == str(recipient.path) and report["reason"] == "bounded diagnosis"
    assert report["harness"] == "fake" and report["session_id"] == "A"
    monkeypatch.setattr(
        fake_harness, "probe", lambda r: ProbeResult(None, Activity.UNKNOWN, "unverified")
    )
    assert main(["check", "--target", str(recipient.path), "--quiet"]) == 5
    output = capsys.readouterr()
    assert not output.out and "unknown" in output.err and "running and connected" in output.err
