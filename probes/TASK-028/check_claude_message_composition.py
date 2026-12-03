"""Actual MessageCommand/deliver/tmux sequencing; controlled per-operation time."""

import contextlib
import io
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import psutil

sys.path.insert(0, str(Path.cwd()))

from git_harness import activation, session
from git_harness.commands import message
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.harnesses.claude.managed import ManagedAdapter
from git_harness.tmux import TmuxTransport
from tests.support.acceptance import claude_timing

clock = [0.0]
events = []
owner = object()
native = SimpleNamespace(
    owner=owner,
    enrollment=None,
    endpoints={"tmux_socket": "/fixture-only/socket", "tmux_pane_id": "%0"},
)
target = SimpleNamespace(path=Path("/fixture-only/target"))
data = {"harness": "claude", "tmux": {}}


def operation(name, duration, timeout):
    assert duration < timeout == 15
    clock[0] += duration
    events.append(dict(operation=name, seconds=duration, timeout=timeout, ended_at=clock[0]))


@contextlib.contextmanager
def lock(selected, timeout):
    assert selected is target
    operation("mutation_lock", 1, timeout)
    yield


class Adapter:
    def probe(self, request):
        operation(
            "verify_exact_input" if request.expected_input else "verify_empty", 6, request.timeout
        )
        return ProbeResult(True, Activity.IDLE, "fixture verified", safe_terminal=True)

    def send(self, request):
        result = ManagedAdapter.send(self, request)
        events.append(
            dict(
                operation="native_definite_unsupported",
                seconds=0,
                timeout=request.timeout,
                ended_at=clock[0],
            )
        )
        return result


def pane(self, selected, timeout):
    assert selected is native
    operation("pane", 2, timeout)
    return "%0", "/fixture-only/socket"


def run(self, socket, args, timeout, data=None):
    operation(args[0], 2, timeout)
    return ""


deny = Mock(side_effect=AssertionError("unexpected Native/process query"))
with (
    patch.object(subprocess, "run", deny),
    patch.object(psutil, "Process", deny),
    patch.object(session, "mutation_lock", lock),
    patch.object(session, "read_registration", lambda selected: data),
    patch.object(session, "registered_owner", lambda *args: (owner, True)),
    patch.object(session, "native_session", lambda *args: native),
    patch.object(activation, "require_current", lambda *args: None),
    patch.object(message, "resolve_target", lambda *args: target),
    patch.object(message, "HARNESSES", {"claude": Adapter()}),
    patch.object(
        message,
        "sys",
        SimpleNamespace(stdin=SimpleNamespace(isatty=lambda: True), stderr=io.StringIO()),
    ),
    patch.object(TmuxTransport, "_pane", pane),
    patch.object(TmuxTransport, "_run", run),
):
    result = message.MessageCommand().execute(
        SimpleNamespace(
            message="fixture",
            sender=None,
            target="fixture",
            launch_directory=Path("/fixture-only"),
            environment={},
            timeout=15,
            quiet=True,
        )
    )
assert result == 0 and clock[0] == 39
deny.assert_not_called()
assert len([event for event in events if event["operation"].startswith("verify_")]) == 4
assert sum(event["operation"] == "paste-buffer" for event in events) == 1
assert sum(event["operation"] == "send-keys" for event in events) == 1
assert events[-1]["operation"] == "delete-buffer"
assert clock[0] < claude_timing("imported")["controller"]
print(
    json.dumps(
        dict(
            result=result,
            whole_command_seconds=clock[0],
            old_wrapper_seconds=claude_timing("imported")["command"],
            original_case_seconds=claude_timing("imported")["controller"],
            all_operations_inside_original_timeout=True,
            provider_hold_seconds=20,
            after_enter_to_command_return_seconds=clock[0]
            - next(event["ended_at"] for event in events if event["operation"] == "send-keys"),
            actual_message_deliver_tmux_functions=True,
            Native_process_socket_IO=False,
            events=events,
        ),
        indent=2,
    )
)
