"""Preparation only: fake every native/process boundary."""

import hashlib
import importlib.util
import io
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest


@pytest.fixture
def probe(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected process launch during source preparation")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    spec = importlib.util.spec_from_file_location(
        "task026_inspect", Path(__file__).with_name("inspect_cli.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "ROOT", tmp_path / "private")
    monkeypatch.setattr(module, "OUTPUT", tmp_path / "evidence")
    module.OUTPUT.mkdir()
    return module


def test_host_controller_refuses_before_any_native_command(probe, monkeypatch):
    monkeypatch.setattr(probe.sys, "platform", "darwin")
    with pytest.raises(AssertionError):
        probe.controller()
    assert not probe.ROOT.exists()


def test_input_binding_refuses_changed_source(probe, tmp_path):
    root = tmp_path / "binding"
    (root / "probes/TASK-026").mkdir(parents=True)
    source = root / "source.py"
    source.write_bytes(b"frozen")
    (root / "probes/TASK-026/inspection-manifest.json").write_text(
        json.dumps({"inputs": {"source.py": hashlib.sha256(b"frozen").hexdigest()}})
    )
    probe.verify_inputs(root)
    source.write_bytes(b"changed")
    with pytest.raises(AssertionError, match="source.py"):
        probe.verify_inputs(root)


@pytest.mark.parametrize("timeout", [False, True])
def test_help_argv_stdin_timeout_and_token_line_suppression(probe, monkeypatch, timeout):
    probe.ROOT.mkdir()
    (probe.ROOT / "work").mkdir()
    calls = []

    def spawn(argv, **kwargs):
        calls.append((argv, kwargs))
        kwargs["stdout"].write(b"Usage: agy agentapi\ncsrf=sensitive\n")
        kwargs["stderr"].write(b"diagnostic\n")

        def wait(**kwargs):
            assert kwargs == {"timeout": 8}
            if timeout:
                raise subprocess.TimeoutExpired(argv, 8)

        return SimpleNamespace(wait=wait, returncode=7)

    monkeypatch.setattr(probe.subprocess, "Popen", spawn)
    monkeypatch.setattr(probe, "reap", lambda process: timeout)
    result = probe.help_command(["agentapi", "--help"], {"HOME": "private"}, 1)
    assert len(calls) == 1
    argv, kwargs = calls[0]
    assert argv == [str(probe.CLIENT), "agentapi", "--help"]
    assert kwargs["stdin"] == subprocess.DEVNULL and kwargs["start_new_session"] is True
    assert kwargs["env"] == {"HOME": "private"}
    assert result["exit"] == 7 and result["timeout"] is timeout and result["forced"] is timeout
    exported = (probe.OUTPUT / "help-1.out.txt").read_text()
    assert "Usage: agy agentapi" in exported and "sensitive" not in exported


@pytest.mark.parametrize(
    "first_exit,timeout,expected_commands,tui",
    [
        (7, False, 2, False),
        (0, True, 1, False),
        (0, False, 2, True),
    ],
)
def test_finite_command_list_and_optional_zero_prompt_tui(
    probe, monkeypatch, first_exit, timeout, expected_commands, tui
):
    monkeypatch.setattr(probe, "private_native_guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *args: None)
    commands, terminals = [], []

    def help_command(arguments, environment, index):
        commands.append(arguments)
        assert not any("KEY" in key or "TOKEN" in key for key in environment)
        return dict(exit=first_exit if index == 0 else 7, timeout=timeout, forced=False)

    def terminal(environment):
        terminals.append(environment)
        assert environment["GEMINI_API_KEY"] == "task026-local-dummy"
        assert environment["GOOGLE_GEMINI_BASE_URL"] == "http://127.0.0.1:9"
        assert "TMUX" not in environment and "ANTIGRAVITY_CSRF_TOKEN" not in environment
        assert json.loads(
            (probe.ROOT / "home/.gemini/antigravity-cli/settings.json").read_text()
        ) == {"modelProvider": "gemini"}
        hooks = json.loads((probe.ROOT / "work/.agents/hooks.json").read_text())
        assert set(hooks["task026-observe"]) == {"SessionStart", "Stop"}
        return {"observed": True}

    monkeypatch.setattr(probe, "help_command", help_command)
    monkeypatch.setattr(probe, "terminal", terminal)
    assert probe.controller() == (1 if timeout else 0)
    assert commands == [["--help"], ["agentapi", "--help"]][:expected_commands]
    assert bool(terminals) is tui


def test_hook_does_not_export_native_secrets_or_user_content(probe, monkeypatch, capsys):
    monkeypatch.setattr(probe.sys, "argv", ["inspect_cli.py", "--hook", "SessionStart"])
    monkeypatch.setattr(
        probe.sys,
        "stdin",
        SimpleNamespace(
            buffer=io.BytesIO(
                json.dumps(
                    {
                        "conversationId": "synthetic-id",
                        "workspacePaths": ["/private/work"],
                        "lastUserInput": "never-export-input",
                        "secret": "never-export-payload",
                    }
                ).encode()
            )
        ),
    )
    monkeypatch.setenv("ANTIGRAVITY_CSRF_TOKEN", "never-export-native-token")
    probe.hook()
    exported = next(probe.OUTPUT.glob("hook-*.json")).read_text()
    assert "never-export" not in exported
    result = json.loads(exported)
    assert result["conversationId"] == "synthetic-id"
    assert result["native_env_present"]["ANTIGRAVITY_CSRF_TOKEN"] is True
    assert capsys.readouterr().out == "{}\n"


def test_terminal_only_writes_one_eof_with_no_prompt_or_retry(probe, monkeypatch):
    writes = []
    monkeypatch.setattr(probe.pty, "openpty", lambda: (55, 56))
    monkeypatch.setattr(probe.fcntl, "ioctl", lambda *args: None)
    monkeypatch.setattr(probe.os, "close", lambda *args: None)
    monkeypatch.setattr(probe.os, "write", lambda fd, raw: writes.append((fd, raw)))
    monkeypatch.setattr(probe.select, "select", lambda *args: ([], [], []))
    moments = iter([0, 1, 7, 8, 9, 13])
    monkeypatch.setattr(probe.time, "monotonic", lambda: next(moments))
    native = SimpleNamespace(create_time=lambda: 123, net_connections=lambda **kwargs: [])
    monkeypatch.setattr(psutil, "Process", lambda pid: native)
    calls = []

    def spawn(argv, **kwargs):
        calls.append((argv, kwargs))
        return SimpleNamespace(pid=1234, poll=lambda: None, returncode=-9)

    monkeypatch.setattr(probe.subprocess, "Popen", spawn)
    monkeypatch.setattr(probe, "reap", lambda process: True)
    result = probe.terminal({"HOME": "private"})
    assert calls[0][0] == [str(probe.CLIENT)] and len(calls) == 1
    assert writes == [(55, b"\x04")]
    assert result["forced"] is True and result["eof_sent"] is True
    assert result["output_bytes"] == 0 and result["listeners"] == []
