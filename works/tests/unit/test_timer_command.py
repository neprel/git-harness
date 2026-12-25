"""Timer orchestration uses public defaults and the shared worker interfaces."""

import sys

import psutil
import pytest

from git_harness.cli import main
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import DiscoverResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register

pytestmark = pytest.mark.unit


@pytest.fixture
def command_target(workspace, fake_harness, monkeypatch):
    process = psutil.Process()
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    native = NativeSession(
        "fake",
        "native-A",
        workspace.work,
        owner=RuntimeOwner("", ProcessIdentity(process.pid, process.create_time())),
    )
    register(target, native, fake_harness, 1)
    fake_harness.discover = lambda request: DiscoverResult(native, ("captured actual Python",))
    monkeypatch.setitem(HARNESSES, "fake", fake_harness)
    return target


def test_foreground_defaults_and_explicit_worker_options(command_target, workspace, monkeypatch):
    calls = []
    monkeypatch.setattr(
        "git_harness.commands.timer.run_foreground",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    original = (sys.executable, "-m", "git_harness", "timer", "--every", "1m")
    monkeypatch.setattr(sys, "orig_argv", original)
    assert main(["timer", "--every", "1m"]) == 0
    args, kwargs = calls[-1]
    spec = args[0]
    assert spec.target.path == command_target.path and spec.kind == "timers"
    assert spec.command == original and spec.name is None
    assert spec.configuration == {
        "every": 60,
        "message": None,
        "check_interval": 30,
        "unavailable_timeout": 600,
        "timeout": 15,
    }
    assert kwargs == {
        "timeout": 15,
        "bootstrap": None,
        "quiet": False,
        "verbose": False,
        "log_file": None,
        "adapters": HARNESSES,
    }
    assert (
        main(
            [
                "timer",
                "--every",
                "2h",
                "--check-interval",
                "2s",
                "--unavailable-timeout",
                "never",
                "--timeout",
                "3s",
                "--name",
                "clock",
                "--message",
                "check",
                "--quiet",
                "--log-file",
                "output.log",
            ]
        )
        == 0
    )
    spec = calls[-1][0][0]
    assert spec.name == "clock" and spec.configuration["every"] == 7200
    assert (
        spec.configuration["check_interval"] == 2
        and spec.configuration["unavailable_timeout"] is None
    )
    assert spec.configuration["message"] == "check" and spec.configuration["timeout"] == 3
    assert calls[-1][1]["quiet"] and calls[-1][1]["log_file"] == workspace.work / "output.log"


def test_background_child_keeps_literal_message_and_original_launch_cwd(
    command_target, workspace, monkeypatch, capsys
):
    calls = []
    options = ["timer", "--every", "1m", "--background", "--message=-b", "--name", "clock"]
    invocation = (sys.executable, "-m", "git_harness", *options)
    monkeypatch.setattr(sys, "orig_argv", invocation)

    def start(spec, child, timeout, **kwargs):
        calls.append((spec, child, timeout, kwargs))
        return {"id": "a" * 32, "record": {"pid": 123, "name": "clock"}}

    monkeypatch.setattr("git_harness.commands.timer.start_background", start)
    assert main(options) == 0
    spec, child, timeout, kwargs = calls[0]
    assert "--background" not in child and "--message=-b" in child
    assert child[:2] == ("-m", "git_harness")
    assert kwargs == {"cwd": workspace.work, "log_file": None} and timeout == 15
    assert spec.configuration["message"] == "-b"
    assert ("a" * 32) in capsys.readouterr().out


def test_bootstrap_is_forwarded_and_detached_log_is_not_teed_twice(
    command_target, workspace, monkeypatch
):
    calls = []
    monkeypatch.setattr(
        "git_harness.commands.timer.run_foreground", lambda *args, **kwargs: calls.append(kwargs)
    )
    ready = workspace.root / "ready.json"
    assert (
        main(["timer", "--every", "1h", "--worker-bootstrap", str(ready), "--log-file", "log"]) == 0
    )
    assert calls[0]["bootstrap"] == ready and calls[0]["log_file"] is None
    assert main(["timer", "--every", "1h", "--worker-bootstrap", str(ready), "--background"]) == 2


def test_unknown_owner_refuses_before_shared_worker_launch(command_target, monkeypatch):
    def unknown(*args, **kwargs):
        raise GitHarnessError("uncertain_owner", "Native is unknown", 5)

    monkeypatch.setattr("git_harness.commands.timer.current_session", unknown)
    monkeypatch.setattr(
        "git_harness.commands.timer.run_foreground",
        lambda *args, **kwargs: pytest.fail("unknown Native worker launch"),
    )
    assert main(["timer", "--every", "1h"]) == 5
