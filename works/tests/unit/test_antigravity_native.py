"""Private native client ownership/credential/uncertainty checks; no Native."""

import json
import os
import selectors
import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.errors import GitHarnessError
from git_harness.harnesses.antigravity import native
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

SID = "11111111-2222-4333-8444-555555555555"


@pytest.fixture
def current(tmp_path, monkeypatch, fake_clock):
    controlled_time = SimpleNamespace(monotonic=fake_clock.monotonic)
    monkeypatch.setattr(activation, "time", controlled_time)
    monkeypatch.setattr(native, "time", controlled_time)

    class Selector(selectors.DefaultSelector):
        def select(self, timeout=None):
            return super().select(None)

    monkeypatch.setattr(
        native, "selectors", SimpleNamespace(**dict(vars(selectors), DefaultSelector=Selector))
    )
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
        cmdline=lambda: [str(executable)],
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
    monkeypatch.setattr(native, "_process", lambda pid: process)
    owner = RuntimeOwner("agent", ProcessIdentity(100, 5))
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
        other = executable.with_name("unrelated-executable")
        other.write_bytes(b"unrelated regular executable")
        process.exe = lambda: str(other)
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
        expected_owner=replace(session.owner, agent_id="other"),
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
        child = original(
            [sys.executable, "-I", "-B", "-c", f"print({json.dumps(payload)!r})"], **kwargs
        )
        wait = child.wait
        child.wait = lambda timeout=None: wait()
        return child

    monkeypatch.setattr(native.subprocess, "Popen", standin)
    result = native.invoke(session, "get-conversation-metadata", 2)
    assert result.started and result.complete and result.error == expected and len(calls) == 1
    assert result.ok is (expected is None)


@pytest.mark.parametrize(
    "script", ["import threading;threading.Event().wait()", "print('x'*70000)"]
)
def test_timeout_or_excess_output_is_uncertain_and_child_is_reaped(current, monkeypatch, script):
    import time

    from git_harness.defaults import DEFAULTS
    from git_harness.validation import duration

    session, process, env, log, executable = current
    original = subprocess.Popen
    children = []
    output_fds, output_bytes = set(), []
    attempts, startup_errors = [], []
    original_read = os.read
    monkeypatch.setattr(activation, "time", time)
    monkeypatch.setattr(native, "selectors", selectors)
    budget_type = native.Budget
    normal_timeout = duration(DEFAULTS.timeout)
    setup_budget, io_budgets = budget_type(normal_timeout), []

    def remaining_after_start():
        if not children:
            return setup_budget.remaining()
        if not io_budgets:
            io_budgets.append(budget_type(0.05 if script.startswith("import") else normal_timeout))
        return io_budgets[0].remaining()

    def read(fd, size):
        raw = original_read(fd, size)
        if fd in output_fds:
            output_bytes.append(len(raw))
        return raw

    def standin(argv, **kwargs):
        attempts.append(True)
        try:
            child = original([sys.executable, "-I", "-B", "-c", script], **kwargs)
        except Exception as error:
            startup_errors.append(type(error).__name__)
            raise
        children.append(child)
        output_fds.update((child.stdout.fileno(), child.stderr.fileno()))
        return child

    monkeypatch.setattr(native.subprocess, "Popen", standin)
    monkeypatch.setattr(native.os, "read", read)
    # This case tests child I/O, not preflight speed or the whole-operation budget.
    # Start its real I/O deadline only once the owned stand-in exists.
    monkeypatch.setattr(
        native, "Budget", lambda _: SimpleNamespace(remaining=remaining_after_start)
    )
    result = native.invoke(session, "get-conversation-metadata", normal_timeout)
    assert len(children) == len(attempts) == 1, {
        "phase": "child_setup",
        "popen_attempts": len(attempts),
        "exception_classes": startup_errors,
        "started": result.started,
    }
    assert result.started and not result.complete and not result.ok
    assert len(io_budgets) == 1 and children[0].poll() is not None
    if script.startswith("print"):
        assert sum(output_bytes) > native.LIMIT
    else:
        assert sum(output_bytes) == 0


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


def test_exited_leader_does_not_leave_pipe_holding_descendant_alive(
    tmp_path, monkeypatch, fake_clock
):
    import contextlib
    import signal
    import time

    from git_harness.runtime import Budget

    child_file = tmp_path / "standin-child.pid"
    script = (
        "import subprocess,sys,pathlib,json;"
        "child=subprocess.Popen([sys.executable,'-c','import threading;threading.Event().wait()']);"
        "pathlib.Path(sys.argv[1]).write_text(str(child.pid));"
        "print(json.dumps({'response':{}}),flush=True)"
    )
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    spawned = []
    original_popen, original_read = subprocess.Popen, os.read

    class IOBudget(Budget):
        def remaining(self):
            super().remaining()
            return None

    def popen(*args, **kwargs):
        child = original_popen(*args, **kwargs)
        spawned.append(child)
        return child

    def read(fd, size):
        raw = original_read(fd, size)
        if raw and fd == spawned[0].stdout.fileno():
            assert child_file.exists()
            assert spawned[0].wait() == 0
            fake_clock.advance(0.31)
        return raw

    monkeypatch.setattr(
        native, "subprocess", SimpleNamespace(**dict(vars(subprocess), Popen=popen))
    )
    monkeypatch.setattr(native, "os", SimpleNamespace(**dict(vars(os), read=read)))
    child_pid = None
    try:
        result = native._run(
            [sys.executable, "-I", "-B", "-c", script, str(child_file)],
            dict(os.environ),
            tmp_path,
            IOBudget(0.3),
        )
        assert result.started and not result.complete
        child_pid = int(child_file.read_text())
        while True:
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


def catalog_entry(model_id, number, *, disabled=False, alias=False, label=None):
    from git_harness.harnesses.antigravity.wire import bytes_field, integer_field, text_field

    return bytes_field(
        1,
        text_field(21, model_id)
        + (text_field(1, label) if label is not None else b"")
        + bytes_field(2, integer_field(2 if alias else 1, number))
        + integer_field(4, int(disabled)),
    )


def test_current_catalog_model_uses_selected_id_not_history_or_catalog_order():
    from git_harness.harnesses.antigravity.wire import fields, one

    catalog = catalog_entry("previous-model", 111) + catalog_entry("current-model", 777)
    config = native._catalog_config(catalog, "current-model")
    planner = fields(one(fields(config), 1, 2))
    assert one(planner, 1, 0) == 777
    assert one(planner, 28, 2) == b"current-model"


@pytest.mark.parametrize(
    "catalog",
    [
        b"",
        catalog_entry("previous-model", 111),
        catalog_entry("current-model", 777, disabled=True),
        catalog_entry("current-model", 777, alias=True),
        catalog_entry("current-model", 0),
        catalog_entry("current-model", 777) * 2,
    ],
)
def test_current_catalog_has_no_disabled_ambiguous_alias_or_old_model_fallback(catalog):
    with pytest.raises((ValueError, GitHarnessError)):
        native._catalog_config(catalog, "current-model")


@pytest.fixture
def selected_current(current, monkeypatch):
    from git_harness.harnesses.antigravity import runtime

    selected = ["current-model"]
    monkeypatch.setattr(runtime, "selected_model", lambda *args: selected[0])
    return current, selected


@pytest.mark.parametrize("selector", ["current-model", "Current Label"])
def test_configured_send_uses_owned_current_catalog_and_exact_native_tui_request(
    selected_current, monkeypatch, selector, capsys
):
    from git_harness.harnesses.antigravity.wire import fields, one

    (session, _, env, _, _), selected = selected_current
    selected[0] = selector
    monkeypatch.setenv("HOME", "/different/caller")
    monkeypatch.setenv("ANTIGRAVITY_CSRF_TOKEN", "WRONG_CALLER")
    calls = []

    def unary(host, port, credential, method, payload, budget):
        calls.append((method, payload, budget))
        assert (host, port, credential) == ("127.0.0.1", 12345, env["ANTIGRAVITY_CSRF_TOKEN"])
        assert budget.remaining() > 0
        if method == native._MODEL_CONFIG:
            assert payload == b""
            return True, catalog_entry("previous-model", 111) + catalog_entry(
                "current-model", 777, label="Current Label"
            )
        return True, b""

    monkeypatch.setattr(native, "_unary", unary)
    message = "Привет\nλ🙂"
    outcome = native.send_configured(session, message, session.owner, 1)
    assert outcome == native.ConfiguredSend(True, True)
    assert [x[0] for x in calls] == [native._MODEL_CONFIG, native._SEND]
    assert calls[0][2] is calls[1][2]
    request = fields(calls[1][1])
    assert one(request, 1, 2).decode() == session.session_id
    assert one(fields(one(request, 2, 2)), 1, 2).decode() == message
    planner = fields(one(fields(one(request, 5, 2)), 1, 2))
    assert one(planner, 1, 0) == 777
    assert one(planner, 28, 2).decode() == "current-model"
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("change", ["catalog_error", "invalid_catalog", "selection", "owner"])
def test_catalog_failure_or_selection_change_is_definite_no_send(
    selected_current, monkeypatch, change, capsys
):
    (session, process, _, _, _), selected = selected_current
    calls = []

    def unary(host, port, credential, method, payload, budget):
        calls.append(method)
        if change == "catalog_error":
            return True, None
        if change == "invalid_catalog":
            return True, catalog_entry("PRIVATE_OLD_MODEL", 111)
        if change == "selection":
            selected[0] = "changed-model"
        if change == "owner":
            process.create_time = lambda: 6
        return True, catalog_entry("current-model", 777)

    monkeypatch.setattr(native, "_unary", unary)
    assert native.send_configured(session, "one", session.owner, 1) == native.ConfiguredSend(False)
    assert calls == [native._MODEL_CONFIG]
    fact = json.loads(
        capsys.readouterr().err.removeprefix("git-harness: Antigravity native send: ")
    )
    assert fact == {
        "stage": {"catalog_error": 6, "invalid_catalog": 7, "selection": 8, "owner": 9}[change],
        "error": 2 if change == "invalid_catalog" else 0,
        "budget_expired": False,
        "started": False,
        "reply_kind": 0,
    }


@pytest.mark.parametrize("change", ["missing_reply", "wrong_reply"])
def test_send_started_without_current_confirmed_success_is_uncertain_no_retry(
    selected_current, monkeypatch, change, capsys
):
    (session, process, _, _, _), selected = selected_current
    calls = []

    def unary(host, port, credential, method, payload, budget):
        calls.append(method)
        if method == native._MODEL_CONFIG:
            return True, catalog_entry("current-model", 777)
        return (
            True,
            None if change == "missing_reply" else b"\x08\x01" if change == "wrong_reply" else b"",
        )

    monkeypatch.setattr(native, "_unary", unary)
    assert native.send_configured(session, "one", session.owner, 1) == native.ConfiguredSend(True)
    assert calls == [native._MODEL_CONFIG, native._SEND]
    fact = json.loads(
        capsys.readouterr().err.removeprefix("git-harness: Antigravity native send: ")
    )
    assert fact == {
        "stage": 10,
        "error": 0,
        "budget_expired": False,
        "started": True,
        "reply_kind": 1 if change == "missing_reply" else 3,
    }


@pytest.mark.parametrize("change", ["credential", "listeners"])
def test_pre_send_missing_owned_inputs_have_distinct_fixed_stages(
    selected_current, monkeypatch, capsys, change
):
    (session, process, environment, _, _), _ = selected_current
    calls = []
    if change == "credential":
        environment.pop("ANTIGRAVITY_CSRF_TOKEN")
    else:
        process.net_connections = lambda **kwargs: []
    monkeypatch.setattr(native, "_unary", lambda *args: calls.append(args))
    assert native.send_configured(session, "one", session.owner, 1) == native.ConfiguredSend(False)
    fact = json.loads(
        capsys.readouterr().err.removeprefix("git-harness: Antigravity native send: ")
    )
    assert fact == {
        "stage": 3 if change == "credential" else 4,
        "error": 0 if change == "credential" else 2,
        "budget_expired": False,
        "started": False,
        "reply_kind": 0,
    }
    assert not calls


@pytest.mark.parametrize("timeout", [0, 1])
def test_pre_send_existing_error_and_budget_categories_do_not_export_values(
    selected_current, monkeypatch, capsys, timeout
):
    from git_harness.harnesses.antigravity import runtime

    (session, _, _, _, _), _ = selected_current
    calls = []

    def selected(*args):
        raise PermissionError("PRIVATE_MODEL_TOKEN_ADDRESS")

    monkeypatch.setattr(runtime, "selected_model", selected)
    monkeypatch.setattr(native, "_unary", lambda *args: calls.append(args))
    assert native.send_configured(
        session, "PRIVATE_MESSAGE", session.owner, timeout
    ) == native.ConfiguredSend(False)
    text = capsys.readouterr().err
    fact = json.loads(text.removeprefix("git-harness: Antigravity native send: "))
    assert fact == {
        "stage": 1,
        "error": 8 if timeout == 0 else 12,
        "budget_expired": timeout == 0,
        "started": False,
        "reply_kind": 0,
    }
    assert "PRIVATE_" not in text and not calls


@pytest.mark.parametrize("started", [False, True])
def test_unconfirmed_diagnostic_write_failure_preserves_original_outcome(
    selected_current, monkeypatch, started
):
    (session, _, _, _, _), _ = selected_current
    calls = []

    def unary(*args):
        calls.append(args[3])
        if started and args[3] == native._MODEL_CONFIG:
            return True, catalog_entry("current-model", 777)
        return True, None

    def broken(*args, **kwargs):
        raise BrokenPipeError("PRIVATE_DIAGNOSTIC_STREAM")

    monkeypatch.setattr(native, "_unary", unary)
    monkeypatch.setattr(native, "print", broken, raising=False)
    assert native.send_configured(session, "one", session.owner, 1) == native.ConfiguredSend(
        started
    )
    assert calls == ([native._MODEL_CONFIG, native._SEND] if started else [native._MODEL_CONFIG])


@pytest.fixture
def unary_io(monkeypatch, fake_clock):
    import threading

    original_budget = native.Budget
    original_connection = native.http.client.HTTPConnection
    original_http_client = native.http.client
    headers = threading.Event()
    timers = []
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))

    class Budget(original_budget):
        def remaining(self):
            super().remaining()
            return None

    class Connection(original_connection):
        def getresponse(self):
            response = super().getresponse()
            headers.set()
            return response

    def timer(interval, callback):
        assert interval is None
        value = threading.Timer(None, callback)
        timers.append(value)
        return value

    monkeypatch.setattr(native, "Budget", Budget)
    monkeypatch.setattr(native, "threading", SimpleNamespace(Timer=timer))
    monkeypatch.setattr(
        native,
        "http",
        SimpleNamespace(
            client=SimpleNamespace(**dict(vars(original_http_client), HTTPConnection=Connection))
        ),
    )
    return SimpleNamespace(clock=fake_clock, headers=headers, timers=timers, Budget=Budget)


@pytest.mark.parametrize(
    "mode", ["success", "redirect", "wrong_type", "missing_type", "slow_header", "slow_body"]
)
def test_connect_unary_has_exact_route_no_retry_and_total_socket_deadline(
    mode, monkeypatch, capsys, unary_io
):
    import contextlib
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    observed = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            observed.append((self.path, body, self.headers.get("X-Codeium-Csrf-Token")))
            if mode == "redirect":
                self.send_response(302)
                self.send_header("Location", "http://192.0.2.1/forbidden")
                self.end_headers()
                return
            if mode.startswith("slow"):
                header = (
                    b"HTTP/1.1 200 OK\r\nContent-Type: application/proto\r\n"
                    b"Content-Length: 100\r\n\r\n"
                )
                with contextlib.suppress(OSError):
                    if mode == "slow_body":
                        self.connection.sendall(header)
                        unary_io.headers.wait()
                        self.connection.sendall(b"x")
                    else:
                        self.connection.sendall(header[:1])
                    # Fire the actual owned-socket timer only at partial I/O.
                    unary_io.clock.advance(0.08)
                    unary_io.timers[0].function()
                    assert self.connection.recv(1) == b""
                return
            self.send_response(200)
            if mode != "missing_type":
                self.send_header(
                    "Content-Type",
                    "PRIVATE_MEDIA_TYPE" if mode == "wrong_type" else "application/proto",
                )
            self.send_header("Content-Length", "0")
            self.end_headers()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    server.handle_error = lambda *args: None
    thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.01))
    thread.start()
    # HTTPConnection uses the literal owned endpoint, never proxy discovery.
    monkeypatch.setenv("HTTP_PROXY", "http://192.0.2.1:1")
    monkeypatch.setenv("http_proxy", "http://192.0.2.1:1")
    try:
        started, body = native._unary(
            "127.0.0.1",
            server.server_port,
            "LOCAL_TEST_ONLY",
            native._SEND,
            b"native request",
            unary_io.Budget(0.08),
        )
        assert len(unary_io.timers) == 1 and not unary_io.timers[0].is_alive()
        assert started and body == (b"" if mode == "success" else None)
        assert observed == [(native._SERVICE + native._SEND, b"native request", "LOCAL_TEST_ONLY")]
        diagnostic = capsys.readouterr().err
        if mode == "success":
            assert diagnostic == ""
        else:
            fact = json.loads(diagnostic.removeprefix("git-harness: Antigravity RPC: "))
            assert fact["phase"] == 2
            assert fact["status"] == (
                302 if mode == "redirect" else 0 if mode == "slow_header" else 200
            )
            assert (
                fact["content_type"]
                == {
                    "redirect": 0,
                    "slow_header": 0,
                    "slow_body": 1,
                    "wrong_type": 2,
                    "missing_type": 3,
                }[mode]
            )
            assert fact["error"] in ({1, 2} if mode.startswith("slow") else {0})
            assert "PRIVATE_" not in diagnostic and "LOCAL_TEST_ONLY" not in diagnostic
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
        assert not thread.is_alive()


def test_catalog_error_does_not_silently_use_a_partial_or_cached_match():
    from git_harness.harnesses.antigravity.wire import text_field

    catalog = catalog_entry("current-model", 777) + text_field(6, "native catalog unavailable")
    with pytest.raises(ValueError, match="catalog reported an error"):
        native._catalog_config(catalog, "current-model")


@pytest.mark.parametrize("truncated", ["catalog", "ack"])
def test_real_socket_truncated_framing_never_confirms_or_uses_partial_catalog(
    selected_current, monkeypatch, truncated, unary_io
):
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    (session, process, _, log, _), _ = selected_current
    requests = []
    catalog = catalog_entry("current-model", 777)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", "0")))
            requests.append(self.path)
            payload = catalog if self.path.endswith(native._MODEL_CONFIG) else b""
            missing = int(truncated == "catalog" or self.path.endswith(native._SEND))
            self.send_response(200)
            self.send_header("Content-Type", "application/proto")
            self.send_header("Content-Length", str(len(payload) + missing))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(payload)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.01))
    thread.start()
    log.write_text(log.read_text().replace("12345", str(server.server_port)))
    process.net_connections = lambda **kw: [
        SimpleNamespace(
            status=psutil.CONN_LISTEN,
            laddr=SimpleNamespace(ip="127.0.0.1", port=server.server_port),
        )
    ]
    try:
        result = native.send_configured(session, "one actual attempt", session.owner, 1)
        assert result == native.ConfiguredSend(truncated == "ack", False)
        assert requests == [native._SERVICE + native._MODEL_CONFIG] + (
            [native._SERVICE + native._SEND] if truncated == "ack" else []
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
        assert not thread.is_alive()


@pytest.mark.parametrize("change", ["selection", "owner"])
def test_complete_http_submission_survives_later_selection_or_process_change(
    selected_current, monkeypatch, change, unary_io, capsys
):
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    (session, process, _, log, _), selected = selected_current
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", "0")))
            requests.append(self.path)
            body = catalog_entry("current-model", 777)
            if self.path.endswith(native._SEND):
                body = b""
                if change == "selection":
                    selected[0] = "changed-model"
                else:
                    process.create_time = lambda: 6
            self.send_response(200)
            self.send_header("Content-Type", "application/proto")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.01))
    thread.start()
    log.write_text(log.read_text().replace("12345", str(server.server_port)))
    process.net_connections = lambda **kw: [
        SimpleNamespace(
            status=psutil.CONN_LISTEN,
            laddr=SimpleNamespace(ip="127.0.0.1", port=server.server_port),
        )
    ]
    try:
        assert native.send_configured(session, "one attempt", session.owner, 1) == (
            native.ConfiguredSend(True, True)
        )
        assert requests == [native._SERVICE + native._MODEL_CONFIG, native._SERVICE + native._SEND]
        assert capsys.readouterr().err == ""
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
        assert not thread.is_alive()


@pytest.mark.parametrize("alias_first", [False, True])
def test_catalog_model_alias_oneof_presence_conflict_is_definite_no_send(
    selected_current, monkeypatch, alias_first
):
    from git_harness.harnesses.antigravity.wire import bytes_field, integer_field, text_field

    (session, _, _, _, _), _ = selected_current
    model, alias = integer_field(1, 777), integer_field(2, 0)
    choice = alias + model if alias_first else model + alias
    catalog = bytes_field(1, text_field(21, "current-model") + bytes_field(2, choice))
    calls = []

    def unary(host, port, credential, method, payload, budget):
        calls.append(method)
        return True, catalog

    monkeypatch.setattr(native, "_unary", unary)
    assert native.send_configured(session, "one", session.owner, 1) == native.ConfiguredSend(False)
    assert calls == [native._MODEL_CONFIG]


@pytest.mark.parametrize(
    "response",
    [
        b"HTTP/1.1 200 OK\r\nContent-Type: application/proto\r\nContent-Length: 0\r\n",
        (
            b"HTTP/1.1 200 OK\r\nContent-Type: application/proto\r\n"
            b"Transfer-Encoding: chunked\r\n\r\n0\r\n"
        ),
    ],
)
def test_empty_body_requires_complete_headers_and_chunk_trailer(response, unary_io):
    import socketserver
    import threading

    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.recv(4096)
            self.request.sendall(response)

    with socketserver.TCPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.handle_request)
        thread.start()
        try:
            assert native._unary(
                "127.0.0.1",
                server.server_address[1],
                "local-only",
                native._SEND,
                b"",
                unary_io.Budget(1),
            ) == (True, None)
        finally:
            thread.join()
            assert not thread.is_alive()


@pytest.mark.parametrize("variant", ["duplicate_label", "id_label_collision", "disabled", "alias"])
def test_label_resolution_never_chooses_ambiguous_disabled_or_alias_model(variant):
    raw = catalog_entry(
        "canonical",
        777,
        label="Selected Label",
        disabled=variant == "disabled",
        alias=variant == "alias",
    )
    if variant == "duplicate_label":
        raw += catalog_entry("other", 888, label="Selected Label")
    if variant == "id_label_collision":
        raw += catalog_entry("Selected Label", 888)
    with pytest.raises((ValueError, GitHarnessError)):
        native._catalog_config(raw, "Selected Label")


@pytest.mark.parametrize(
    "fault", ["setup", "read", "selector-close", "kill", "wait", "wait-timeout", "stdout", "stderr"]
)
def test_postspawn_failure_keeps_uncertainty_and_attempts_all_cleanup(current, monkeypatch, fault):
    import contextlib

    from git_harness.delivery import DeliveryStatus
    from git_harness.harnesses.antigravity import delivery

    session, _, _, _, _ = current
    original_popen, original_read, original_kill = subprocess.Popen, os.read, os.killpg
    children, closes, waits, kills = [], [], [], []
    cleanup_attempts = []

    @contextlib.contextmanager
    def observe(operation):
        receipt = {"operation": operation, "exception": None}
        cleanup_attempts.append(receipt)
        try:
            yield
        except (OSError, ValueError, GitHarnessError, subprocess.TimeoutExpired) as error:
            receipt["exception"] = next(
                (
                    name
                    for name in (
                        "OSError",
                        "ValueError",
                        "GitHarnessError",
                        "TimeoutExpired",
                        "ProcessLookupError",
                        "PermissionError",
                    )
                    if type(error).__name__ == name
                ),
                "other",
            )
            raise

    class Pipe:
        def __init__(self, stream, name):
            self.stream, self.name = stream, name

        def __getattr__(self, name):
            return getattr(self.stream, name)

        def close(self):
            closes.append(self.name)
            with observe(self.name):
                self.stream.close()
                if fault == self.name:
                    raise ValueError("PRIVATE pipe close failure")

    def popen(argv, **kwargs):
        child = original_popen(
            [sys.executable, "-I", "-B", "-c", "print('{\"response\":{}}')"], **kwargs
        )
        children.append(child)
        original_wait = child.wait

        def wait(timeout=None):
            waits.append(timeout)
            with observe("cleanup-wait" if timeout == 0.5 else "reply-wait"):
                status = original_wait(timeout=timeout)
                if fault == "wait" and timeout == 0.5:
                    raise OSError("PRIVATE failure after real owned reap")
                if fault == "wait-timeout" and timeout == 0.5:
                    raise subprocess.TimeoutExpired(["controlled"], 0.5)
                return status

        child.wait = wait
        child.stdout, child.stderr = Pipe(child.stdout, "stdout"), Pipe(child.stderr, "stderr")
        return child

    def kill(pid, sig):
        assert pid == children[0].pid
        kills.append(pid)
        with observe("kill"):
            with contextlib.suppress(ProcessLookupError):
                original_kill(pid, sig)
            if fault == "kill":
                raise OSError("PRIVATE failure after owned group signal")

    def read(fd, size):
        if fault == "read" and children and fd == children[0].stdout.fileno():
            assert children[0].wait() == 0, cleanup_attempts
            raise OSError("PRIVATE pipe read failure")
        return original_read(fd, size)

    def selector():
        raise OSError("PRIVATE selector setup failure")

    monkeypatch.setattr(
        native, "subprocess", SimpleNamespace(**dict(vars(subprocess), Popen=popen))
    )
    monkeypatch.setattr(native, "os", SimpleNamespace(**dict(vars(os), read=read, killpg=kill)))
    if fault == "setup":
        monkeypatch.setattr(
            native, "selectors", SimpleNamespace(**dict(vars(selectors), DefaultSelector=selector))
        )
    if fault == "selector-close":
        original_selector = native.selectors.DefaultSelector

        class ClosingSelector(original_selector):
            def close(self):
                super().close()
                raise OSError("PRIVATE selector close failure")

        monkeypatch.setattr(
            native,
            "selectors",
            SimpleNamespace(**dict(vars(selectors), DefaultSelector=ClosingSelector)),
        )
    result = native.invoke(session, "get-conversation-metadata", 15)
    assert len(children) == 1 and children[0].poll() is not None, cleanup_attempts
    assert result.started and not result.complete and not result.ok, cleanup_attempts
    assert result.error == (
        "native reply incomplete"
        if fault in {"setup", "read", "selector-close"}
        else "native client cleanup unconfirmed"
    ), cleanup_attempts
    assert len(kills) == 1 and waits.count(0.5) == 1 and closes == ["stdout", "stderr"], (
        cleanup_attempts
    )
    assert children[0].stdout.closed and children[0].stderr.closed, cleanup_attempts
    assert "PRIVATE" not in result.error, cleanup_attempts
    monkeypatch.setattr(native, "invoke", lambda *args, **kwargs: result)
    translated = delivery.send(
        SimpleNamespace(
            session=session, message="CONTROLLED", expected_owner=session.owner, timeout=15
        )
    )
    assert translated.status == DeliveryStatus.UNCERTAIN, cleanup_attempts
    assert len(children) == 1, cleanup_attempts  # No retry/fallback invocation.


@pytest.mark.parametrize("kind", [OSError, ValueError, GitHarnessError])
def test_genuine_popen_failure_remains_not_started(current, monkeypatch, kind):
    session, _, _, _, _ = current
    attempts = []

    def popen(*args, **kwargs):
        attempts.append(True)
        if kind is GitHarnessError:
            raise kind("controlled", "PRIVATE spawn failure")
        raise kind("PRIVATE spawn failure")

    monkeypatch.setattr(
        native, "subprocess", SimpleNamespace(**dict(vars(subprocess), Popen=popen))
    )
    result = native.invoke(session, "get-conversation-metadata", 15)
    assert result.started is False and result.complete is False and not result.ok
    assert result.error == "native client could not start" and attempts == [True]
