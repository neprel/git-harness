"""Synthetic native-owned Pi bridge; no Pi CLI, SDK or inference is executed."""

import io
import json
import os
import socket
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.errors import GitHarnessError
from git_harness.harnesses.pi import native, protocol, registration
from git_harness.harnesses.pi.adapter import Adapter
from git_harness.processes import ProcessIdentity
from git_harness.runtime import Budget
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    read_registration,
)

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def pipe_io(monkeypatch, fake_clock):
    original_selector = registration.selectors.DefaultSelector

    class Selector(original_selector):
        poll = False
        ready = []

        def select(self, timeout=None):
            if not self.poll:
                return super().select(None)
            ready = super().select(0)
            self.ready.append(bool(ready))
            if not ready:
                fake_clock.advance(timeout)
            return ready

    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    monkeypatch.setattr(
        registration,
        "selectors",
        SimpleNamespace(**dict(vars(registration.selectors), DefaultSelector=Selector)),
    )
    return Selector


@pytest.fixture
def runtime(workspace, monkeypatch, fake_clock):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    profile = workspace.root / "pi-profile"
    folder = profile / "sessions/known"
    folder.mkdir(parents=True)
    context = {
        "client_version": "0.80.6",
        "client_entry": "/synthetic/cli.js",
        "client_executable": "/synthetic/node",
        "explicit_extension": False,
        "mode": "tui",
        "pid": process.pid,
        "session_id": SID,
        "launch_directory": str(workspace.work),
        "agent_directory": str(profile),
        "session_directory": str(folder),
        "session_file": str(folder / "native.jsonl"),
        "leaf_id": None,
        "idle": True,
        "pending": False,
        "closing": False,
    }
    environment = {**workspace.environment, native.REGISTRATION: str(workspace.work / "agent.json")}
    monkeypatch.setattr(native, "verify", lambda *_: (process, environment))
    if sys.platform != "linux":
        # This fixture tests Core receipt behavior, not Mac kernel Pi peer proof.
        monkeypatch.setattr(protocol, "peer_identity", lambda _: (process.pid, os.geteuid()))
    return context, process, environment


def register_scope(runtime, tmp_path, endpoint_name, *, reload_context=None):
    context, _, environment = runtime
    with tempfile.TemporaryDirectory(prefix="gh-pi-", dir="/tmp") as short_root:
        directory = Path(short_root).resolve() / endpoint_name
        directory.mkdir(mode=0o700)
        path = directory / "native.sock"
        # Keep AF_UNIX path below the native 108-byte limit, including test roots.
        assert len(os.fsencode(path)) < 108
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(path))
            path.chmod(0o600)
            server.listen(4)
            first = registration.handle(
                "register",
                {"extension": "/synthetic/extension.ts", "native": context, "socket": str(path),
                 "target": environment[native.REGISTRATION]},
                Budget(1), {"pi": Adapter()},
            )
            if reload_context is None:
                return first
            second = registration.handle(
                "register",
                {"extension": "/synthetic/extension.ts", "native": reload_context,
                 "socket": str(path), "target": environment[native.REGISTRATION]},
                Budget(1), {"pi": Adapter()},
            )
            return first, second



def test_same_sid_reload_keeps_core_label_and_captured_origin(runtime, tmp_path):
    context, identity, environment = runtime
    first, second = register_scope(runtime, tmp_path, "same", reload_context=context)
    assert first["agent_id"] == second["agent_id"]
    assert "owner" not in first and "receipt" not in first
    target = Target(
        registration.selected_file(environment[native.REGISTRATION]),
        registration.read_context.path(context["launch_directory"]),
    )
    assert read_registration(target)["pi"]["socket"].endswith("same/native.sock")
    assert read_registration(target)["agent_id"] == first["agent_id"]
    assert not (target.runtime_directory / "owners.json").exists()
    assert not registration.read_context.path(context["session_file"]).exists()


@pytest.mark.parametrize(
    "change", [None, "session_id", "launch_directory", "agent_directory", "session_file"]
)
def test_captured_origin_ignores_release_observation_only(runtime, monkeypatch, change):
    context, identity, environment = runtime
    target = Target(Path(environment[native.REGISTRATION]), Path(context["launch_directory"]))
    session = NativeSession(
        "pi",
        context["session_id"],
        target.launch_directory,
        owner=RuntimeOwner("fresh-owner", identity),
    )
    saved = registration.read_context.encode(
        session,
        agent_dir=context["agent_directory"],
        session_file=context["session_file"],
        session_dir=context["session_directory"],
        client_version=None,
    )
    live_context = json.loads(saved)
    live_context["client_version"] = "observed-current-release"
    session = replace(session, history_context=json.dumps(live_context))
    if change:
        saved_context = json.loads(saved)
        saved_context[change] = (
            "20000000-0000-4000-8000-000000000000"
            if change == "session_id"
            else saved_context[change] + "/other"
        )
        saved = json.dumps(saved_context)
    checks = []
    store = SimpleNamespace(
        pin=lambda: "pin",
        _pending=lambda: None,
        snapshot=lambda: SimpleNamespace(
            sessions={
                registration.SourceIdentity("pi", session.session_id).key: SimpleNamespace(
                    history_context=saved
                )
            }
        ),
        check_pin=lambda pin: checks.append(pin),
    )
    monkeypatch.setattr(registration, "HistoryStore", lambda *args: store)
    if change:
        with pytest.raises((ValueError, GitHarnessError)):
            registration.captured_origin(target, session, Budget(1))
    else:
        result = registration.captured_origin(target, session, Budget(1))
        assert result.history_context == saved and result.owner == session.owner
        assert result.owner.agent_id == "fresh-owner" and checks == ["pin"]


def test_same_frontend_native_sid_update_keeps_logical_label(runtime, tmp_path):
    context, identity, environment = runtime
    changed = {**context, "session_id": "20000000-0000-4000-8000-000000000000"}
    first, second = register_scope(runtime, tmp_path, "same", reload_context=changed)
    assert first["agent_id"] == second["agent_id"]
    data = json.loads(Path(first["target"]).read_text())
    assert data["pi"]["session_id"] == changed["session_id"]
    assert second["context"] == changed


def test_old_different_sdk_endpoint_cannot_retake_new_selection(runtime, tmp_path):
    first = register_scope(runtime, tmp_path, "selected")
    path = Path(first["target"])
    selected = path.read_bytes()
    with pytest.raises(registration.PublicationRefused) as failure:
        register_scope(runtime, tmp_path, "other")
    assert isinstance(failure.value.__cause__, GitHarnessError)
    assert failure.value.__cause__.code == "owner_changed"
    assert path.read_bytes() == selected


def test_native_shutdown_callback_cannot_borrow_current_worker_handles(runtime, monkeypatch):
    monkeypatch.setattr(
        "git_harness.processes.stop_workers", lambda *a, **k: pytest.fail("borrowed workers")
    )
    monkeypatch.setattr(
        "git_harness.history.synchronize", lambda *a, **k: pytest.fail("callback history export")
    )
    monkeypatch.setattr(native, "verify", lambda *a: pytest.fail("obsolete callback accepted"))
    with pytest.raises(ValueError, match="operation differs"):
        registration.handle("finalize", {"receipt": "old callback"}, Budget(1), {"pi": Adapter()})


def test_prepare_has_no_registration_side_effect(runtime):
    context, _, environment = runtime
    result = registration.handle(
        "prepare",
        {"extension": "/synthetic/extension.ts", "native": context},
        Budget(1),
        {},
    )
    assert result["target"] == environment[native.REGISTRATION]
    assert not registration.selected_file(result["target"]).exists()


def test_unknown_fields_and_closing_registration_are_refused(runtime):
    context, _, environment = runtime
    with pytest.raises(ValueError):
        registration.handle(
            "prepare", {"extension": "/synthetic", "native": context, "extra": True}, Budget(1), {}
        )
    with pytest.raises(ValueError, match="state changed"):
        registration.handle(
            "register",
            {
                "extension": "/synthetic",
                "native": {**context, "closing": True},
                "target": environment[native.REGISTRATION],
                "socket": "/unused",
            },
            Budget(1),
            {},
        )


@pytest.mark.parametrize("raw", [b'{"value":1}\n', b"{}\n{}\n", b'{"a":1,"a":2}\n', b"{}"])
def test_owned_pipe_requires_one_unambiguous_complete_frame(raw, pipe_io):
    incoming, writer = os.pipe()
    reader, outgoing = os.pipe()
    try:
        os.write(writer, raw)
        os.close(writer)
        writer = None
        if raw == b'{"value":1}\n':
            assert registration.read_pipe(Budget(1), incoming, outgoing) == {"value": 1}
        else:
            with pytest.raises((ValueError, GitHarnessError)):
                registration.read_pipe(Budget(1), incoming, outgoing)
    finally:
        for fd in (incoming, writer, reader, outgoing):
            if fd is not None:
                os.close(fd)


def test_owned_pipe_deadline_does_not_wait_for_open_writer(pipe_io):
    pipe_io.poll = True
    incoming, writer = os.pipe()
    reader, outgoing = os.pipe()
    try:
        os.write(writer, b"{}\n")
        with pytest.raises((ValueError, GitHarnessError)):
            registration.read_pipe(Budget(0.02), incoming, outgoing)
        assert pipe_io.ready == [True, False]
    finally:
        for fd in (incoming, writer, reader, outgoing):
            os.close(fd)


@pytest.mark.parametrize(
    "message,code",
    [
        ("Pi native parent command differs", "native_command"),
        ("Pi native interactive mode differs", "native_mode"),
        ("/private/secret-api-key/value", "native_operation"),
    ],
)
def test_helper_rejection_diagnostic_is_bounded_and_content_free(
    monkeypatch, capsys, message, code
):
    def reject(*args):
        raise ValueError(message)

    monkeypatch.setattr(registration, "read_pipe", lambda *args: {})
    monkeypatch.setattr(registration, "handle", reject)
    assert registration.main(["prepare"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    lines = captured.err.splitlines()
    assert lines[0] == "git-harness Pi helper unverified: " + code
    prefix = "git-harness Pi helper diagnostic: "
    assert lines[1].startswith(prefix)
    values = tuple(map(int, lines[1].removeprefix(prefix).split(",")))
    assert len(values) == 6 and values[:2] == (1, 9)
    assert len(captured.err) < 180
    assert "secret-api-key" not in captured.err


@pytest.mark.parametrize(
    "error,kind",
    [
        (PermissionError("PRIVATE_PAYLOAD"), 1),
        (FileNotFoundError("PRIVATE_PAYLOAD"), 2),
        (ProcessLookupError("PRIVATE_PAYLOAD"), 3),
        (TimeoutError("PRIVATE_PAYLOAD"), 4),
        (psutil.AccessDenied(123, "PRIVATE_PAYLOAD"), 5),
        (psutil.NoSuchProcess(123, "PRIVATE_PAYLOAD"), 6),
        (psutil.Error("PRIVATE_PAYLOAD"), 7),
        (GitHarnessError("private", "PRIVATE_PAYLOAD"), 8),
        (ValueError("PRIVATE_PAYLOAD"), 9),
        (TypeError("PRIVATE_PAYLOAD"), 10),
        (KeyError("PRIVATE_PAYLOAD"), 11),
        (OSError("PRIVATE_PAYLOAD"), 12),
        (RuntimeError("PRIVATE_PAYLOAD"), 13),
        (Exception("PRIVATE_PAYLOAD"), 0),
    ],
)
def test_private_diagnostic_codes_are_closed_and_content_free(error, kind):
    value = registration._error_diagnostic(error, ["prepare"])
    assert value == (1, kind, 0, 0, 0, 0)
    assert "PRIVATE_PAYLOAD" not in str(value) and "123" not in str(value)


@pytest.mark.parametrize(
    "arguments,operation",
    [
        (["prepare"], 1),
        (["register"], 2),
        (["finalize"], 0),
        (["PRIVATE_PAYLOAD"], 0),
        ([], 0),
        ([1], 0),
        ([[], []], 0),
        (None, 0),
    ],
)
def test_private_diagnostic_operation_never_echoes_unknown_arguments(arguments, operation):
    assert registration._error_diagnostic(ValueError("PRIVATE_PAYLOAD"), arguments) == (
        operation,
        9,
        0,
        0,
        0,
        0,
    )


def test_private_diagnostic_uses_only_caught_frames_without_queries_reads_or_clocks(monkeypatch):
    import builtins
    import time

    namespace = {}
    exec(
        compile(
            "def inner(error):\n raise error\n",
            "/PRIVATE_PAYLOAD/git_harness/harnesses/pi/native.py",
            "exec",
        ),
        namespace,
    )
    exec(
        compile(
            "def outer(error):\n inner(error)\n",
            "/PRIVATE_PAYLOAD/git_harness/harnesses/pi/registration.py",
            "exec",
        ),
        namespace,
    )
    try:
        namespace["outer"](PermissionError("PRIVATE_PAYLOAD"))
    except PermissionError as error:

        def forbidden(*args, **kwargs):
            pytest.fail("diagnostic attempted I/O/query/clock")

        with monkeypatch.context() as patch:
            patch.setattr(builtins, "open", forbidden)
            patch.setattr(Path, "read_text", forbidden)
            patch.setattr(registration.psutil, "Process", forbidden)
            patch.setattr(time, "monotonic", forbidden)
            result = registration._error_diagnostic(error, ["register"])
    assert result == (2, 1, 2, 2, 1, 2)
    assert "PRIVATE_PAYLOAD" not in str(result)


def test_private_diagnostic_truncated_traceback_is_unknown_not_a_guessed_site():
    namespace = {}
    exec(
        compile(
            "def deep(n):\n if n: return deep(n-1)\n raise ValueError('PRIVATE_PAYLOAD')\n",
            "/PRIVATE_PAYLOAD/git_harness/harnesses/pi/native.py",
            "exec",
        ),
        namespace,
    )
    try:
        namespace["deep"](40)
    except ValueError as error:
        result = registration._error_diagnostic(error, ["prepare"])
    assert result == (1, 9, 0, 0, 0, 0)


def test_failed_diagnostic_itself_preserves_original_private_refusal(monkeypatch, capsys):
    def reject(*args):
        raise ValueError("Pi native parent command differs")

    def failed_metadata(*args):
        raise RuntimeError("PRIVATE_PAYLOAD")

    monkeypatch.setattr(registration, "read_pipe", lambda *args: {})
    monkeypatch.setattr(registration, "handle", reject)
    monkeypatch.setattr(registration, "_error_diagnostic", failed_metadata)
    assert registration.main(["register"]) == 1
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err == (
        "git-harness Pi helper unverified: native_command\n"
        "git-harness Pi helper diagnostic: 0,0,0,0,0,0\n"
    )
    assert "PRIVATE_PAYLOAD" not in output.err


def test_optional_diagnostic_write_failure_keeps_original_refusal(monkeypatch):
    writes = []

    class Stream:
        def write(self, value):
            if value.startswith("git-harness Pi helper diagnostic:"):
                raise OSError("PRIVATE_PAYLOAD")
            writes.append(value)

        def flush(self):
            pass

    def reject(*args):
        raise ValueError("Pi native parent command differs")

    monkeypatch.setattr(registration, "read_pipe", lambda *args: {})
    monkeypatch.setattr(registration, "handle", reject)
    with monkeypatch.context() as patch:
        patch.setattr(registration.sys, "stderr", Stream())
        result = registration.main(["prepare"])
    assert result == 1
    assert "".join(writes) == "git-harness Pi helper unverified: native_command\n"


def test_optional_diagnostic_closed_stderr_keeps_original_refusal(monkeypatch, capsys):
    writes = []

    class ClosingStream(io.StringIO):
        def write(self, value):
            count = super().write(value)
            writes.append(value)
            if value == "\n":
                self.close()
            return count

    def reject(*args):
        raise ValueError("Pi native parent command differs")

    monkeypatch.setattr(registration, "read_pipe", lambda *args: {})
    monkeypatch.setattr(registration, "handle", reject)
    stream = ClosingStream()
    with monkeypatch.context() as patch:
        patch.setattr(registration.sys, "stderr", stream)
        result = registration.main(["prepare"])
    assert stream.closed
    assert result == 1
    assert "".join(writes) == "git-harness Pi helper unverified: native_command\n"
    assert capsys.readouterr().out == ""


def test_reload_rediscovers_tmux_and_drops_unverifiable_old_pane(runtime, tmp_path, monkeypatch):
    from git_harness.tmux import TmuxTransport

    context, identity, environment = runtime
    environment["TMUX_PANE"] = "%7"
    calls = []

    def discover(self, session, env, timeout):
        assert session.owner.process == identity and env is environment
        assert session.endpoints.get("socket")
        assert "tmux_pane_id" not in session.endpoints
        calls.append(session)
        if len(calls) == 2:
            target = Target(
                Path(environment[native.REGISTRATION]), Path(context["launch_directory"]),
            )
            assert read_registration(target)["tmux"]["pane_id"] == "%7"
        return (
            {"tmux_pane_id": "%7", "tmux_socket": "/private/fresh.sock"} if len(calls) == 1 else {}
        )

    monkeypatch.setattr(TmuxTransport, "discover_current", discover)
    first, second = register_scope(runtime, tmp_path, "same", reload_context=context)
    target = Target(Path(environment[native.REGISTRATION]), Path(context["launch_directory"]))
    assert first["agent_id"] == second["agent_id"] and "tmux" not in read_registration(target)


@pytest.mark.parametrize("kind", ["history", "io", "origin"])
def test_core_origin_failure_is_publication_only_after_verified_sdk(
    runtime, tmp_path, monkeypatch, kind,
):
    error = {
        "history": GitHarnessError("invalid_history", "synthetic canonical failure"),
        "io": OSError("synthetic selected Core failure"),
        "origin": ValueError("synthetic captured import mismatch"),
    }[kind]
    def refused(*args):
        raise error
    monkeypatch.setattr(registration, "captured_origin", refused)
    with pytest.raises(registration.PublicationRefused) as caught:
        register_scope(runtime, tmp_path, "first")
    assert caught.value.__cause__ is error
    assert not Path(runtime[2][native.REGISTRATION]).exists()


def test_native_verification_failure_is_not_relabelled_publication(runtime, tmp_path, monkeypatch):
    def refused(*args):
        raise ValueError("synthetic Native SDK verification failure")
    monkeypatch.setattr(native, "verify", refused)
    with pytest.raises(ValueError, match="Native SDK") as caught:
        register_scope(runtime, tmp_path, "first")
    assert not isinstance(caught.value, registration.PublicationRefused)


def test_prepare_resource_address_is_stable_for_actual_process_and_not_selection(
    runtime, monkeypatch
):
    context, identity, environment = runtime

    def prepare():
        return registration.handle(
            "prepare", {"extension": "/synthetic", "native": context}, Budget(1), {}
        )["directory"]

    first = prepare()
    assert prepare() == first
    context["session_id"] = "20000000-0000-4000-8000-000000000000"
    assert prepare() == first
    assert not Path(first).exists()  # Address calculation creates no authority/resource.
    for other in [
        replace(identity, pid=identity.pid + 1),
        replace(identity, created_at=identity.created_at + 1),
    ]:
        monkeypatch.setattr(native, "verify", lambda *args, value=other: (value, environment))
        assert prepare() != first
