"""MCP standby and explicit opt-in without a native client or delivery authority."""

import io
import json
import subprocess
import sys

import pytest

from git_harness.harnesses.claude import channel_binding, channel_wire


def initialize(protocol):
    protocol.receive(
        channel_wire.frame(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": channel_wire.VERSION,
                    "capabilities": {},
                    "clientInfo": {"name": "fixture", "version": "0"},
                },
            }
        ),
        1,
    )
    protocol.receive(
        channel_wire.frame({"jsonrpc": "2.0", "method": "notifications/initialized"}), 1
    )


def test_default_mcp_is_inert_with_successful_standard_discovery():
    output = io.BytesIO()
    protocol = channel_wire.Wire(lambda raw, timeout: output.write(raw))
    initialize(protocol)
    methods = {
        "tools/list": "tools",
        "resources/list": "resources",
        "resources/templates/list": "resourceTemplates",
        "prompts/list": "prompts",
    }
    for index, method in enumerate(methods, 2):
        protocol.receive(channel_wire.frame({"jsonrpc": "2.0", "id": index, "method": method}), 1)
    replies = [json.loads(line) for line in output.getvalue().splitlines()]
    assert "experimental" not in replies[0]["result"]["capabilities"]
    assert [reply["result"] for reply in replies[1:]] == [{key: []} for key in methods.values()]
    with pytest.raises(ValueError):
        protocol.channel("no opt-in", 1)
    assert len(output.getvalue().splitlines()) == len(replies)


@pytest.mark.parametrize("leading", [["--model", "model-choice"], ["--model=model-choice"]])
def test_known_leading_model_option_preserves_explicit_channel_selection(leading):
    assert channel_binding.opted_in(
        ["claude", *leading, channel_binding.DEVELOPMENT_FLAG, "server:git-harness"]
    )


@pytest.mark.parametrize(
    "arguments",
    [
        ["--model"],
        ["--model="],
        ["--model", "server:git-harness"],
        ["--model", "--dangerously-load-development-channels", "server:git-harness"],
        ["--model=--dangerously-load-development-channels=server:git-harness"],
        [
            "--model",
            "choice",
            "--",
            "--dangerously-load-development-channels",
            "server:git-harness",
        ],
        [
            "--model",
            "choice",
            "literal prompt",
            "--dangerously-load-development-channels",
            "server:git-harness",
        ],
        [
            "--append-system-prompt",
            "--model",
            "choice",
            "--dangerously-load-development-channels",
            "server:git-harness",
        ],
    ],
)
def test_model_values_unknown_options_and_prompts_never_invent_optin(arguments):
    assert channel_binding.opted_in(["claude", *arguments]) is False


def test_selected_wire_retains_channel_capability_and_exact_notification():
    output = io.BytesIO()
    protocol = channel_wire.Wire(lambda raw, timeout: output.write(raw), channel_enabled=True)
    initialize(protocol)
    protocol.channel("literal 世界", 1)
    replies = [json.loads(line) for line in output.getvalue().splitlines()]
    assert replies[0]["result"]["capabilities"] == {"experimental": {"claude/channel": {}}}
    assert replies[1] == {
        "jsonrpc": "2.0",
        "method": "notifications/claude/channel",
        "params": {"content": "literal 世界"},
    }


def test_inert_module_handshake_discovery_eof_have_no_ingress_or_authority(workspace, processes):
    code = """
from git_harness.harnesses.claude import channel_server, channel_binding
from git_harness import session, history, processes
def forbidden(*args, **kwargs):
    raise AssertionError('inert MCP acquired authority or ingress')
channel_server.Ingress = forbidden
channel_binding.capture = channel_binding.publish = forbidden
session.register = history.synchronize = processes.stop_workers = forbidden
raise SystemExit(channel_server.main())
"""
    messages = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": channel_wire.VERSION,
                "capabilities": {},
                "clientInfo": {"name": "fixture", "version": "0"},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        *(
            {"jsonrpc": "2.0", "id": index, "method": method}
            for index, method in enumerate(
                [
                    "tools/list",
                    "resources/list",
                    "resources/templates/list",
                    "prompts/list",
                    "ping",
                ],
                2,
            )
        ),
    ]
    before = {
        str(path): (path.stat().st_mtime_ns, path.read_bytes() if path.is_file() else None)
        for path in workspace.root.rglob("*")
    }
    child = processes.spawn([sys.executable, "-I", "-B", "-c", code], stdin=subprocess.PIPE)
    output, error = child.communicate(
        b"".join(channel_wire.frame(value) for value in messages), timeout=5
    )
    assert child.returncode == 0 and error == b""
    replies = [json.loads(line) for line in output.splitlines()]
    assert [reply["id"] for reply in replies] == list(range(1, 7))
    assert replies[0]["result"]["capabilities"] == {}
    assert all("result" in reply and "method" not in reply for reply in replies)
    assert {
        str(path): (path.stat().st_mtime_ns, path.read_bytes() if path.is_file() else None)
        for path in workspace.root.rglob("*")
    } == before
