"""Private native client ownership/credential/uncertainty checks; no Native."""

import hashlib
import json
import os
import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses.antigravity import native
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

SID = "11111111-2222-4333-8444-555555555555"


@pytest.fixture
def current(tmp_path, monkeypatch):
    workspace = tmp_path / "work"
    workspace.mkdir(exist_ok=True)
    home = tmp_path / "home"
    log = home / ".gemini/antigravity-cli/log/cli-current.log"
    log.parent.mkdir(parents=True)
    log.write_text(
        "Starting language server process with pid 100\n"
        "Language server will attempt to listen on host localhost\n"
        "Language server listening on random port at 54321 for HTTPS (gRPC)\n"
        "Language server listening on random port at 12345 for HTTP\n"
    )
    executable = tmp_path / "agy"
    executable.write_bytes(b"DATA_ONLY_NOT_EXECUTABLE")
    env = {"HOME": str(home), "PATH": "/usr/bin:/bin", "ANTIGRAVITY_CSRF_TOKEN": "LOCAL_SECRET"}
    process = SimpleNamespace(
        pid=100,
        create_time=lambda: 5,
        exe=lambda: str(executable),
        cwd=lambda: str(workspace),
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        environ=lambda: dict(env),
        open_files=lambda: [SimpleNamespace(path=str(log))],
        net_connections=lambda **kw: [
            SimpleNamespace(
                status=psutil.CONN_LISTEN, laddr=SimpleNamespace(ip="127.0.0.1", port=12345)
            )
        ],
    )
    monkeypatch.setattr(native, "SUPPORTED", True)
    monkeypatch.setattr(native, "PIN", hashlib.sha256(executable.read_bytes()).hexdigest())
    monkeypatch.setattr(native, "_process", lambda pid: process)
    owner = RuntimeOwner("agent", ProcessIdentity(100, 5), "runtime")
    session = NativeSession("antigravity", SID, workspace, owner=owner)
    return session, process, env, log, executable


def test_uses_target_environment_and_open_log_not_callers_latest_or_credentials(
    current, monkeypatch
):
    session, process, env, log, executable = current
    # An unrelated later file must never become the endpoint source.
    (log.parent / "cli-later.log").write_text("wrong instance")
    monkeypatch.setenv("HOME", "/wrong/caller")
    monkeypatch.setenv("ANTIGRAVITY_CSRF_TOKEN", "WRONG_CALLER_SECRET")
    calls = []

    def run(argv, environment, cwd, budget):
        calls.append(argv)
        assert argv == [str(executable), "agentapi", "get-conversation-metadata", SID]
        assert environment["HOME"] == env["HOME"]
        assert environment["ANTIGRAVITY_CSRF_TOKEN"] == "LOCAL_SECRET"
        assert environment["ANTIGRAVITY_LS_ADDRESS"] == "localhost:12345"
        assert cwd == session.launch_directory and budget.remaining() > 0
        return native.Result(True, True, 0, {"id": SID})

    monkeypatch.setattr(native, "_run", run)
    assert native.invoke(session, "get-conversation-metadata", 1).ok
    assert len(calls) == 1 and "ANTIGRAVITY_LS_ADDRESS" not in env


@pytest.mark.parametrize("change", ["birth", "cwd", "uid", "token", "port", "executable", "sid"])
def test_unverified_current_context_never_starts_native(current, monkeypatch, change):
    session, process, env, log, executable = current
    if change == "birth":
        process.create_time = lambda: 6
    if change == "cwd":
        process.cwd = lambda: str(log.parent)
    if change == "uid":
        process.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
    if change == "token":
        env.pop("ANTIGRAVITY_CSRF_TOKEN")
    if change == "port":
        process.net_connections = lambda **kw: []
    if change == "executable":
        executable.write_bytes(b"changed")
    if change == "sid":
        session = replace(session, session_id="invalid")
    monkeypatch.setattr(native, "_run", lambda *a: pytest.fail("Native must not start"))
    result = native.invoke(session, "get-conversation-metadata", 1)
    assert not result.started and not result.ok


def test_send_requires_expected_owner_and_passes_literal_unicode_multiline_once(
    current, monkeypatch
):
    session, process, env, log, executable = current
    text = "--literal 日本語\nsecond line"
    calls = []
    monkeypatch.setattr(
        native, "_run", lambda argv, *a: calls.append(argv) or native.Result(True, True, 0, {})
    )
    assert not native.invoke(session, "send-message", 1, message=text).started
    assert not native.invoke(
        session,
        "send-message",
        1,
        message=text,
        expected_owner=replace(session.owner, runtime_id="other"),
    ).started
    assert native.invoke(session, "send-message", 1, message=text, expected_owner=session.owner).ok
    assert calls == [[str(executable), "agentapi", "send-message", SID, text]]


def test_owner_change_after_native_start_stays_uncertain_without_retry(current, monkeypatch):
    session, process, env, log, executable = current
    calls = []

    def run(*args):
        calls.append(args)
        process.create_time = lambda: 6
        return native.Result(True, True, 0, {})

    monkeypatch.setattr(native, "_run", run)
    result = native.invoke(
        session, "send-message", 1, message="payload", expected_owner=session.owner
    )
    assert result.started and not result.complete and not result.ok and len(calls) == 1


@pytest.mark.parametrize(
    "payload,expected",
    [
        ({"response": {"id": SID}}, None),
        ({"response": None}, None),
        (
            {"response": {}, "error": "missing csrf LOCAL_SECRET"},
            "missing csrf [credential redacted]",
        ),
    ],
)
def test_real_bounded_standin_reply_and_refusal_redaction(current, monkeypatch, payload, expected):
    session, process, env, log, executable = current
    original = subprocess.Popen
    calls = []

    def standin(argv, **kwargs):
        calls.append(argv)
        assert argv[0] == str(executable) and kwargs["start_new_session"]
        return original(
            [sys.executable, "-I", "-B", "-c", f"print({json.dumps(payload)!r})"], **kwargs
        )

    monkeypatch.setattr(native.subprocess, "Popen", standin)
    result = native.invoke(session, "get-conversation-metadata", 2)
    assert result.started and result.complete and result.error == expected and len(calls) == 1
    assert result.ok is (expected is None)


@pytest.mark.parametrize("script", ["import time;time.sleep(5)", "print('x'*70000)"])
def test_timeout_or_excess_output_is_uncertain_and_child_is_reaped(current, monkeypatch, script):
    session, process, env, log, executable = current
    original = subprocess.Popen
    children = []

    def standin(argv, **kwargs):
        child = original([sys.executable, "-I", "-B", "-c", script], **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(native.subprocess, "Popen", standin)
    result = native.invoke(session, "get-conversation-metadata", 0.2)
    assert result.started and not result.complete and not result.ok
    assert len(children) == 1 and children[0].poll() is not None


def test_owned_startup_header_remains_usable_after_log_grows(current, monkeypatch):
    session, process, env, log, executable = current
    with log.open("a") as stream:
        stream.write("x" * 100000)
    monkeypatch.setattr(native, "_run", lambda *a: native.Result(True, True, 0, {}))
    assert native.invoke(session, "get-conversation-metadata", 1).ok


def test_unverified_platform_does_not_inspect_or_start_a_process(current, monkeypatch):
    session, *_ = current
    monkeypatch.setattr(native, "SUPPORTED", False)
    monkeypatch.setattr(native, "_process", lambda *a: pytest.fail("no native inspection"))
    assert not native.invoke(session, "get-conversation-metadata", 1).started


def test_captured_address_still_requires_current_owned_listener(current, monkeypatch):
    session, process, env, log, executable = current
    session = replace(session, endpoints={"api_address": "localhost:12345"})
    process.open_files = lambda: []
    monkeypatch.setattr(native, "_run", lambda *a: native.Result(True, True, 0, {}))
    assert native.invoke(session, "get-conversation-metadata", 1).ok
    session = replace(session, endpoints={"api_address": "other.example:12345"})
    assert not native.invoke(session, "get-conversation-metadata", 1).started
    session = replace(session, endpoints={"api_address": "localhost:54321"})
    assert not native.invoke(session, "get-conversation-metadata", 1).started


def test_resamples_birth_instead_of_trusting_a_cached_process_object(current, monkeypatch):
    session, process, env, log, executable = current
    birth = [5]

    def sample(pid):
        # Model psutil's per-object cached create_time even after PID reuse.
        value = birth[0]
        return SimpleNamespace(**(vars(process) | {"create_time": lambda: value}))

    monkeypatch.setattr(native, "_process", sample)

    def run(*args):
        birth[0] = 6
        return native.Result(True, True, 0, {})

    monkeypatch.setattr(native, "_run", run)
    result = native.invoke(session, "get-conversation-metadata", 1)
    assert result.started and not result.complete and not result.ok


def test_exited_leader_does_not_leave_pipe_holding_descendant_alive(tmp_path):
    import contextlib
    import signal
    import time

    from git_harness.activation import Budget

    child_file = tmp_path / "standin-child.pid"
    script = (
        "import subprocess,sys,pathlib,json;"
        "child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(5)']);"
        "pathlib.Path(sys.argv[1]).write_text(str(child.pid));"
        "print(json.dumps({'response':{}}),flush=True)"
    )
    child_pid = None
    try:
        result = native._run(
            [sys.executable, "-I", "-B", "-c", script, str(child_file)],
            dict(os.environ),
            tmp_path,
            Budget(0.3),
        )
        assert result.started and not result.complete
        child_pid = int(child_file.read_text())
        deadline = time.monotonic() + 1
        while time.monotonic() < deadline:
            try:
                if psutil.Process(child_pid).status() == psutil.STATUS_ZOMBIE:
                    break
            except psutil.NoSuchProcess:
                break
            time.sleep(0.01)
        else:
            pytest.fail("owned descendant survived native client timeout")
    finally:
        if child_pid is None and child_file.exists():
            child_pid = int(child_file.read_text())
        if child_pid is not None:
            with contextlib.suppress(ProcessLookupError):
                os.kill(child_pid, signal.SIGKILL)
