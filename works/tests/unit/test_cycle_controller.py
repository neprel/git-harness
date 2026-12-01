"""Control startup/consent/fixture boundaries without invoking Native programs."""

import os
import subprocess
from types import SimpleNamespace

import pytest

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import history
from git_harness.harnesses.base import ConfigureResult
from tests.native.cycle_controller import Cycle, claude_consent
from tests.native.cycle_profiles import prepare
from tests.native.cycle_protocol import UNRELATED


def test_profile_fixture_is_private_and_does_not_copy_host_secrets(tmp_path, monkeypatch):
    secret = "FORBIDDEN_HOST_CREDENTIAL"
    monkeypatch.setenv("ANTHROPIC_API_KEY", secret)
    monkeypatch.setenv("OPENAI_API_KEY", secret)
    monkeypatch.setattr(
        subprocess, "Popen", lambda *a, **k: pytest.fail("unexpected Native process")
    )
    for adapter in HARNESSES.values():
        monkeypatch.setattr(adapter, "configure", lambda request: ConfigureResult(()))
    clients = {}
    for name in HARNESSES:
        path = tmp_path / ("never-execute-" + name)
        path.write_text("data only")
        clients[name] = {"executable": str(path)}
    workspace = prepare(
        tmp_path / "private",
        {"clients": clients, "node": {"directory": str(tmp_path / "node")}},
        "http://127.0.0.1:12345",
    )
    assert workspace.work.relative_to(workspace.root).as_posix() == "work/agents/developer/1"
    assert secret not in str(workspace.environment)
    assert workspace.environment["ANTHROPIC_API_KEY"] == "local-dummy"
    assert "OPENAI_API_KEY" not in workspace.environment
    assert os.environ["OPENAI_API_KEY"] == secret
    assert all(
        secret.encode() not in path.read_bytes()
        for path in workspace.root.rglob("*")
        if path.is_file()
    )
    path = (
        workspace.root
        / "home/.gemini/antigravity-cli/conversations/15000000-0000-4000-8000-000000000001.db"
    )
    decoded = history.decode(path.read_bytes(), path.stem)
    assert [event.content.text for event in decoded.events] == [UNRELATED]


def test_claude_consent_requires_the_generated_workspace(tmp_path):
    frame = "Accessing workspace:\n/unrelated\n❯ Yes, I trust this folder"
    with pytest.raises(AssertionError):
        claude_consent(frame, [], tmp_path)
    frame = f"Accessing workspace:\n{tmp_path}\n❯ 2. No\n1. Yes, I trust this folder"
    assert claude_consent(frame, [], tmp_path) == ("trust-select", b"\x1b[A")


def test_mcp_consent_does_not_select_all_future_servers(tmp_path):
    frame = (
        "New MCP server found in this project: git-harness\n"
        "❯ Use this and all future MCP servers in this project"
    )
    assert claude_consent(frame, [], tmp_path) is None
    frame = (
        "New MCP server found in this project: git-harness\n"
        "❯ Continue without using this MCP server"
    )
    assert claude_consent(frame, [], tmp_path) == ("mcp-select", b"\x1b[A\x1b[A")


def test_consumed_but_still_visible_modal_cannot_be_treated_as_editor(tmp_path):
    frame = f"Accessing workspace:\n{tmp_path}\n❯ Yes, I trust this folder"
    written = []
    case = object.__new__(Cycle)
    case.cwd, case.responses = tmp_path, set()
    case.view = SimpleNamespace(
        pump=lambda: None,
        output=b"",
        screen=lambda: frame,
        renderer=SimpleNamespace(capture=lambda: frame),
        write=written.append,
    )
    assert case.frame("claude", ["trust"], {}) == ""
    assert not written
