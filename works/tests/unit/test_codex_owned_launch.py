"""Private supervisor checks use Python/fake RPC only, never native clients."""

import hashlib
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

import git_harness.launch as core_launch
import git_harness.session as session
from git_harness import runtime as activation
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import LaunchRequest, ProbeRequest
from git_harness.harnesses.codex import (
    api,
    launch,
    owned,
    read_context,
    registration,
    runtime,
    storage,
)
from git_harness.history import HistoryConflict, HistoryStore
from git_harness.processes import ProcessIdentity
from git_harness.runtime import Budget
from git_harness.session import NativeSession, RuntimeOwner, Target, register
from tests.support.fake_harness import FakeHarness

SID = "01900000-0000-7000-8000-000000000001"
OTHER = "01900000-0000-7000-8000-000000000002"


@pytest.fixture(autouse=True)
def protected_directory(monkeypatch, fake_clock):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    # Simulate the native protected root without accessing the host Codex root.
    with tempfile.TemporaryDirectory(prefix="gh-uds-", dir="/tmp") as directory:
        root = Path(directory).resolve()
        monkeypatch.setattr(owned, "_socket_directory", lambda: root)
        yield root


def bind_alias(endpoint):
    physical = owned._physical(endpoint)
    sock = socket.socket(socket.AF_UNIX)
    sock.bind(str(physical))
    physical.chmod(0o600)
    endpoint.symlink_to(physical)
    return sock


def identity():
    process = psutil.Process()
    return ProcessIdentity(process.pid, process.create_time())


def row(cwd, **changes):
    return replace(
        api.Thread(SID, cwd.resolve(), None, "idle", (), True, True, None, False), **changes
    )


@pytest.mark.parametrize(
    "ids,changes,requested",
    [
        ((SID, OTHER), {}, None),
        ((SID, SID), {}, None),
        ((SID,), {}, OTHER),
        ((SID,), {"loaded": False}, None),
        ((SID,), {"direct_input": False}, None),
        ((SID,), {"parent_id": OTHER}, None),
        ((SID,), {"ephemeral": True}, None),
        ((SID,), {"status": "notLoaded", "active_flags": ("unexpected",)}, None),
        ((SID,), {"status": "systemError"}, None),
        ((SID,), {"status": "unknown"}, None),
        ((SID,), {"status": "notLoaded", "loaded": False}, None),
        ((SID,), {"status": "notLoaded", "direct_input": False}, None),
        ((SID,), {"status": "notLoaded", "parent_id": OTHER}, None),
        ((SID,), {"status": "notLoaded", "ephemeral": True}, None),
    ],
)
def test_bootstrap_refuses_ambiguous_or_unsuitable_native_root(workspace, ids, changes, requested):
    client = SimpleNamespace(loaded=lambda: ids, thread=lambda sid, cwd: row(cwd, **changes))
    with pytest.raises(api.APIError):
        owned.root(client, workspace.work, requested)


def test_idle_root_does_not_require_history_file_prompt_or_turn(workspace):
    calls = []

    def thread(sid, cwd):
        calls.append(sid)
        return row(cwd)

    client = SimpleNamespace(loaded=lambda: (), thread=thread)
    assert owned.root(client, workspace.work) is None
    assert not calls
    client.loaded = lambda: (SID,)
    result = owned.root(client, workspace.work, SID)
    native = owned.native(
        result,
        workspace.work / "control.sock",
        identity(),
        Path(workspace.environment["CODEX_HOME"]),
    )
    assert native.history_path is None and native.owner.agent_id == ""
    assert read_context.home(native) == Path(workspace.environment["CODEX_HOME"])
    assert calls == [SID]


def test_shared_startup_waits_for_requested_sid_without_selecting_other_loaded_root(
    workspace, fake_clock
):
    calls = []
    loaded = [(OTHER,), (OTHER, SID)]
    def identities():
        calls.append("loaded")
        return loaded.pop(0)
    def thread(sid, cwd):
        assert sid == SID
        calls.append("requested")
        return row(cwd)
    client = SimpleNamespace(loaded=identities, thread=thread)
    tui = SimpleNamespace(poll=lambda: None)
    result = launch._bootstrap(client, tui, None, workspace.work, SID, Budget(1))
    assert result.session_id == SID and calls == ["loaded", "loaded", "requested"]


@pytest.mark.parametrize("change", ["identity", "uid", "arguments", "cwd", "home", "selected"])
def test_standalone_server_process_context_is_exact(workspace, monkeypatch, change):
    selected, endpoint, cwd = (
        workspace.work / "chosen.json",
        workspace.work / "control.sock",
        workspace.work,
    )
    binary = workspace.bin / "fake-native"
    process_identity = identity()
    env = {**workspace.environment, registration.REGISTRATION: str(selected)}
    facts = [
        process_identity,
        os.getuid(),
        binary,
        (str(binary), "app-server", "--listen", "unix://" + str(endpoint)),
        cwd.resolve(),
        env,
    ]
    if change == "identity":
        facts[0] = ProcessIdentity(process_identity.pid, process_identity.created_at + 1)
    elif change == "uid":
        facts[1] += 1
    elif change == "arguments":
        facts[3] += ("--managed-daemon",)
    elif change == "cwd":
        facts[4] = workspace.root
    elif change == "home":
        facts[5] = {**env, "CODEX_HOME": str(workspace.root)}
    else:
        facts[5] = {**env, registration.REGISTRATION: str(workspace.work / "other.json")}
    monkeypatch.setattr(registration, "_snapshot", lambda process: tuple(facts))
    monkeypatch.setattr(owned, "executable", lambda *args: pytest.fail("facts fail before hashing"))
    with pytest.raises(api.APIError):
        owned.server(
            process_identity, endpoint, cwd, Path(env["CODEX_HOME"]), Budget(1), selected=selected
        )


def test_standalone_server_facts_are_rechecked_after_executable_verification(
    workspace, monkeypatch
):
    endpoint = workspace.work / "control.sock"
    binary = workspace.bin / "fake-native"
    facts = (
        identity(),
        os.getuid(),
        binary,
        (str(binary), "app-server", "--listen", "unix://" + str(endpoint)),
        workspace.work.resolve(),
        workspace.environment,
    )
    observations = iter([facts, (*facts[:-1], {**facts[-1], "CODEX_HOME": str(workspace.root)})])
    monkeypatch.setattr(registration, "_snapshot", lambda process: next(observations))
    monkeypatch.setattr(owned, "executable", lambda *args: binary)
    with pytest.raises(api.APIError, match="changed"):
        owned.server(
            identity(),
            endpoint,
            workspace.work,
            Path(workspace.environment["CODEX_HOME"]),
            Budget(1),
        )


def test_regular_executable_is_not_rejected_for_unlisted_bytes_or_executed(workspace, monkeypatch):
    fake = workspace.executable("codex", "raise AssertionError('never execute')")
    monkeypatch.setattr(registration, "_supported_platform", lambda: True)
    assert owned.executable(fake, Budget(1)) == fake.resolve()


class Child:
    def __init__(self, pid, events, kind):
        self.pid, self.events, self.kind = pid, events, kind
        self.returncode = None
        self.interrupted = False
        self.stopped = threading.Event()

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        if timeout is None and self.kind == "server":
            self.stopped.wait()
        if self.returncode is not None:
            return self.returncode
        if self.kind == "tui" and not self.interrupted:
            self.interrupted = True
            raise KeyboardInterrupt
        self.events.append(self.kind + "-exit")
        self.returncode = 0
        return 0

    def terminate(self):
        self.events.append(self.kind + "-term")
        self.returncode = 0
        self.stopped.set()

    def kill(self):
        self.events.append(self.kind + "-kill")
        self.returncode = -9
        self.stopped.set()


@pytest.fixture
def supervisor(workspace, monkeypatch):
    events, children, argv, waiters = [], [], [], []
    thread = threading.Thread

    def waiter(*args, **kwargs):
        value = thread(*args, **kwargs)
        waiters.append(value)
        return value

    monkeypatch.setattr(launch, "threading", SimpleNamespace(Thread=waiter))
    real_popen = subprocess.Popen
    endpoint_holder = []
    binary = workspace.executable("codex", "raise AssertionError('must not execute')")
    selected = workspace.work / "selected.json"
    environment = {**workspace.environment, registration.REGISTRATION: str(selected)}
    monkeypatch.setattr(owned, "executable", lambda path, budget: binary)
    monkeypatch.setattr(owned, "server", lambda *args, **kwargs: events.append("verify-server"))
    monkeypatch.setattr(launch, "_identity", lambda child: identity())

    class Client:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            events.append("rpc-close")

        def loaded(self):
            return (SID,)

        def thread(self, sid, cwd):
            return row(cwd)

    def ready(backend, identity, endpoint, home, budget):
        endpoint_holder.append(endpoint)
        with bind_alias(endpoint):
            pass
        events.append("rpc-ready")
        return Client()

    monkeypatch.setattr(launch, "_wait_ready", ready)

    def spawn(arguments, **kwargs):
        kind = "server" if len(children) == 0 else "tui"
        argv.append((arguments, kwargs))
        events.append(kind + "-spawn")
        child = Child(len(children) + 100, events, kind)
        children.append(child)
        return child

    monkeypatch.setattr(launch.subprocess, "Popen", spawn)

    def enroll(target, native, adapter, timeout, **kwargs):
        events.append("register")
        assert "return_receipt" not in kwargs
        assert native.owner.process == identity()
        assert native.endpoints["socket"] == str(endpoint_holder[0])
        return {
            "agent_id": "captured-original",
            "harness": "codex",
            "codex": {"session_id": native.session_id},
        }

    monkeypatch.setattr(launch, "register", enroll)
    receipts = []

    def finalize(receipt, *args):
        events.append("finalize")
        receipts.append(receipt)
        return True

    monkeypatch.setattr(launch, "finalize", finalize)
    yield SimpleNamespace(
        real_popen=real_popen,
        events=events,
        children=children,
        argv=argv,
        environment=environment,
        target=Target(selected, workspace.work),
        receipts=receipts,
        endpoint=endpoint_holder,
    )
    # Even deliberately unreapable fake children must not leave unit waiters
    # running into unrelated real PTY tests in this pytest process.
    for child in children:
        child.stopped.set()
    for value in waiters:
        value.join(timeout=1)
        assert not value.is_alive()


def test_supervisor_exact_two_children_idle_receipt_and_drain_before_sync(supervisor, workspace):
    state = supervisor
    assert (
        launch.run(state.target, workspace.work, state.environment, None, {"codex": object()}) == 0
    )
    assert state.events == [
        "server-spawn",
        "verify-server",
        "rpc-ready",
        "tui-spawn",
        "verify-server",
        "register",
        "rpc-close",
        "tui-exit",
        "server-term",
        "finalize",
    ]
    server, tui = state.argv
    assert server[0][1:] == ("app-server", "--listen", "unix://" + str(state.endpoint[0]))
    assert tui[0][1:] == ("--remote", "unix://" + str(state.endpoint[0]))
    assert server[1]["start_new_session"] is True
    assert all(server[1][key] == subprocess.DEVNULL for key in ("stdin", "stdout"))
    assert server[1]["stderr"] is sys.stderr
    assert "stdout" not in tui[1] and "stderr" not in tui[1] and "start_new_session" not in tui[1]
    assert state.receipts[0].owner.agent_id == "captured-original"
    assert not state.endpoint[0].parent.exists()


def test_backend_child_fd_reuses_open_diagnostics_and_tui_keeps_terminal(
    supervisor, workspace, monkeypatch, capfd
):
    from git_harness.diagnostics import run_with_diagnostics

    state = supervisor
    fake_spawn = launch.subprocess.Popen
    streams = []

    def spawn(arguments, **kwargs):
        kind = "backend" if arguments[1] == "app-server" else "tui"
        if kind == "backend":
            streams.append(kwargs["stderr"])
            assert kwargs["stderr"] is sys.stderr
            assert kwargs["stderr"].fileno() != 2
        child = state.real_popen(
            [
                sys.executable,
                "-I",
                "-c",
                f"import os;os.write(1,b'{kind}-stdout\\n');os.write(2,b'{kind}-stderr\\n')",
            ],
            **kwargs,
        )
        assert child.wait(timeout=5) == 0
        return fake_spawn(arguments, **kwargs)

    monkeypatch.setattr(launch.subprocess, "Popen", spawn)
    path = state.target.path.parent / "diagnostics.log"
    path.write_text("previous diagnostic\n")

    def operation():
        print("Python diagnostic", file=sys.stderr)
        os.write(2, b"parent-os-fd2\n")
        return launch.run(
            state.target, workspace.work, state.environment, None, {"codex": object()}
        )

    assert run_with_diagnostics(state.target, operation) == 0
    assert path.read_text() == "previous diagnostic\nPython diagnostic\nbackend-stderr\n"
    terminal = capfd.readouterr()
    assert terminal.out == "tui-stdout\n"
    assert terminal.err == "parent-os-fd2\ntui-stderr\n"
    assert streams[0].failed is False
    assert streams[0].file.closed
    assert state.events[-3:] == ["tui-exit", "server-term", "finalize"]


@pytest.mark.parametrize("failure", ["ready", "tui_spawn", "root", "register"])
def test_partial_startup_has_bounded_child_cleanup_and_no_invented_receipt(
    supervisor, workspace, monkeypatch, failure
):
    state = supervisor

    def fail(*args, **kwargs):
        raise api.APIError("startup failed")

    if failure == "ready":
        monkeypatch.setattr(launch, "_wait_ready", fail)
    elif failure == "root":
        monkeypatch.setattr(owned, "root", fail)
    elif failure == "register":
        monkeypatch.setattr(launch, "register", fail)
    else:
        original = launch.subprocess.Popen
        monkeypatch.setattr(
            launch.subprocess,
            "Popen",
            lambda *args, **kwargs: fail() if state.children else original(*args, **kwargs),
        )
    with pytest.raises(api.APIError):
        launch.run(state.target, workspace.work, state.environment, None, {"codex": object()})
    assert all(child.poll() is not None for child in state.children)
    assert not state.receipts and "server-term" in state.events


def test_delayed_own_launch_never_republishes_over_new_selected_root(
    supervisor, workspace, monkeypatch
):
    state = supervisor
    original = launch._bootstrap
    newer = {"agent_id": "selected-B", "harness": "codex", "codex": {"session_id": OTHER}}
    def bootstrap(*args):
        result = original(*args)
        session.atomic_json(state.target.path, newer)
        return result
    monkeypatch.setattr(launch, "_bootstrap", bootstrap)
    other = NativeSession("codex", OTHER, workspace.work,
                          owner=RuntimeOwner("selected-B", identity()))
    monkeypatch.setattr(session, "current_session", lambda *a, **kw: other)
    assert launch.run(
        state.target, workspace.work, state.environment, None, {"codex": object()}
    ) == 0
    assert session.read_registration(state.target) == newer
    assert "register" not in state.events and not state.receipts
    assert "thread-start" not in state.events and not state.endpoint[0].parent.exists()


def test_failed_frontend_cleanup_is_uncertain_even_when_final_sync_succeeds(
    supervisor, workspace, monkeypatch, capsys
):
    state = supervisor
    original = launch._stop

    def stop(child, timeout):
        actual = original(child, timeout)
        return actual and child.kind != "tui"

    monkeypatch.setattr(launch, "_stop", stop)
    assert launch.run(
        state.target, workspace.work, state.environment, SID, {"codex": object()}
    ) == 5
    assert state.argv[1][0][-2:] == ("resume", SID)
    assert all(child.poll() is not None for child in state.children)
    assert len(state.receipts) == 1 and not state.endpoint[0].parent.exists()
    assert "shutdown is uncertain" in capsys.readouterr().err


def test_sync_failure_never_borrows_worker_cleanup(workspace, monkeypatch):
    target = Target(workspace.work / "selected.json", workspace.work)
    receipt = launch.Receipt(target, SID, RuntimeOwner("original", identity()))
    calls = []

    def sync(store, adapters, environment, request):
        calls.append(("sync", request))
        raise GitHarnessError("test", "sync failed")

    def stop(target, timeout, **kwargs):
        calls.append(("stop", kwargs))
        assert kwargs["expected_owner"] == receipt.owner
        assert kwargs["agent_id"] == "original" and kwargs["session_id"] == SID

    monkeypatch.setattr(launch, "synchronize", sync)
    monkeypatch.setattr("git_harness.processes.stop_workers", stop)
    assert launch.finalize(receipt, {}, workspace.environment) is False
    assert [call[0] for call in calls] == ["sync"]
    assert calls[0][1].require_owner is True
    assert calls[0][1].expected_source.session_id == SID
    assert calls[0][1].expected_owner == receipt.owner


@pytest.mark.parametrize("kind", [ValueError, launch.HistoryConflict, GitHarnessError])
def test_final_sync_failure_keeps_closed_origin_without_borrowed_cleanup(
    workspace, monkeypatch, capsys, kind
):
    target = Target(workspace.work / "selected.json", workspace.work)
    receipt = launch.Receipt(target, SID, RuntimeOwner("original", identity()))
    calls = []
    error = (
        kind("SECRET_CODE", "SECRET_MESSAGE") if kind is GitHarnessError else kind("SECRET_MESSAGE")
    )

    def sync(*args):
        calls.append("sync")
        raise error

    def stop(*args, **kwargs):
        calls.append("stop")
        assert kwargs["expected_owner"] == receipt.owner

    monkeypatch.setattr(launch, "_empty_final_sync", lambda *args: False)
    monkeypatch.setattr(launch, "synchronize", sync)
    monkeypatch.setattr("git_harness.processes.stop_workers", stop)
    assert launch.finalize(receipt, {}, workspace.environment) is False
    warning = capsys.readouterr().err
    assert calls == ["sync"]
    assert warning.startswith(
        "git-harness: Codex final history sync failed (exception_class=" + kind.__name__
    )
    assert "exception_file=launch.py, exception_function=finalize, exception_line=" in warning
    assert "SECRET" not in warning and str(workspace.work) not in warning
    assert "Traceback" not in warning and "sync(" not in warning
    assert (
        f"exception_code={int(error.exit_code) if kind is not ValueError else 'unknown'}" in warning
    )


def test_final_sync_diagnostic_rejects_unknown_exception_properties_and_external_frame():
    class PrivateError(RuntimeError):
        @property
        def exit_code(self):
            raise AssertionError("must not inspect arbitrary properties")

    try:
        raise PrivateError("SECRET /private/body")
    except PrivateError as error:
        assert launch._final_sync_failure(error) == (
            "exception_class=unknown, exception_code=unknown, exception_file=unknown, "
            "exception_function=unknown, exception_line=unknown"
        )


def test_final_sync_diagnostic_uses_deepest_package_frame_without_message_or_locals():
    scope = {}
    exec(
        compile(
            "def failure():\n private = 'SECRET'\n raise ValueError(private)\n",
            str(Path(launch.__file__).parents[2] / "history.py"),
            "exec",
        ),
        scope,
    )
    try:
        scope["failure"]()
    except ValueError as error:
        assert launch._final_sync_failure(error) == (
            "exception_class=ValueError, exception_code=unknown, exception_file=history.py, "
            "exception_function=failure, exception_line=3"
        )


def test_disabled_history_finalizer_preserves_new_descriptor_without_worker_lookup(
    workspace,
    monkeypatch,
):
    adapter = FakeHarness()
    adapter.name = "codex"
    target = Target(workspace.work / "selected.json", workspace.work)
    native = NativeSession("codex", SID, workspace.work, owner=RuntimeOwner("", identity()))
    original = register(target, native, adapter, 1)
    receipt = launch.Receipt(target, SID, replace(native.owner, agent_id=original["agent_id"]))
    # Simulate a later committed owner without looking it up in the finalizer.
    newer = {**original, "agent_id": "newer-owner"}
    from git_harness.session import atomic_json

    atomic_json(target.path, newer)
    before = target.path.read_bytes()
    assert launch.finalize(receipt, {"codex": adapter}, workspace.environment) is True
    assert target.path.read_bytes() == before


def test_endpoint_cleanup_does_not_remove_a_replacement_or_unrelated_files(workspace):
    directory = Path(tempfile.mkdtemp(prefix="gh-owned-test-", dir="/tmp")).resolve()
    endpoint = directory / "control.sock"
    with bind_alias(endpoint):
        with pytest.raises(api.APIError, match="changed"):
            launch._cleanup_endpoint(directory, endpoint, (0, 0))
        assert endpoint.exists()
        expected = launch._endpoint_identity(endpoint)
        unrelated = directory / "keep"
        unrelated.write_text("keep")
        with pytest.raises(OSError):
            launch._cleanup_endpoint(directory, endpoint, expected)
        assert unrelated.read_text() == "keep"
        unrelated.unlink()
    directory.rmdir()


def test_real_python_child_forced_cleanup_is_bounded(processes, monkeypatch):
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); "
            "print('ready',flush=True); import threading;threading.Event().wait()",
        ]
    )
    assert child.stdout.readline().strip() == b"ready"
    kill, kills = child.kill, []

    def observed_kill():
        kills.append(time.monotonic())
        return kill()

    monkeypatch.setattr(child, "kill", observed_kill)
    started = time.monotonic()
    assert launch._stop(child, 0.2) is False
    # False includes forced exit that was not reaped before the short deadline.
    # Observe actual death without a second fixture deadline.
    child.wait()
    assert child.poll() is not None, {
        "elapsed": time.monotonic() - started,
        "kill_issued": [instant - started for instant in kills],
        "exit": child.poll(),
    }


def test_cleanup_masks_interrupts_only_during_bounded_finally():
    before = {signum: signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)}
    with launch._cleanup_signals():
        assert all(signal.getsignal(signum) == signal.SIG_IGN for signum in before)
    assert all(signal.getsignal(signum) == handler for signum, handler in before.items())


def test_resume_plan_uses_captured_home_cwd_and_canonical_file(workspace, monkeypatch):
    target = Target(workspace.work / "selected.json", workspace.work)
    cwd = workspace.work / "native-cwd"
    cwd.mkdir()
    native = NativeSession("codex", SID, cwd.resolve(), owner=RuntimeOwner("", identity()))
    native = replace(
        native,
        history_context=read_context.encode(native, Path(workspace.environment["CODEX_HOME"])),
    )
    adapter = FakeHarness()
    adapter.name = "codex"
    register(target, native, adapter, 1)
    from git_harness.harnesses.codex.history import serialize

    # This is a persisted resume, not a positively absent, empty Native source.
    folder = Path(workspace.environment["CODEX_HOME"]) / "sessions"
    folder.mkdir(parents=True)
    raw, _ = serialize((), SID, cwd, "2026-12-12T00:00:00Z")
    (folder / ("rollout-2026-12-12T00-00-00-" + SID + ".jsonl")).write_bytes(raw)
    environment = {**workspace.environment, "CODEX_HOME": str(workspace.root / "wrong-home")}
    result = launch.plan(LaunchRequest(workspace.work, target.path, environment, SID))
    assert result.cwd == workspace.work
    assert result.environment["CODEX_HOME"] == workspace.environment["CODEX_HOME"]
    assert result.environment[registration.REGISTRATION] == str(target.path)
    assert result.argv[-3:] == (str(target.path), str(cwd.resolve()), SID)
    assert result.argv[:5] == (
        sys.executable,
        "-I",
        "-B",
        "-m",
        "git_harness.harnesses.codex.launch",
    )
    assert "from git_harness.cli import main" not in result.argv[4]
    assert "_GIT_HARNESS_CODEX_REGISTRATION" not in environment
    assert not HistoryStore(target).index_path.exists()


def test_resume_without_captured_origin_refuses_ambient_home(workspace):
    request = LaunchRequest(
        workspace.work, workspace.work / "selected.json", workspace.environment, SID
    )
    with pytest.raises(api.APIError, match="origin"):
        launch.plan(request)


@pytest.fixture
def ended_empty(workspace, processes):
    child = processes.spawn(
        [sys.executable, "-I", "-c", "import threading;threading.Event().wait()"]
    )
    process = psutil.Process(child.pid)
    target = Target(workspace.work / "agent.json", workspace.work)
    home = Path(workspace.environment["CODEX_HOME"])
    home.mkdir(parents=True, exist_ok=True)
    native = NativeSession(
        "codex",
        SID,
        workspace.work,
        owner=RuntimeOwner("", ProcessIdentity(child.pid, process.create_time())),
    )
    native = replace(native, history_context=read_context.encode(native, home))
    adapter = FakeHarness()
    adapter.name = "codex"
    register(target, native, adapter, 1)
    child.terminate()
    child.wait()
    data = session.read_registration(target)
    native = session.native_session(target, data, replace(native.owner, agent_id=data["agent_id"]))
    return target, native, home


def test_empty_exit_fresh_plan_selection_preserves_target_and_old_read_origin(
    ended_empty, workspace, processes
):
    target, native, home = ended_empty
    before = {f: f.read_bytes() for f in target.runtime_directory.rglob("*") if f.is_file()}
    descriptor = target.path.read_bytes()
    warnings = []
    adapter = runtime.OwnedAdapter()
    data, prepared = core_launch.prepare(
        target,
        HistoryStore(target),
        {"codex": adapter},
        workspace.environment,
        None,
        2,
        preview=True,
        warning=warnings.append,
    )
    assert prepared.session_id is None and prepared.plan.fresh_session is True
    assert prepared.plan.argv[-3:] == (str(target.path), str(native.launch_directory), "")
    assert warnings == ["codex has no saved native history; starting a new empty session"]
    assert target.path.read_bytes() == descriptor
    assert all(f.read_bytes() == raw for f, raw in before.items())
    assert not HistoryStore(target).index_path.exists() and not list(home.iterdir())

    child = processes.spawn(
        [sys.executable, "-I", "-c", "import threading;threading.Event().wait()"]
    )
    process = psutil.Process(child.pid)
    child_identity = ProcessIdentity(child.pid, process.create_time())
    candidate = replace(native, session_id=OTHER, owner=RuntimeOwner("", child_identity))
    candidate = replace(candidate, history_context=read_context.encode(candidate, home))
    result = register(target, candidate, adapter, 2, expected_registration=data)
    assert result["codex"]["session_id"] == OTHER and result["agent_id"] == data["agent_id"]
    from git_harness.history_origins import load

    origins = load(target)
    assert {item.session_id for item in origins} == {SID, OTHER}
    assert all(item.owner is None and item.runtime_context is None for item in origins)
    assert all(
        f.read_bytes() == raw for f, raw in before.items() if f.name != "history-origins.json"
    )
    assert not (target.runtime_directory / "launch.json").exists()
    assert not (target.runtime_directory / "owners.json").exists()


@pytest.mark.parametrize(
    "kind", ["orphan", "archived", "index", "corrupt-index", "permission", "symlink"]
)
def test_empty_launch_never_replaces_known_ambiguous_or_unreadable_history(
    ended_empty, workspace, monkeypatch, kind
):
    import sqlite3

    target, native, home = ended_empty
    if kind in {"orphan", "archived"}:
        folder = home / ("sessions" if kind == "orphan" else "archived_sessions")
        folder.mkdir()
        (folder / ("rollout-2026-12-12T00-00-00-" + SID + ".jsonl")).write_text("{}\n")
    elif kind == "index":
        with sqlite3.connect(home / "state_5.sqlite") as db:
            db.execute("CREATE TABLE threads(id TEXT,rollout_path TEXT,cwd TEXT)")
            db.execute(
                "INSERT INTO threads VALUES(?,?,?)",
                (SID, str(home / "missing.jsonl"), str(workspace.work)),
            )
    elif kind == "corrupt-index":
        (home / "state_5.sqlite").write_bytes(b"not a database")
    elif kind == "permission":
        original = storage.os.scandir

        def denied(path):
            if path == home / "sessions":
                raise PermissionError
            return original(path)

        monkeypatch.setattr(storage.os, "scandir", denied)
        (home / "sessions").mkdir()
    else:
        (home / "sessions").symlink_to(workspace.work, target_is_directory=True)
    request = LaunchRequest(workspace.work, target.path, workspace.environment, SID)
    if kind in {"corrupt-index", "permission", "symlink"}:
        with pytest.raises((GitHarnessError, OSError)):
            launch.plan(request)
    else:
        assert launch.plan(request).fresh_session is False
    assert runtime.OwnedAdapter().probe(ProbeRequest(native, 2)).available is None


def test_fresh_plan_is_refused_before_spawn_when_source_appears(
    ended_empty, workspace, monkeypatch
):
    target, _, home = ended_empty
    request = LaunchRequest(workspace.work, target.path, workspace.environment, SID)
    assert launch.plan(request).fresh_session
    folder = home / "sessions"
    folder.mkdir()
    (folder / ("rollout-2026-12-12T00-00-00-" + SID + ".jsonl")).write_text("{}\n")
    monkeypatch.setattr(launch.subprocess, "Popen", lambda *a, **k: pytest.fail("must not spawn"))
    with pytest.raises(api.APIError, match="conditions changed"):
        launch.run(
            target, workspace.work, workspace.environment, None, {"codex": runtime.OwnedAdapter()}
        )


def test_explicit_fresh_helper_creates_then_resumes_exact_new_root(
    ended_empty, supervisor, workspace, monkeypatch
):
    target, _, _ = ended_empty
    supervisor.fresh_sid = OTHER
    assert (
        launch.run(
            target, workspace.work, workspace.environment, None, {"codex": runtime.OwnedAdapter()}
        )
        == 0
    )
    assert supervisor.argv[0][0][-2:] == ("resume", OTHER)
    assert supervisor.events.count("thread-start") == 1
    assert supervisor.receipts[0].session_id == OTHER
    assert supervisor.receipts[0].target == target


@pytest.mark.parametrize(("change", "writer"), [
    (None, True), (None, False), (None, None), ("lost-empty", True),
    ("history-pin", True), ("selection", True), ("budget", True),
])
def test_continue_live_zero_turn_root_keeps_exact_sid_without_creating_replacement(
    ended_empty, workspace, monkeypatch, fake_clock, change, writer
):
    from contextlib import contextmanager

    target, native, home = ended_empty
    store = HistoryStore(target)
    store.enable()
    live = replace(native, owner=replace(native.owner, process=identity()))
    endpoint = home / "app-server-control/app-server-control.sock"
    endpoint.parent.mkdir(parents=True)
    endpoint.touch()  # Metadata producer below is synthetic, never a Native listener.
    observations = []
    monkeypatch.setattr(runtime, "writer_active", lambda *args: writer)
    @contextmanager
    def connection(binary, selected, cwd, environment, budget, *, endpoint):
        assert binary is None and selected == target and endpoint.parent.parent == home
        assert cwd == native.launch_directory and environment["CODEX_HOME"] == str(home)
        def empty(sid, cwd):
            for locked in (store.lock_target, target):
                with session.mutation_lock(locked, 0):
                    pass
            observations.append((sid, cwd))
            if len(observations) == 3:
                if change == "lost-empty":
                    return False
                if change == "budget":
                    fake_clock.advance(3)
                if change == "history-pin":
                    store.index_path.write_bytes(store.index_path.read_bytes() + b"\n")
                elif change == "selection":
                    data = session.read_registration(target)
                    session.atomic_json(target.path, {**data, "codex": {"session_id": OTHER}})
            return True
        yield (SimpleNamespace(empty=empty, loaded=lambda: (SID,)),
               live.owner.process, endpoint, home)
    monkeypatch.setattr(launch, "_native_backend", connection)
    _, prepared = core_launch.prepare(
        target, store, {"codex": runtime.OwnedAdapter()}, workspace.environment,
        None, 2, preview=False, warning=lambda _: None,
    )
    assert prepared.session_id == native.session_id and not prepared.plan.fresh_session
    assert prepared.plan.empty_resume
    assert prepared.plan.argv[-1] == native.session_id
    before = {p: p.read_bytes() for p in (store.index_path, store.local_path, target.path)}
    spawn = subprocess.Popen
    created = []
    def child(argv, **kwargs):
        assert change is None, "lost eligibility must refuse before spawning"
        assert argv[-1] == SID
        value = spawn([sys.executable, "-I", "-c", "pass"], close_fds=True)
        created.append(value)
        return value
    monkeypatch.setattr(core_launch.subprocess, "Popen", child)
    def run():
        return core_launch.interactive(
            target, store, {"codex": runtime.OwnedAdapter()}, workspace.environment,
            None, 2, warning=lambda _: None,
        )
    if change is None:
        assert run() == 0
        assert created and all(p.poll() == 0 for p in created)
        assert all(path.read_bytes() == raw for path, raw in before.items())
    else:
        with pytest.raises(GitHarnessError):
            run()
        assert not created
    assert len(observations) >= 3 and all(sid == SID for sid, _ in observations)
    assert not store.snapshot().events and store.snapshot().source is None


@pytest.mark.parametrize("flags", [
    {"fresh_session": True, "empty_resume": True}, {"empty_resume": "yes"},
    {"fresh_session": 1},
])
def test_invalid_empty_plan_flags_cannot_change_selected_basis(
    ended_empty, workspace, monkeypatch, flags
):
    from git_harness.harnesses.base import LaunchPlan

    target, _, _ = ended_empty
    store = HistoryStore(target)
    store.enable()
    before = {p: p.read_bytes() for p in (target.path, store.index_path, store.local_path)}
    adapter = runtime.OwnedAdapter()
    monkeypatch.setattr(adapter, "launch", lambda request: LaunchPlan(
        (sys.executable,), workspace.work, workspace.environment, **flags
    ))
    with pytest.raises(GitHarnessError, match="contradictory"):
        core_launch.prepare(target, store, {"codex": adapter}, workspace.environment,
                            None, 2, preview=False, warning=lambda _: None)
    assert all(p.read_bytes() == raw for p, raw in before.items())


@pytest.mark.parametrize("kind", [
    "missing-endpoint", "not-loaded", "present", "paginated", "rpc-unknown", "refused",
    "bad-alias", "duplicate-root",
])
def test_existing_zero_root_uncertainty_cannot_fall_through_to_fresh_replacement(
    ended_empty, workspace, monkeypatch, kind
):
    from contextlib import contextmanager

    target, native, home = ended_empty
    endpoint = home / "app-server-control/app-server-control.sock"
    endpoint.parent.mkdir(parents=True)
    if kind == "bad-alias":
        endpoint.symlink_to(endpoint.parent / "missing-physical")
    elif kind != "missing-endpoint":
        endpoint.touch()
    calls, fresh_calls = [], []
    original = launch._fresh_session
    def fresh(*args, **kwargs):
        fresh_calls.append(True)
        return original(*args, **kwargs)
    monkeypatch.setattr(launch, "_fresh_session", fresh)
    monkeypatch.setattr(runtime, "writer_active", lambda *args: False)
    @contextmanager
    def metadata(binary, selected, cwd, environment, budget, *, endpoint):
        assert binary is None and selected == target and endpoint.parent.parent == home
        calls.append("readonly")
        if kind == "refused":
            raise ConnectionRefusedError
        if kind == "bad-alias":
            raise FileNotFoundError
        def loaded():
            if kind == "rpc-unknown":
                raise api.APIError("unknown Native response")
            return (OTHER,) if kind == "not-loaded" else (
                (SID, SID) if kind == "duplicate-root" else (SID, OTHER)
            )
        yield (SimpleNamespace(loaded=loaded, empty=lambda *args: kind == "present"),
               identity(), endpoint, home)
    monkeypatch.setattr(launch, "_native_backend", metadata)
    before = target.path.read_bytes()
    request = LaunchRequest(workspace.work, target.path, workspace.environment, SID)
    if kind in {"paginated", "rpc-unknown", "refused", "bad-alias", "duplicate-root"}:
        with pytest.raises(HistoryConflict):
            launch.plan(request)
        assert not fresh_calls
    else:
        plan = launch.plan(request)
        assert plan.empty_resume is (kind == "present")
        assert plan.fresh_session is (kind != "present")
        assert bool(fresh_calls) is (kind != "present")
    assert target.path.read_bytes() == before
    assert len(calls) == (0 if kind == "missing-endpoint" else 1)


def test_source_appearing_during_bootstrap_refuses_registration_and_cleans_owned_children(
    ended_empty, supervisor, workspace, monkeypatch
):
    target, _, home = ended_empty
    original = launch._bootstrap

    def appeared(*args):
        row = original(*args)
        folder = home / "sessions"
        folder.mkdir()
        (folder / ("rollout-2026-12-12T00-00-00-" + SID + ".jsonl")).write_text("{}\n")
        return row

    monkeypatch.setattr(launch, "_bootstrap", appeared)
    before = target.path.read_bytes()
    with pytest.raises(api.APIError, match="source changed"):
        launch.run(
            target, workspace.work, workspace.environment, None, {"codex": runtime.OwnedAdapter()}
        )
    assert not supervisor.receipts and "register" not in supervisor.events
    assert target.path.read_bytes() == before
    assert all(child.poll() is not None for child in supervisor.children)


def test_empty_exception_allows_newly_enabled_empty_store_but_not_explicit_other_sid(
    ended_empty, workspace
):
    target, native, _ = ended_empty
    with pytest.raises(api.APIError, match="origin"):
        launch.plan(LaunchRequest(workspace.work, target.path, workspace.environment, OTHER))
    with HistoryStore(target).writer(create=True):
        pass
    plan = launch.plan(LaunchRequest(workspace.work, target.path, workspace.environment, SID))
    assert plan.fresh_session and plan.argv[-1] == ""


def test_known_missing_path_is_not_absent_unpersisted_source(ended_empty):
    _, native, home = ended_empty
    path = home / "sessions" / ("rollout-2026-12-12T00-00-00-" + SID + ".jsonl")
    known = replace(native, history_path=path)
    assert storage.absent_source(known, 2) is False
    assert runtime.OwnedAdapter().probe(ProbeRequest(known, 2)).available is None


def test_persisted_conversation_keeps_exact_sid_and_bytes(ended_empty, workspace):
    import sqlite3

    from git_harness.harnesses.codex.history import serialize

    target, native, home = ended_empty
    folder = home / "sessions"
    folder.mkdir()
    path = folder / ("rollout-2026-12-12T00-00-00-" + SID + ".jsonl")
    raw, _ = serialize((), SID, workspace.work, "2026-12-12T00:00:00Z")
    path.write_bytes(raw)
    with sqlite3.connect(home / "state_5.sqlite") as db:
        db.execute("CREATE TABLE threads(id TEXT,rollout_path TEXT,cwd TEXT)")
        db.execute("INSERT INTO threads VALUES(?,?,?)", (SID, str(path), str(workspace.work)))
    warnings = []
    _, prepared = core_launch.prepare(
        target,
        HistoryStore(target),
        {"codex": runtime.OwnedAdapter()},
        workspace.environment,
        None,
        2,
        preview=True,
        warning=warnings.append,
    )
    assert prepared.session_id == native.session_id and not prepared.plan.fresh_session
    assert prepared.plan.argv[-1] == SID and not warnings and path.read_bytes() == raw


def test_empty_launch_warning_uses_existing_diagnostic_file(ended_empty, workspace, capsys):
    from git_harness.diagnostics import run_with_diagnostics

    target, _, _ = ended_empty

    def operation():
        core_launch.prepare(
            target,
            HistoryStore(target),
            {"codex": runtime.OwnedAdapter()},
            workspace.environment,
            None,
            2,
            preview=True,
            warning=lambda text: print("warning: " + text, file=sys.stderr),
        )
        return 0

    assert run_with_diagnostics(target, operation) == 0
    output = capsys.readouterr()
    assert not output.out and not output.err
    assert "starting a new empty session" in (target.path.parent / "diagnostics.log").read_text()


@pytest.mark.parametrize("available", [True, None])
def test_empty_source_never_overrides_live_or_unknown_writer(
    ended_empty, workspace, monkeypatch, available
):
    target, _, _ = ended_empty
    monkeypatch.setattr(runtime, "writer_active", lambda *a, **k: available)
    with pytest.raises(GitHarnessError):
        core_launch.prepare(
            target,
            HistoryStore(target),
            {"codex": runtime.OwnedAdapter()},
            workspace.environment,
            None,
            2,
            preview=True,
            warning=lambda _: None,
        )


@pytest.mark.parametrize("held", ["coordinator", "writer"])
def test_absent_history_still_obeys_actual_native_locks(ended_empty, processes, held):
    _, native, home = ended_empty
    directory = home / "thread-writer-locks"
    directory.mkdir()
    coordinator = directory / ".coordination.lock"
    writer = directory / (SID + ".lock")
    coordinator.touch()
    writer.touch()
    selected = coordinator if held == "coordinator" else writer
    holder = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import fcntl,sys,threading; f=open(sys.argv[1],'rb'); "
            "fcntl.flock(f,fcntl.LOCK_EX);print('ready',flush=True);threading.Event().wait()",
            str(selected),
        ]
    )
    assert holder.stdout.readline().strip() == b"ready"
    before = [
        (f.stat().st_ino, f.stat().st_size, f.stat().st_mtime_ns) for f in (coordinator, writer)
    ]
    result = runtime.OwnedAdapter().probe(ProbeRequest(native, 2))
    assert result.available is (None if held == "coordinator" else True)
    holder.terminate()
    holder.wait()
    assert runtime.OwnedAdapter().probe(ProbeRequest(native, 2)).available is False
    assert before == [
        (f.stat().st_ino, f.stat().st_size, f.stat().st_mtime_ns) for f in (coordinator, writer)
    ]


def test_bootstrap_wait_has_one_total_budget_without_starting_thread(workspace, fake_clock):
    calls = []

    def loaded():
        calls.append("loaded")
        fake_clock.advance(0.03)
        return ()

    client = SimpleNamespace(loaded=loaded)
    running = SimpleNamespace(poll=lambda: None)
    with pytest.raises(GitHarnessError, match="time budget"):
        launch._bootstrap(client, running, running, workspace.work, SID, Budget(0.02))
    assert calls and set(calls) == {"loaded"}


@pytest.mark.parametrize("ready", ["idle", "active"])
def test_bootstrap_waits_for_verified_not_loaded_root_to_be_ready(workspace, ready):
    calls = []
    responses = iter([row(workspace.work, status="notLoaded"), row(workspace.work, status=ready)])

    def loaded():
        calls.append("loaded")
        return (SID,)

    def thread(sid, cwd):
        assert sid == SID and cwd == workspace.work
        calls.append("thread")
        return next(responses)

    client = SimpleNamespace(loaded=loaded, thread=thread)
    running = SimpleNamespace(poll=lambda: None)
    result = launch._bootstrap(client, running, running, workspace.work, SID, Budget(1))
    assert result.status == ready
    assert calls == ["loaded", "thread", "loaded", "thread"]


def test_not_loaded_root_does_not_extend_startup_budget_or_register(workspace, fake_clock):
    calls = []

    def thread(sid, cwd):
        calls.append("thread")
        fake_clock.advance(0.03)
        return row(cwd, status="notLoaded")

    client = SimpleNamespace(loaded=lambda: (SID,), thread=thread)
    assert owned.root(client, workspace.work, SID) is None
    running = SimpleNamespace(poll=lambda: None)
    with pytest.raises(GitHarnessError, match="time budget"):
        launch._bootstrap(client, running, running, workspace.work, SID, Budget(0.02))
    assert calls and set(calls) == {"thread"}
    assert not (workspace.work / "selected.json").exists()


def test_bootstrap_child_exit_is_not_idle_registration(workspace):
    ended = SimpleNamespace(poll=lambda: 0)
    with pytest.raises(api.APIError, match="before registration"):
        launch._bootstrap(None, ended, ended, workspace.work, SID, Budget(1))


def test_startup_connection_retries_only_not_yet_listening(workspace, monkeypatch, fake_clock):
    calls = []
    token = object()

    def client(*args):
        calls.append(args)
        if len(calls) == 1:
            fake_clock.advance(0.2)
            raise FileNotFoundError
        return token

    monkeypatch.setattr(launch.api, "Client", client)
    assert (
        launch._wait_ready(
            SimpleNamespace(poll=lambda: None),
            identity(),
            workspace.work / "private.sock",
            workspace.work,
            Budget(1),
        )
        is token
    )
    assert len(calls) == 2 and calls[1][-1] < calls[0][-1]

    def wrong_peer(*args):
        raise api.APIError("peer differs")

    monkeypatch.setattr(launch.api, "Client", wrong_peer)
    with pytest.raises(api.APIError, match="peer differs"):
        launch._wait_ready(
            SimpleNamespace(poll=lambda: None),
            identity(),
            workspace.work / "private.sock",
            workspace.work,
            Budget(1),
        )


def test_finalizer_still_runs_if_own_frontend_cleanup_raises(supervisor, workspace, monkeypatch):
    state = supervisor
    def stop(child, timeout):
        state.events.append("tui-stop-error")
        raise OSError("test cleanup failure")
    monkeypatch.setattr(launch, "_stop", stop)
    with pytest.raises(OSError):
        launch.run(state.target, workspace.work, state.environment, None, {"codex": object()})
    assert state.events.index("tui-stop-error") < state.events.index("finalize")
    assert state.endpoint[0].is_symlink()


@pytest.mark.parametrize(
    "exception,code", [(KeyboardInterrupt, 130), (launch._Termination, 143), (OSError, 5)]
)
def test_installed_helper_signal_and_failure_status_restores_handler(
    workspace, monkeypatch, exception, code
):
    selected = workspace.work / "selected.json"
    monkeypatch.setenv(registration.REGISTRATION, str(selected))
    before = signal.getsignal(signal.SIGTERM)

    def fail(*args):
        raise exception

    monkeypatch.setattr(launch, "run", fail)
    assert launch.main([str(selected), str(workspace.work), ""]) == code
    assert signal.getsignal(signal.SIGTERM) == before


@pytest.mark.parametrize(
    "failure,reason",
    [
        ("budget", ": uncertain_owner: operation exceeded its time budget"),
        ("server", ": Codex owned server exited during startup"),
        ("rpc-budget", ": Codex RPC operation exceeded its time budget"),
        ("rpc-error", ": Codex RPC request was not verified"),
        ("os", " (OSError)"),
        ("timeout", " (TimeoutError)"),
        ("value", " (ValueError)"),
        ("runtime", " (RuntimeError)"),
        ("process", " (AccessDenied)"),
        ("child-return", None),
    ],
)
def test_installed_helper_explains_safe_failure_after_diagnostics_close(
    workspace, monkeypatch, capsys, failure, reason
):
    selected = workspace.work / "selected.json"
    target = Target(selected, workspace.work)
    monkeypatch.setenv(registration.REGISTRATION, str(selected))
    previous_handler, previous_stderr = signal.getsignal(signal.SIGTERM), sys.stderr
    streams = []
    secret = "synthetic-private-payload-credential"

    def operation(*args):
        streams.append(sys.stderr)
        assert sys.stderr is not previous_stderr
        print("prior controlled diagnostic", file=sys.stderr)
        try:
            if failure == "child-return":
                return 37
            if failure == "budget":
                Budget(0).remaining()
            elif failure == "server":
                launch._wait_ready(SimpleNamespace(poll=lambda: 9), None, None, None, Budget(1))
            elif failure == "rpc-budget":
                api.Client._remaining(SimpleNamespace(deadline=0))
            elif failure == "rpc-error":
                client = object.__new__(api.Client)
                client.sequence = 0
                client._send = lambda request: None
                client._receive = lambda: {"id": 1, "error": {"message": secret}}
                client._request("initialize", {})
            else:
                errors = {
                    "os": OSError(secret),
                    "timeout": TimeoutError(secret),
                    "value": ValueError(secret),
                    "runtime": RuntimeError(secret),
                    "process": psutil.AccessDenied(pid=1, name=secret),
                }
                raise errors[failure]
        except (
            GitHarnessError,
            api.APIError,
            OSError,
            ValueError,
            RuntimeError,
            psutil.Error,
        ) as error:
            raise error from RuntimeError(secret)

    monkeypatch.setattr(launch, "run", operation)
    assert launch.main([str(selected), str(workspace.work), ""]) == (37 if reason is None else 5)
    assert signal.getsignal(signal.SIGTERM) == previous_handler
    assert sys.stderr is previous_stderr
    assert streams[0].file.closed
    terminal = capsys.readouterr()
    assert terminal.out == ""
    expected = (
        "" if reason is None else f"git-harness: Codex owned launch refused or failed{reason}\n"
    )
    assert terminal.err == expected
    diagnostics = (target.path.parent / "diagnostics.log").read_text()
    assert diagnostics == "prior controlled diagnostic\n"
    assert secret not in terminal.err + diagnostics
    assert "Traceback" not in terminal.err + diagnostics
    assert not selected.exists()


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["relative", "/tmp", ""],
        ["/tmp/selected.json", "relative", ""],
        ["/tmp/selected.json", "/tmp", ""],
    ],
)
def test_installed_helper_rejects_bad_selection_without_spawning(monkeypatch, arguments):
    monkeypatch.setattr(launch, "run", lambda *args: pytest.fail("must not spawn"))
    assert launch.main(arguments) == 5


def test_new_plan_preserves_environment_and_selects_no_native_mode_until_helper(workspace):
    environment = dict(workspace.environment)
    selected = workspace.work / "specific.json"
    result = launch.plan(LaunchRequest(workspace.work, selected, environment))
    assert result.argv[-3:] == (str(selected), str(workspace.work), "")
    assert result.environment == {**environment, registration.REGISTRATION: str(selected)}
    assert environment == workspace.environment
    assert not selected.exists()


def test_server_unknown_process_refuses_before_reading_its_environment(monkeypatch, workspace):
    monkeypatch.setattr(owned, "process_alive", lambda owner: None)
    monkeypatch.setattr(registration, "_snapshot", lambda *args: pytest.fail("unknown process"))
    with pytest.raises(api.APIError, match="not current"):
        owned.server(
            identity(), workspace.work / "private.sock", workspace.work, workspace.work, Budget(1)
        )


def test_executable_platform_and_permission_refusal_never_executes(workspace, monkeypatch):
    fake = workspace.executable("codex", "raise AssertionError('never execute')")
    monkeypatch.setattr(registration, "_supported_platform", lambda: False)
    with pytest.raises(api.APIError, match="platform"):
        owned.executable(fake, Budget(1))
    monkeypatch.setattr(registration, "_supported_platform", lambda: True)
    fake.chmod(0o600)
    with pytest.raises(api.APIError, match="unavailable"):
        owned.executable(fake, Budget(1))


def test_pinned_native_rendezvous_alias_supports_identity_and_process_guard(workspace, monkeypatch):
    with tempfile.TemporaryDirectory(prefix="gh-alias-", dir="/tmp") as directory:
        alias = Path(directory).resolve() / "control.sock"
        with bind_alias(alias):
            captured = launch._endpoint_identity(alias)
            assert captured.physical == alias.resolve()
            assert alias.is_symlink()
            binary = workspace.bin / "synthetic-native"
            selected = workspace.work / "selected.json"
            environment = {**workspace.environment, registration.REGISTRATION: str(selected)}
            facts = (
                identity(),
                os.getuid(),
                binary,
                (str(binary), "app-server", "--listen", "unix://" + str(alias)),
                workspace.work.resolve(),
                environment,
            )
            monkeypatch.setattr(registration, "_snapshot", lambda process: facts)
            monkeypatch.setattr(owned, "executable", lambda *args: binary)
            owned.server(
                identity(),
                alias,
                workspace.work,
                Path(environment["CODEX_HOME"]),
                Budget(1),
                selected=selected,
            )
            # Capturing preserves the advertised argv path, never canonicalizes
            # away the link or adds the physical path to the public descriptor.
            native = owned.native(
                row(workspace.work), alias, identity(), Path(environment["CODEX_HOME"])
            )
            assert native.endpoints == {"socket": str(alias)}
            owned.remove_endpoint(alias, captured)
            assert not alias.is_symlink() and not captured.physical.exists()


@pytest.mark.parametrize("replace_kind", ["alias", "physical"])
def test_changed_native_alias_or_physical_inode_is_preserved_during_cleanup(
    protected_directory, replace_kind
):
    with tempfile.TemporaryDirectory(prefix="gh-alias-", dir="/tmp") as directory:
        alias = Path(directory).resolve() / "control.sock"
        with bind_alias(alias):
            captured = owned.endpoint_identity(alias)
            if replace_kind == "alias":
                replacement = alias.with_name("replacement")
                replacement.symlink_to(captured.physical)
                replacement.replace(alias)
            else:
                replacement = protected_directory / "replacement"
                with socket.socket(socket.AF_UNIX) as other:
                    other.bind(str(replacement))
                    replacement.chmod(0o600)
                    replacement.replace(captured.physical)
            with pytest.raises(api.APIError, match="changed"):
                owned.remove_endpoint(alias, captured)
            assert alias.is_symlink() and captured.physical.exists()
            alias.unlink()
            captured.physical.unlink()


@pytest.mark.parametrize("shape", ["plain", "arbitrary-target", "wrong-mode", "regular-target"])
def test_only_pinned_native_rendezvous_shape_is_accepted(protected_directory, shape):
    with tempfile.TemporaryDirectory(prefix="gh-alias-", dir="/tmp") as directory:
        alias = Path(directory).resolve() / "control.sock"
        physical = owned._physical(alias)
        if shape == "plain":
            with socket.socket(socket.AF_UNIX) as sock:
                sock.bind(str(alias))
                with pytest.raises(api.APIError, match="alias is unverified"):
                    owned.endpoint_identity(alias)
            alias.unlink()
        elif shape == "regular-target":
            physical.write_text("unrelated")
            physical.chmod(0o600)
            alias.symlink_to(physical)
            with pytest.raises(api.APIError):
                owned.endpoint_identity(alias)
            assert physical.read_text() == "unrelated"
            alias.unlink()
            physical.unlink()
        else:
            with bind_alias(alias):
                if shape == "arbitrary-target":
                    alias.unlink()
                    alias.symlink_to(protected_directory / "other")
                else:
                    protected_directory.chmod(0o755)
                with pytest.raises(api.APIError):
                    owned.endpoint_identity(alias)
                protected_directory.chmod(0o700)
                alias.unlink()
                physical.unlink()


@pytest.mark.parametrize("removed", ["alias", "physical", "both"])
def test_native_guard_removal_during_normal_exit_is_not_cleanup_failure(removed):
    with tempfile.TemporaryDirectory(prefix="gh-alias-", dir="/tmp") as directory:
        root = Path(directory).resolve()
        alias = root / "control.sock"
        with bind_alias(alias):
            captured = owned.endpoint_identity(alias)
            if removed in {"alias", "both"}:
                alias.unlink()
            if removed in {"physical", "both"}:
                captured.physical.unlink()
            launch._cleanup_endpoint(root, alias, captured)
            assert not root.exists() and not captured.physical.exists()


def test_validated_helper_diagnostic_open_failure_preserves_native_result(
    workspace, monkeypatch, capsys
):
    selected = workspace.work / "selected.json"
    target = Target(selected, workspace.work)
    path = target.path.parent / "diagnostics.log"
    path.mkdir(parents=True)
    monkeypatch.setenv(registration.REGISTRATION, str(selected))
    calls = []
    monkeypatch.setattr(launch, "run", lambda *args: calls.append(args) or 7)
    assert launch.main([str(selected), str(workspace.work), ""]) == 7
    assert len(calls) == 1
    assert not capsys.readouterr().err


@pytest.mark.parametrize("count", [4, 3])
def test_existing_native_fixture_consent_handles_ansi_without_trusting_unknown_inventory(count):
    import ast
    import re

    source = Path(__file__).parents[1] / "native/codex/controller.py"
    tree = ast.parse(source.read_text())
    view = next(
        node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "View"
    )
    pump = next(
        node for node in view.body if isinstance(node, ast.FunctionDef) and node.name == "pump"
    )
    chunk = str(count).encode() + b" hooks are new or changed. 2.Trust\x1b[5Call\x1b[1Candcontinue"
    chunks = [chunk, b"", b""]
    times = iter([0.0, 0.3, 0.6])
    writes = []
    namespace = {
        "ProcessIdentity": ProcessIdentity,
        "re": re,
        "errno": __import__("errno"),
        "time": SimpleNamespace(monotonic=lambda: next(times)),
        "select": SimpleNamespace(select=lambda *a: ([1], [], [])),
        "os": SimpleNamespace(
            read=lambda *a: chunks.pop(0), write=lambda fd, value: writes.append(value)
        ),
    }
    exec(compile(ast.Module(body=[pump], type_ignores=[]), str(source), "exec"), namespace)
    state = SimpleNamespace(
        helper=None,
        master=1,
        transcript=bytearray(),
        status=0,
        trust_seen=None,
        trust_selected=None,
        trust_confirmed=False,
        state={},
    )
    if count != 4:
        with pytest.raises(AssertionError, match="inventory"):
            namespace["pump"](state)
        assert not writes
    else:
        for _ in range(3):
            namespace["pump"](state)
        assert writes == [b"2", b"\r"]
        assert state.state["normal_fixture_startup_hook_consent"] is True


@pytest.mark.parametrize("already_enabled", [False, True])
def test_normal_empty_handoff_enables_storage_without_inventing_source(
    ended_empty, workspace, already_enabled
):
    target, native, home = ended_empty
    store = HistoryStore(target)
    if already_enabled:
        store.enable()
    descriptor = target.path.read_bytes()
    warnings = []
    _, prepared = core_launch.prepare(
        target,
        store,
        {"codex": runtime.OwnedAdapter()},
        workspace.environment,
        None,
        2,
        preview=False,
        warning=warnings.append,
    )
    assert prepared.plan.fresh_session and prepared.session_id is None
    assert prepared.history_pin == store.pin()
    snapshot = store.snapshot()
    assert not snapshot.events and not snapshot.sessions and snapshot.source is None
    assert target.path.read_bytes() == descriptor and not list(home.iterdir())
    assert warnings == ["codex has no saved native history; starting a new empty session"]


@pytest.fixture
def empty_finalizer(ended_empty, workspace, monkeypatch):
    target, native, home = ended_empty
    store = HistoryStore(target)
    store.enable()
    receipt = launch.Receipt(target, SID, native.owner)
    stopped, synced = [], []
    adapters = {"codex": runtime.OwnedAdapter()}
    original_sync = launch.synchronize

    def stop(*args, **kwargs):
        stopped.append(kwargs)
        pytest.fail("helper must not borrow worker cleanup")

    def sync(*args, **kwargs):
        synced.append(args[3])
        return original_sync(*args, **kwargs)

    monkeypatch.setattr("git_harness.processes.stop_workers", stop)
    monkeypatch.setattr(launch, "synchronize", sync)
    return SimpleNamespace(
        target=target,
        native=native,
        home=home,
        store=store,
        receipt=receipt,
        adapters=adapters,
        stopped=stopped,
        synced=synced,
        run=lambda: launch.finalize(receipt, adapters, workspace.environment),
    )


@pytest.mark.parametrize("enabled", [True, False])
def test_zero_turn_finalizer_preserves_empty_storage_without_worker_lookup(
    empty_finalizer,
    enabled,
):
    state = empty_finalizer
    if not enabled:
        state.store.index_path.unlink()
        state.store.local_path.unlink()
    paths = [state.target.path, state.target.runtime_directory / "history-origins.json"]
    paths += [state.store.index_path, state.store.local_path] if enabled else []
    before = {path: path.read_bytes() for path in paths}
    assert state.run() is True
    assert all(path.read_bytes() == raw for path, raw in before.items())
    assert state.store.index_path.exists() is enabled
    assert state.store.local_path.exists() is enabled
    assert len(state.synced) == (0 if enabled else 1)
    assert state.stopped == []
    if enabled:
        snapshot = state.store.snapshot()
        assert not snapshot.events and not snapshot.sessions and not snapshot.portable_sessions
        assert snapshot.source is None


@pytest.mark.parametrize("kind", ["label", "sid"])
def test_empty_finalizer_never_borrows_current_or_unknown_authority(
    empty_finalizer, workspace, monkeypatch, kind
):
    state = empty_finalizer
    receipt = state.receipt
    if kind == "label":
        receipt = replace(receipt, owner=replace(receipt.owner, agent_id="stale-label"))
    else:
        receipt = replace(receipt, session_id=OTHER)
    before = state.target.path.read_bytes()
    assert launch.finalize(receipt, state.adapters, workspace.environment) is False
    assert state.target.path.read_bytes() == before
    assert state.stopped == []


@pytest.mark.parametrize("available", [True, None])
def test_empty_finalizer_refuses_current_native_writer(empty_finalizer, monkeypatch, available):
    monkeypatch.setattr(runtime, "writer_active", lambda *args: available)
    before = empty_finalizer.store.index_path.read_bytes()
    assert empty_finalizer.run() is False
    assert len(empty_finalizer.synced) == 1 and not empty_finalizer.stopped
    assert empty_finalizer.store.index_path.read_bytes() == before


def test_older_read_origin_does_not_veto_readonly_empty_finalization(empty_finalizer):
    from git_harness.history_origins import preserve

    state = empty_finalizer
    retained = replace(state.native, session_id=OTHER, owner=None)
    retained = replace(retained, history_context=read_context.encode(retained, state.home))
    with session.mutation_lock(state.target, 1):
        preserve(state.target, retained)
    paths = [
        state.target.path,
        state.target.runtime_directory / "history-origins.json",
        state.store.index_path,
        state.store.local_path,
    ]
    before = {path: path.read_bytes() for path in paths}
    assert state.run() is True
    assert not state.synced and not state.stopped
    assert all(path.read_bytes() == data for path, data in before.items())


def test_empty_store_with_saved_native_source_uses_real_sync(empty_finalizer):
    import sqlite3

    from git_harness.harnesses.codex.history import serialize

    state = empty_finalizer
    directory = state.home / "sessions"
    directory.mkdir()
    path = directory / ("rollout-2026-12-12T00-00-00-" + SID + ".jsonl")
    raw, _ = serialize((), SID, state.target.launch_directory, "2026-12-12T00:00:00Z")
    path.write_bytes(raw)
    with sqlite3.connect(state.home / "state_5.sqlite") as db:
        db.execute("CREATE TABLE threads(id TEXT,rollout_path TEXT,cwd TEXT)")
        db.execute(
            "INSERT INTO threads VALUES(?,?,?)",
            (SID, str(path), str(state.target.launch_directory)),
        )
    assert state.run() is True
    assert len(state.synced) == 1 and len(state.stopped) == 0
    assert state.store.snapshot().sessions and state.store.snapshot().source is not None
    assert path.read_bytes() == raw


@pytest.mark.parametrize("code,expected", [(-15, 143), (7, 7)])
@pytest.mark.parametrize("failure", [None, "sync", "cleanup"])
def test_native_frontend_nonzero_exit_is_preserved_without_stopping_backend(
    supervisor, workspace, monkeypatch, code, expected, failure
):
    state = supervisor
    def wait(child):
        child.returncode = code
        return code
    monkeypatch.setattr(launch, "_wait_native", wait)
    if failure == "sync":
        monkeypatch.setattr(launch, "finalize", lambda *args: False)
    elif failure == "cleanup":
        monkeypatch.setattr(launch, "_stop", lambda *args: False)
    assert launch.run(
        state.target, workspace.work, state.environment, SID, {"codex": object()}
    ) == expected
    assert "server-term" not in state.events and "thread-start" not in state.events
    assert state.endpoint[0].is_symlink()


@pytest.mark.parametrize("portable_only", [False, True])
def test_empty_finalizer_keeps_previously_verified_zero_event_reference(
    empty_finalizer, portable_only
):
    from git_harness.history import NativeCursor, SourceIdentity

    state = empty_finalizer
    with state.store.writer() as writer:
        writer.checkpoint(
            SourceIdentity("codex", SID),
            (),
            NativeCursor("codex", SID, "fixture", 0, hashlib.sha256(b"").hexdigest()),
        )
    if portable_only:
        state.store.local_path.unlink()  # Valid origin-free shared reference, not an empty store.
    before = state.store.index_path.read_bytes()
    assert state.store.snapshot().portable_sessions
    assert state.run() is False
    assert len(state.synced) == 1
    assert state.store.index_path.read_bytes() == before


@pytest.mark.parametrize("kind", ["index", "orphan-local", "pending", "journal", "stage"])
def test_empty_finalizer_never_turns_invalid_or_unsettled_history_into_empty(empty_finalizer, kind):
    state = empty_finalizer
    if kind == "index":
        state.store.index_path.write_text("{}")
    elif kind == "orphan-local":
        state.store.index_path.unlink()
    elif kind == "pending":
        state.store.import_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "id": OTHER,
                    "harness": "codex",
                    "boundary": asdict(state.store.snapshot().boundary),
                }
            )
        )
    elif kind == "journal":
        state.store.journal.write_text("{}")
    else:
        (state.store.runtime / "stage-unresolved").mkdir()
    before = {path: path.read_bytes() for path in state.store.root.rglob("*") if path.is_file()}
    assert state.run() is False
    assert all(path.read_bytes() == raw for path, raw in before.items())
    assert len(state.stopped) == 0


@pytest.mark.parametrize("kind", ["orphan", "archived", "index", "corrupt-index", "symlink"])
def test_empty_finalizer_refuses_known_ambiguous_or_corrupt_native_source(empty_finalizer, kind):
    import sqlite3

    state = empty_finalizer
    if kind in {"orphan", "archived"}:
        directory = state.home / ("sessions" if kind == "orphan" else "archived_sessions")
        directory.mkdir()
        (directory / (SID + ".jsonl")).write_text("{}\n")
    elif kind == "index":
        with sqlite3.connect(state.home / "state_5.sqlite") as db:
            db.execute("CREATE TABLE threads(id TEXT,rollout_path TEXT,cwd TEXT)")
            db.execute(
                "INSERT INTO threads VALUES(?,?,?)",
                (SID, str(state.home / "missing"), str(state.target.launch_directory)),
            )
    elif kind == "corrupt-index":
        (state.home / "state_5.sqlite").write_bytes(b"not a database")
    else:
        (state.home / "sessions").symlink_to(
            state.target.launch_directory, target_is_directory=True
        )
    before = state.store.index_path.read_bytes()
    assert state.run() is False
    assert state.store.index_path.read_bytes() == before
    assert len(state.stopped) == 0


@pytest.mark.parametrize("kind", ["descriptor", "history", "native-source"])
def test_empty_finalizer_rechecks_owner_pin_and_source_during_proof(
    empty_finalizer, monkeypatch, kind
):
    state = empty_finalizer
    original = launch._fresh_session

    def changed(request, **kwargs):
        if kind == "descriptor":
            data = session.read_registration(state.target)
            session.atomic_json(state.target.path, {**data, "agent_id": "successor"})
        elif kind == "history":
            data = json.loads(state.store.index_path.read_text())
            data["generation"] += 1
            state.store.index_path.write_text(json.dumps(data))
        else:
            directory = state.home / "sessions"
            directory.mkdir()
            (directory / (SID + ".jsonl")).write_text("{}\n")
        return original(request, **kwargs)

    monkeypatch.setattr(launch, "_fresh_session", changed)
    assert state.run() is False
    assert len(state.stopped) == 0


def test_empty_final_sync_success_does_not_call_global_worker_cleanup(
    empty_finalizer, monkeypatch, capsys
):
    def failed(*args, **kwargs):
        raise GitHarnessError("test", "SECRET worker stop refused")

    monkeypatch.setattr("git_harness.processes.stop_workers", failed)
    assert empty_finalizer.run() is True
    assert not empty_finalizer.synced
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("exhausted", [False, True])
def test_empty_finalizer_shares_original_sync_budget_through_proof_and_fallback(
    empty_finalizer, monkeypatch, fake_clock, exhausted
):
    state = empty_finalizer
    observed = []

    def proof(request, *, budget, source):
        assert source is state.receipt.native
        for target in (state.store.lock_target, state.target):
            with session.mutation_lock(target, 0):
                pass  # Native IO must not hold either publication lock.
        fake_clock.advance(launch.duration(launch.DEFAULTS.timeout) + 1 if exhausted else 3)
        if exhausted:
            budget.remaining()
        observed.append(budget.remaining())
        return False

    monkeypatch.setattr(launch, "_fresh_session", proof)
    assert state.run() is False  # Ordinary source read remains a refusal in this control.
    assert len(state.stopped) == 0
    if exhausted:
        assert not state.synced and not observed
    else:
        assert len(state.synced) == 1
        assert (
            state.synced[0].timeout == observed[0] == launch.duration(launch.DEFAULTS.timeout) - 3
        )


@pytest.mark.parametrize("change", [None, "unknown", "selection", "history-pin", "foreign-source"])
def test_live_daemon_empty_prefix_needs_complete_read_and_short_final_recheck(
    empty_finalizer, workspace, monkeypatch, change
):
    from contextlib import contextmanager

    state = empty_finalizer
    native = replace(state.native, owner=replace(state.native.owner, process=identity()))
    if change == "foreign-source":
        native = replace(native, session_id=OTHER)
    receipt = replace(state.receipt, native=native, owner=native.owner)
    paths = [state.target.path, state.store.index_path, state.store.local_path]
    before = {path: path.read_bytes() for path in paths}
    observed = []
    monkeypatch.setattr(runtime, "writer_active", lambda *args: True)
    def empty(sid, cwd):
        assert (sid, cwd) == (SID, state.target.launch_directory)
        for target in (state.store.lock_target, state.target):
            with session.mutation_lock(target, 0):
                pass
        observed.append("complete-read")
        if change == "selection":
            data = session.read_registration(state.target)
            session.atomic_json(state.target.path, {**data, "codex": {"session_id": OTHER}})
        elif change == "history-pin":
            state.store.index_path.write_bytes(before[state.store.index_path] + b"\n")
        return change != "unknown"
    @contextmanager
    def connection(captured, budget, *, selected):
        assert captured is native and selected == state.target.path
        yield SimpleNamespace(empty=empty)
    monkeypatch.setattr(runtime, "connection", connection)
    result = launch.finalize(receipt, state.adapters, workspace.environment)
    assert result is (change is None)
    assert observed == ([] if change == "foreign-source" else ["complete-read"])
    assert not state.stopped
    if change is None:
        assert not state.synced
        assert all(path.read_bytes() == raw for path, raw in before.items())
    assert not state.store.snapshot().events


def test_failed_frontend_cleanup_never_removes_native_endpoint(supervisor, workspace, monkeypatch):
    state = supervisor
    monkeypatch.setattr(launch, "_wait_native", lambda child, backend: 0)
    monkeypatch.setattr(launch, "_stop", lambda *args: False)
    assert launch.run(
        state.target, workspace.work, state.environment, SID, {"codex": object()}
    ) == 5
    assert state.children[0].poll() is None and state.endpoint[0].is_symlink()
    assert state.events[-1] == "finalize"


def test_empty_handoff_cannot_replace_a_previously_verified_empty_source(ended_empty, workspace):
    import hashlib

    from git_harness.history import NativeCursor, SourceIdentity

    target, _, _ = ended_empty
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.checkpoint(
            SourceIdentity("codex", SID),
            (),
            NativeCursor("codex", SID, "fixture", 0, hashlib.sha256(b"").hexdigest()),
            initialize_source=True,
        )
    before = store.index_path.read_bytes()
    plan = launch.plan(LaunchRequest(workspace.work, target.path, workspace.environment, SID))
    assert not plan.fresh_session
    with pytest.raises(GitHarnessError):
        core_launch.prepare(
            target,
            store,
            {"codex": runtime.OwnedAdapter()},
            workspace.environment,
            None,
            2,
            preview=False,
            warning=lambda _: None,
        )
    assert store.index_path.read_bytes() == before


def test_ordinary_wait_reaps_only_own_frontend_and_preserves_backend_and_unrelated_child():
    command = [sys.executable, "-I", "-c", "import sys; sys.stdin.buffer.read()"]
    children = [subprocess.Popen(command, stdin=subprocess.PIPE) for _ in range(3)]
    tui, backend, unrelated = children
    try:
        tui.stdin.close()
        assert launch._wait_native(tui) == 0
        assert backend.poll() is None and unrelated.returncode is None
        unrelated.stdin.close()
        assert unrelated.wait(timeout=5) == 0
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=5)
            if not child.stdin.closed:
                child.stdin.close()


@pytest.mark.parametrize("operation", ["route", "snapshot", "empty-final-sync", "final-sync"])
def test_history_store_uses_supplied_environment_when_ambient_differs(
    workspace, monkeypatch, operation
):
    monkeypatch.setenv("GIT_HARNESS_HISTORY_MAX_SIZE", "64K")
    supplied = {**workspace.environment, "GIT_HARNESS_HISTORY_MAX_SIZE": "512K"}
    target = Target(workspace.work / "selected.json", workspace.work)
    session.atomic_json(
        target.path, {"agent_id": "former", "harness": "codex", "codex": {"session_id": SID}}
    )
    receipt = launch.Receipt(target, SID, RuntimeOwner("former", ProcessIdentity(42, 100)))
    stores = []

    def store(*args, **kwargs):
        value = HistoryStore(*args, **kwargs)
        stores.append(value)
        return value

    monkeypatch.setattr(launch, "HistoryStore", store)
    monkeypatch.setattr(launch, "synchronize", lambda *args: None)
    monkeypatch.setattr("git_harness.processes.stop_workers", lambda *args, **kwargs: None)
    request = LaunchRequest(workspace.work, target.path, supplied, SID)
    if operation == "route":
        native = NativeSession("codex", SID, workspace.work)
        native = replace(
            native, history_context=read_context.encode(native, Path(supplied["CODEX_HOME"]))
        )
        monkeypatch.setattr(launch, "retained_native_sessions", lambda *args: (native,))
        assert launch._route(request)[0] == workspace.work
    elif operation == "snapshot":
        assert launch._fresh_session(request) is False
    elif operation == "empty-final-sync":
        assert launch._empty_final_sync(receipt, {}, supplied, Budget(1)) is False
    else:
        monkeypatch.setattr(launch, "_empty_final_sync", lambda *args: False)
        assert launch.finalize(receipt, {}, supplied) is True
    assert stores and all(store.environment.history_max_size == 512 * 1024 for store in stores)
    assert all(store.target == target for store in stores)


def test_requested_root_survives_auxiliary_title_inventory(workspace):
    calls = []

    def selected(sid, cwd):
        calls.append(sid)
        assert sid == SID
        return row(cwd)

    client = SimpleNamespace(loaded=lambda: (OTHER, SID), thread=selected)
    assert owned.root(client, workspace.work, SID).session_id == SID
    assert calls == [SID]


@pytest.mark.parametrize("change", [None, "endpoint", "home", "arguments", "uid"])
@pytest.mark.parametrize("flags", [(), ("--analytics-default-enabled", "--managed-daemon")])
def test_shared_server_requires_exact_private_profile_and_socket_identity(
    workspace, monkeypatch, change, flags
):
    home = Path(workspace.environment["CODEX_HOME"])
    endpoint = home / "app-server-control/app-server-control.sock"
    binary = workspace.bin / "fake-native"
    binary.write_text("synthetic native path; never executed")
    native = identity()
    facts = [
        native,
        os.getuid(),
        binary,
        (str(binary), "app-server", "--listen", "unix://", *flags),
        workspace.root,
        workspace.environment,
    ]
    if change == "endpoint":
        endpoint = workspace.work / "different.sock"
    elif change == "home":
        facts[5] = {**workspace.environment, "CODEX_HOME": str(workspace.root)}
    elif change == "arguments":
        facts[3] += ("--unknown",)
    elif change == "uid":
        facts[1] += 1
    monkeypatch.setattr(registration, "_snapshot", lambda process: tuple(facts))
    checked = []
    monkeypatch.setattr(owned, "endpoint_identity", lambda path: checked.append(path))
    monkeypatch.setattr(owned, "executable", lambda *args: binary)
    if change:
        with pytest.raises(api.APIError):
            owned.server(native, endpoint, workspace.work, home, Budget(1))
        assert checked == []
    else:
        owned.server(
            native,
            endpoint,
            workspace.work,
            home,
            Budget(1),
            selected=workspace.work / "explicit.json",
        )
        assert checked == [endpoint]


def test_finalizer_serializes_nonempty_snapshot_after_same_owner_timer_commit(
    workspace, processes, monkeypatch
):
    """Real worker.finish can checkpoint the resumed turn before finalizer locks."""
    from contextlib import contextmanager

    from git_harness.history import (
        EventKind,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
        SyncRequest,
        synchronize,
    )
    from git_harness.processes import WorkerSession, WorkerSpec
    from tests.support.history_harness import HistoryHarness

    adapter = HistoryHarness("codex", workspace.root / "timer-native")
    events = tuple(
        PortableEvent(
            str(i),
            Provenance("codex", SID, i),
            EventKind.MESSAGE,
            MessageContent(text),
            Role.USER if i % 2 == 0 else Role.ASSISTANT,
        )
        for i, text in enumerate(("initial", "initial reply", "resumed", "resumed reply"))
    )
    adapter.create(SID, events[:2])
    adapter.active.add(SID)
    child = processes.spawn(
        [sys.executable, "-I", "-c", "import sys; print('ready',flush=True); sys.stdin.read()"],
        stdin=subprocess.PIPE,
    )
    assert child.stdout.readline() == b"ready\n"
    target = Target(workspace.work / "timer-target.json", workspace.work)
    native = NativeSession(
        "codex",
        SID,
        workspace.work,
        owner=RuntimeOwner("", ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())),
    )
    native = replace(
        native,
        history_context=read_context.encode(native, Path(workspace.environment["CODEX_HOME"])),
    )
    register(target, native, adapter, 1)
    data = session.read_registration(target)
    native = replace(native, owner=replace(native.owner, agent_id=data["agent_id"]))
    adapters = {"codex": adapter}
    monkeypatch.setattr(session, "current_session", lambda *a, **kw: native)
    with monkeypatch.context() as environment:
        environment.setattr(os, "environ", workspace.environment)
        worker = WorkerSession(
            WorkerSpec(target, "timers", native.owner, {}, ("timer",), native=native),
            adapters,
            1,
            None,
        )
    assert worker.check().available is True
    child.stdin.close()
    child.stdin = None
    child.wait()
    adapter.active.clear()
    with pytest.raises(GitHarnessError, match="owner changed"):
        worker.check_owner()
    store = HistoryStore(target)
    synchronize(store, adapters, workspace.environment, SyncRequest(1, enable=True))
    initial = store.snapshot()
    assert len(initial.events) == 2
    adapter.append(SID, events[2])
    adapter.append(SID, events[3])
    go, committed = threading.Event(), threading.Event()
    errors = []

    def timer_finish():
        try:
            assert go.wait(15), "finalizer never reached history lock"
            worker.finish()
            assert len(store.snapshot().events) == 4
        except BaseException as error:
            errors.append(error)
        finally:
            committed.set()

    timer = threading.Thread(target=timer_finish)
    original_lock = session.mutation_lock
    finalizer_thread = threading.current_thread()
    reached = []

    @contextmanager
    def before_first_history_lock(selected, timeout=15):
        if (
            threading.current_thread() is finalizer_thread
            and selected.path == store.lock_target.path
            and not reached
        ):
            reached.append(True)
            go.set()
            assert committed.wait(15), "same-owner final checkpoint did not finish"
            assert not errors
        with original_lock(selected, timeout):
            yield

    monkeypatch.setattr(session, "mutation_lock", before_first_history_lock)
    monkeypatch.setattr(launch, "mutation_lock", before_first_history_lock)
    timer.start()
    try:
        actual = launch.finalize(
            launch.Receipt(target, SID, native.owner), adapters, workspace.environment
        )
    finally:
        go.set()
        timer.join(15)
    assert not timer.is_alive() and not errors and reached == [True]
    assert actual is True
    final = store.snapshot()
    assert [event.content.text for event in final.events] == [
        event.content.text for event in events
    ]
    assert final.events[:2] == initial.events
    assert session.read_registration(target) == data


@pytest.mark.parametrize("alias_kind", ["plain", "wrong-link", "correct-link"])
def test_alias_validation_precedes_missing_physical_endpoint(
    protected_directory, tmp_path, alias_kind
):
    alias = tmp_path / "control.sock"
    physical = owned._physical(alias)
    assert not physical.exists()
    if alias_kind == "plain":
        alias.touch()
    else:
        alias.symlink_to(physical if alias_kind == "correct-link" else tmp_path / "other-missing")
    if alias_kind == "correct-link":
        with pytest.raises(FileNotFoundError):
            owned.endpoint_identity(alias)
    else:
        with pytest.raises(api.APIError, match="alias is unverified"):
            owned.endpoint_identity(alias)
    assert alias.exists() if alias_kind == "plain" else alias.is_symlink()


@pytest.mark.parametrize("change", ["none", "exited", "birth", "unverified"])
def test_remote_tui_discovery_never_uses_or_replaces_backend_owner(workspace, monkeypatch, change):
    from git_harness.tmux import TmuxTransport

    backend = ProcessIdentity(200, 10)
    visible = ProcessIdentity(201, 20)
    native = owned.native(
        row(workspace.work), workspace.work / "control.sock", backend, workspace.root
    )
    tui = SimpleNamespace(pid=201, poll=lambda: 0 if change == "exited" else None)
    identities = iter([visible, ProcessIdentity(201, 21) if change == "birth" else visible])
    monkeypatch.setattr(launch, "_identity", lambda child: next(identities))
    calls = []

    def discover(self, candidate, environment, timeout):
        assert (
            candidate.owner.process == visible
            and candidate.owner.agent_id == native.owner.agent_id
            and candidate.session_id == native.session_id
        )
        assert candidate.endpoints == native.endpoints
        calls.append(candidate)
        return (
            {}
            if change == "unverified"
            else {"tmux_pane_id": "%8", "tmux_socket": "/private/new.sock"}
        )

    monkeypatch.setattr(TmuxTransport, "discover_current", discover)
    result = launch._visible_endpoints(native, tui, {}, Budget(2))
    assert bool(result) is (change == "none")
    assert native.owner.process == backend and "tmux_pane_id" not in native.endpoints
    assert len(calls) == (0 if change == "exited" else 1)


def test_real_owned_pty_association_uses_visible_child_not_headless_backend(
    workspace, processes, monkeypatch
):
    import pty
    import select
    from contextlib import suppress

    from git_harness.tmux import TmuxTransport

    backend = processes.spawn(
        [sys.executable, "-I", "-c", "import signal;print('ready',flush=True);signal.pause()"],
        stdin=subprocess.DEVNULL,
    )
    assert backend.stdout.readline() == b"ready\n"
    backend_id = ProcessIdentity(backend.pid, psutil.Process(backend.pid).create_time())
    native = owned.native(
        row(workspace.work), workspace.work / "control.sock", backend_id, workspace.root
    )
    pid, master = pty.fork()
    if pid == 0:
        os.write(1, (os.ttyname(0) + "\n").encode())
        os.read(0, 1024)
        os._exit(0)
    ended = False
    try:
        assert select.select([master], [], [], 10)[0]
        tty = os.read(master, 1024).decode().strip()
        tui = SimpleNamespace(pid=pid, poll=lambda: None)

        def observed(self, socket, args, timeout, **kwargs):
            if args[-1] == "#{socket_path}":
                return "/private/owned-test.sock\n"
            return f"%7\t{pid}\t0\t0\t0\t{tty}\t/private/owned-test.sock\n"

        monkeypatch.setattr(TmuxTransport, "_run", observed)
        environment = {"TMUX_PANE": "%7"}
        assert TmuxTransport().discover_current(native, environment, 2) == {}
        assert launch._visible_endpoints(native, tui, environment, Budget(2)) == {
            "tmux_pane_id": "%7",
            "tmux_socket": "/private/owned-test.sock",
        }
        assert native.owner.process == backend_id and native.endpoints == {
            "socket": str(workspace.work / "control.sock")
        }
        os.write(master, b"done\n")
        waited, status = os.waitpid(pid, 0)
        ended = True
        assert waited == pid and os.waitstatus_to_exitcode(status) == 0
    finally:
        if not ended:
            with suppress(ProcessLookupError):
                os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
        os.close(master)
