"""Owning Python controls only: no actual socket, Native or profile operation."""

import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "inbox_probe", Path(__file__).with_name("claude_inbox_control.py")
)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


@pytest.mark.parametrize("payload", [probe.PROBE, "世界🙂\nline2\r\n/compact; literal"])
def test_one_candidate_line_preserves_literal_text_and_adds_no_identity(monkeypatch, payload):
    monkeypatch.setattr(probe, "PROBE", payload)
    raw = probe.candidate()
    assert raw.count(b"\n") == 1
    assert json.loads(raw) == {"type": "user", "message": {"role": "user", "content": payload}}


def test_hook_capture_contains_only_selected_address_fields(tmp_path):
    output = tmp_path / "address.json"
    body = json.dumps(
        {"session_id": "synthetic", "cwd": "/work", "transcript_path": "PRIVATE"}
    ).encode()
    env = {
        "CLAUDE_CODE_MESSAGING_SOCKET": "/private/native.sock",
        "CLAUDE_CODE_MESSAGING_TOKEN": "SECRET",
    }
    probe.hook_capture(output, body, env)
    value = json.loads(output.read_text())
    assert value == {"session_id": "synthetic", "cwd": "/work", "socket": "/private/native.sock"}
    assert "SECRET" not in output.read_text() and "PRIVATE" not in output.read_text()
    assert output.stat().st_mode & 0o777 == 0o600
    with pytest.raises(FileExistsError):
        probe.hook_capture(output, body, env)
    assert json.loads(output.read_text()) == value
    with pytest.raises(ValueError):
        probe.hook_capture(tmp_path / "oversize", b" " * 65537, env)


@pytest.mark.parametrize("change", ["sid", "cwd", "token", "relative", "nul"])
def test_capture_from_another_scope_or_extra_token_refuses(change):
    value = {"session_id": "selected", "cwd": "/work", "socket": "/native.sock"}
    if change == "sid":
        value["session_id"] = "other"
    elif change == "cwd":
        value["cwd"] = "/other"
    elif change == "token":
        value["token"] = "never-capture"
    elif change == "relative":
        value["socket"] = "native.sock"
    else:
        value["socket"] += "\0"
    with pytest.raises(ValueError):
        probe.selected_capture(value, "selected", Path("/work"))


@pytest.mark.parametrize("mode", ["eof", "raw", "timeout", "overbound", "partial", "guard"])
def test_socket_observation_retains_before_interpretation_and_never_retries(tmp_path, mode):
    calls = []
    primary = OSError("synthetic partial write")

    class Client:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            calls.append("close")

        def settimeout(self, value):
            calls.append("timeout")

        def connect(self, address):
            calls.append("connect")

        def sendall(self, raw):
            assert raw == probe.candidate()
            calls.append("write")
            if mode == "partial":
                raise primary

        def shutdown(self, direction):
            calls.append("half-close")

        def recv(self, maximum):
            calls.append("read")
            if mode == "timeout":
                raise TimeoutError
            if mode == "overbound":
                return b"x" * maximum
            if mode == "raw" and calls.count("read") == 1:
                return b'{"unknown":"not an ack"}\n'
            return b""

    def guard():
        calls.append("guard")
        if mode == "guard" and calls.count("guard") == 2:
            raise primary

    def operation():
        return probe.one_submission("/synthetic.sock", guard, tmp_path, lambda *args: Client())

    if mode in {"partial", "guard"}:
        with pytest.raises(OSError) as caught:
            operation()
        assert caught.value is primary
    else:
        facts = operation()
        assert facts["write_complete"] is True
        assert facts["response_end"] == ("eof" if mode == "raw" else mode)
        assert not any(key in facts for key in ("accepted", "delivered", "receipt"))
    facts = json.loads((tmp_path / "socket-result.private.json").read_text())
    assert calls.count("connect") == 1 and calls.count("write") == (0 if mode == "guard" else 1)
    assert facts["attempted"] is (mode != "guard")
    assert facts["write_complete"] is (mode not in {"partial", "guard"})
    assert (tmp_path / "socket-response.private.bin").stat().st_mode & 0o777 == 0o600


def test_capture_error_cannot_replace_partial_write(tmp_path, monkeypatch):
    original = OSError("synthetic original")

    class Client:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def settimeout(self, value):
            pass

        def connect(self, address):
            pass

        def sendall(self, raw):
            raise original

    monkeypatch.setattr(
        probe, "private_json", lambda *args: (_ for _ in ()).throw(ValueError("observer"))
    )
    with pytest.raises(OSError) as caught:
        probe.one_submission("/synthetic.sock", lambda: None, tmp_path, lambda *args: Client())
    assert caught.value is original


def test_flags_off_precondition_restored_after_channels_mock_setup():
    environment = {
        "ANTHROPIC_MODEL": "fixed",
        "DISABLE_TELEMETRY": "1",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    }
    for key in ("DISABLE_TELEMETRY", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"):
        environment.pop(key)
    probe.flags_off(environment)
    assert environment == {
        "ANTHROPIC_MODEL": "fixed",
        "DISABLE_TELEMETRY": "1",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    }


@pytest.mark.parametrize("change", ["none", "model", "payload", "role", "context", "order"])
def test_strict_fixed_request_rejects_unknown_context(change):
    wire_path = Path(__file__).parents[2] / "works/tests/native/claude/wire.json"
    wire = json.loads(wire_path.read_text())
    context = [
        {"type": "text", "text": wire["main_context_prefixes"][i] + "\n</system-reminder>"}
        for i in (6, 7)
    ]
    request = {
        "model": wire["model"],
        "messages": [
            {"role": "user", "content": [*context, {"type": "text", "text": probe.PROBE}]}
        ],
    }
    if change == "model":
        request["model"] = "other"
    elif change == "payload":
        request["messages"][0]["content"][-1]["text"] = "other"
    elif change == "role":
        request["messages"][0]["role"] = "assistant"
    elif change == "context":
        context[0]["text"] = "unknown"
    elif change == "order":
        request["messages"][0]["content"][:2] = context[::-1]
    if change == "none":
        assert probe.classify(request, wire) == "main"
    else:
        with pytest.raises(ValueError):
            probe.classify(request, wire)
