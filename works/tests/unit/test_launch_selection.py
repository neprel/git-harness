"""Native-current startup observation and a single live-session choice, without Native clients."""

import os
import select
import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import launch, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Capability, DiscoverResult, Unsupported
from git_harness.processes import ProcessIdentity

pytestmark = pytest.mark.unit


@pytest.fixture
def sdk(workspace, processes, monkeypatch):
    child = processes.spawn(
        [
            sys.executable,
            "-c",
            "import sys; print('ready',flush=True); sys.stdin.read()",
        ],
        stdin=subprocess.PIPE,
    )
    assert select.select([child.stdout], [], [], 3)[0]
    assert child.stdout.readline() == b"ready\n"
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    target = session.Target(workspace.work / "chosen.json", workspace.work)
    native = session.NativeSession(
        "fixture",
        "new-SID",
        workspace.work,
        {"socket": "/synthetic/current.sock"},
        owner=session.RuntimeOwner("", identity),
        history_context='{"origin":"synthetic SDK"}',
    )
    requests = []

    def discover(request):
        requests.append(request)
        if request.launch_process is not None:
            assert request.launch_process == identity and request.session_id is None
            assert request.registration_path == target.path
        else:
            assert request.session_id == native.session_id
            assert request.endpoints["socket"] == native.endpoints["socket"]
        return DiscoverResult(native, ("synthetic SDK for actual owned Python process",))

    adapter = SimpleNamespace(name="fixture", discover=discover)
    return SimpleNamespace(
        child=child,
        identity=identity,
        target=target,
        native=native,
        adapter=adapter,
        requests=requests,
    )


def observe(case, before=None, sid=None):
    return launch.wait_registration(
        case.target,
        before,
        SimpleNamespace(harness="fixture", session_id=sid),
        case.child,
        case.identity,
        adapters={"fixture": case.adapter},
        environment={},
        timeout=1,
    )


def test_actual_child_sdk_discovery_publishes_without_private_launch_or_owner_record(sdk):
    native = observe(sdk)
    data = session.read_registration(sdk.target)
    assert native.session_id == "new-SID" and native.owner.process == sdk.identity
    assert native.owner.agent_id == data["agent_id"]
    assert sdk.requests[0].launch_process == sdk.identity
    assert sdk.requests[-1].launch_process is None  # Fresh selected Native readback.
    assert not (sdk.target.runtime_directory / "owners.json").exists()
    assert not (sdk.target.runtime_directory / "launch.json").exists()


def test_helper_already_published_same_child_is_captured_without_republication(sdk):
    session.register(sdk.target, sdk.native, sdk.adapter, 1)
    before = sdk.target.path.read_bytes()
    observed = observe(sdk)
    assert observed.owner.process == sdk.identity
    assert sdk.target.path.read_bytes() == before
    assert len(sdk.requests) == 1 and sdk.requests[0].launch_process is None


@pytest.mark.parametrize("transient", ["unsupported", "read-error"])
def test_own_callback_publication_waits_for_actual_same_child_sdk_readiness(
    sdk, transient, monkeypatch
):
    from git_harness import triggers
    from git_harness.cli import build_parser
    from git_harness.harnesses.base import LaunchPlan
    from git_harness.history import (
        EventKind,
        HistoryStore,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
    )
    from git_harness.options import trigger_definition
    from tests.support.history_harness import HistoryHarness

    adapter = HistoryHarness("fixture", sdk.target.launch_directory / "native")
    adapter.create(
        "new-SID",
        (
            PortableEvent(
                "fixture",
                Provenance("fixture", "native", 0),
                EventKind.MESSAGE,
                MessageContent("managed completed input"),
                Role.USER,
            ),
        ),
    )
    discover = sdk.adapter.discover
    attempts, calls = [], []

    def pending_then_current(request):
        attempts.append(request)
        if len(attempts) <= 2:
            if transient == "read-error":
                raise OSError("SDK initialization is pending")
            return Unsupported(Capability.DISCOVER, "SDK initialization is pending")
        if request.launch_process is not None and request.session_id is not None:
            assert request.launch_process == sdk.identity
            assert request.session_id == sdk.native.session_id
            assert request.endpoints == sdk.native.endpoints
            return DiscoverResult(sdk.native, ("actual owned Python process; synthetic SDK",))
        return discover(request)

    adapter.discover = pending_then_current
    before = session.register(sdk.target, replace(sdk.native, session_id="before"), adapter, 1)
    args = build_parser().parse_args(["timer", "--every", "1h", "--name", "named", "--save"])
    configuration = trigger_definition(args, "timers", sdk.target.launch_directory)
    before["triggers"] = {"timers": {"named": configuration}}
    session.atomic_json(sdk.target.path, before)
    store = HistoryStore(sdk.target)
    store.enable()
    prepared = launch.PreparedLaunch(
        "fixture",
        None,
        LaunchPlan(("synthetic",), sdk.target.launch_directory, {}, fresh_session=True),
        history_pin=store.pin(),
    )
    monkeypatch.setattr(launch, "prepare", lambda *a, **kw: (before, prepared))
    published = []

    monkeypatch.setattr(launch.subprocess, "Popen", lambda *a, **kw: sdk.child)
    actual_wait = launch.wait_registration

    def callback_before_observation(*args, **kwargs):
        session.register(sdk.target, sdk.native, adapter, 1)
        published.append(sdk.target.path.read_bytes())
        return actual_wait(*args, **kwargs)

    monkeypatch.setattr(launch, "wait_registration", callback_before_observation)
    handle = object()

    def restore(target, captured, child, *, warning, created):
        assert target == sdk.target and child is sdk.child and len(attempts) == 3
        assert captured.owner.process == sdk.identity and captured.session_id == "new-SID"
        calls.append("restore-actual-recipient")
        created.append(handle)

    monkeypatch.setattr(triggers, "restore", restore)

    def wait(child, checkpoint, *, warning):
        assert calls == ["restore-actual-recipient"]
        checkpoint()  # Actual managed discovery/read/publication, without public sync.
        assert [event.content.text for event in store.snapshot().events] == [
            "managed completed input"
        ]
        assert adapter.reads and adapter.reads[-1].session.owner.process == sdk.identity
        calls.append("managed-published")
        child.stdin.close()
        child.stdin = None
        return child.wait(timeout=2)

    monkeypatch.setattr(launch, "wait_with_checkpoints", wait)

    def stop(target, created, timeout):
        assert target == sdk.target and created == [handle] and sdk.child.poll() == 0
        calls.append("exact-created-cleanup")

    monkeypatch.setattr("git_harness.processes.stop_captured_workers", stop)
    warnings = []
    assert (
        launch.interactive(
            sdk.target, store, {"fixture": adapter}, {}, "fixture", 1, warning=warnings.append
        )
        == 0
    )
    assert sdk.target.path.read_bytes() == published[0] and not warnings
    assert calls == ["restore-actual-recipient", "managed-published", "exact-created-cleanup"]
    assert len(store.snapshot().events) == 1


@pytest.mark.parametrize("published", [False, True])
def test_remote_frontend_association_keeps_distinct_backend_owner(sdk, monkeypatch, published):
    backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    sdk.native = replace(sdk.native, owner=session.RuntimeOwner("", backend))

    def discover(request):
        return DiscoverResult(
            sdk.native,
            ("actual owned Python frontend",),
            sdk.identity if request.launch_process is not None else None,
        )

    sdk.adapter.discover = discover
    if published:
        session.register(sdk.target, sdk.native, sdk.adapter, 1)
        before = sdk.target.path.read_bytes()
        monkeypatch.setattr(session, "register", lambda *a, **kw: pytest.fail("republished"))
    observed = observe(sdk)
    assert observed.owner.process == backend and observed.owner.process != sdk.identity
    assert observed.session_id == sdk.native.session_id
    if published:
        assert sdk.target.path.read_bytes() == before
    assert not (sdk.target.runtime_directory / "owners.json").exists()
    assert not (sdk.target.runtime_directory / "launch.json").exists()


def test_foreign_frontend_cannot_borrow_same_backend_selection(sdk, monkeypatch):
    backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    native = replace(sdk.native, owner=session.RuntimeOwner("", backend))

    def discover(request):
        sdk.child.stdin.close()
        sdk.child.stdin = None
        return DiscoverResult(native, ("foreign frontend",), backend)

    sdk.adapter.discover = discover
    monkeypatch.setattr(session, "register", lambda *a, **kw: pytest.fail("foreign publication"))
    assert observe(sdk) is None and not sdk.target.path.exists()


def test_child_exit_before_confirmation_never_fabricates_native_identity(sdk):
    sdk.child.stdin.close()
    sdk.child.stdin = None
    sdk.child.wait(timeout=2)
    assert observe(sdk) is None and sdk.requests == []
    assert not sdk.target.path.exists()


def test_new_explicit_selection_supersedes_waiting_parent_without_reselection(sdk, processes):
    before = session.register(sdk.target, sdk.native, sdk.adapter, 1)
    other = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    identity = ProcessIdentity(other.pid, psutil.Process(other.pid).create_time())
    successor = replace(
        sdk.native,
        session_id="successor",
        owner=session.RuntimeOwner("", identity),
        endpoints={"socket": "/synthetic/successor.sock"},
    )
    newer = session.register(sdk.target, successor, sdk.adapter, 1)
    sdk.adapter.discover = lambda request: DiscoverResult(successor, ("synthetic other live view",))
    assert observe(sdk, before) is None
    assert session.read_registration(sdk.target) == newer and sdk.child.poll() is None


def test_foreign_selection_during_own_child_discovery_is_never_republished(sdk, processes):
    other = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    successor = replace(
        sdk.native,
        session_id="successor",
        owner=session.RuntimeOwner(
            "", ProcessIdentity(other.pid, psutil.Process(other.pid).create_time())
        ),
        endpoints={"socket": "/synthetic/successor.sock"},
    )
    newer = session.register(sdk.target, successor, sdk.adapter, 1)
    sdk.target.path.unlink()
    reads = []

    def discover(request):
        reads.append(request)
        if len(reads) == 1:
            session.atomic_json(sdk.target.path, newer)
        native = successor if request.launch_process is None else sdk.native
        return DiscoverResult(native, ("actual owned Python recipient",))

    sdk.adapter.discover = discover
    assert observe(sdk) is None
    assert session.read_registration(sdk.target) == newer and sdk.child.poll() is None
    assert len(reads) == 3


@pytest.mark.parametrize("change", ["process", "sid", "cwd", "harness", "unknown"])
def test_wrong_or_unconfirmed_child_observation_cannot_publish(sdk, monkeypatch, change):
    native = sdk.native
    if change == "process":
        native = replace(
            native,
            owner=session.RuntimeOwner(
                "", ProcessIdentity(os.getpid(), psutil.Process().create_time())
            ),
        )
    elif change == "sid":
        native = replace(native, session_id="wrong")
    elif change == "cwd":
        native = replace(native, launch_directory=sdk.target.launch_directory.parent)
    elif change == "harness":
        native = replace(native, harness="other")

    def discover(request):
        sdk.child.stdin.close()
        sdk.child.stdin = None
        return (
            Unsupported(Capability.DISCOVER, "pending")
            if change == "unknown"
            else DiscoverResult(native, ("synthetic changed context",))
        )

    sdk.adapter.discover = discover
    monkeypatch.setattr(session, "register", lambda *a, **kw: pytest.fail("invalid publication"))
    assert observe(sdk, sid="new-SID" if change == "sid" else None) is None
    assert not sdk.target.path.exists()


@pytest.fixture
def selected(tmp_path, monkeypatch):
    target = session.Target(tmp_path.resolve() / "chosen.json", tmp_path.resolve())
    data = {"agent_id": "logical", "harness": "fixture", "fixture": {"session_id": "A"}}
    session.atomic_json(target.path, data)
    native = session.NativeSession("fixture", "A", target.launch_directory)
    monkeypatch.setattr(session, "current_session", lambda *a, **kw: native)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    return target


@pytest.mark.parametrize(
    "answer,expected",
    [
        ("y", True),
        ("YES", True),
        ("", False),
        ("no", False),
    ],
)
def test_exactly_one_current_native_choice_leaves_files_unchanged(
    selected,
    monkeypatch,
    answer,
    expected,
):
    original = selected.path.read_bytes()
    prompts = []

    def choose(prompt):
        prompts.append(prompt)
        return answer

    monkeypatch.setattr("builtins.input", choose)
    assert launch.confirm_running(selected, {}, {}, 1) is expected
    assert len(prompts) == 1 and selected.path.read_bytes() == original
    assert not selected.runtime_directory.exists()


def test_confirmed_current_native_without_terminal_refuses_without_takeover(selected, monkeypatch):
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    monkeypatch.setattr("builtins.input", lambda *a: pytest.fail("noninteractive prompt"))
    with pytest.raises(GitHarnessError, match="already open"):
        launch.confirm_running(selected, {}, {}, 1)


def test_unknown_old_addressing_does_not_prompt_or_veto_run(selected, monkeypatch):
    def unknown(*args, **kwargs):
        raise GitHarnessError("native_unavailable", "synthetic unconfirmed old address")

    monkeypatch.setattr(session, "current_session", unknown)
    monkeypatch.setattr("builtins.input", lambda *a: pytest.fail("unknown prompted"))
    assert launch.confirm_running(selected, {}, {}, 1) is True


def test_choice_does_not_adopt_new_selection_while_user_answers(selected, monkeypatch):
    def choose(prompt):
        data = session.read_registration(selected)
        session.atomic_json(selected.path, {**data, "fixture": {"session_id": "B"}})
        return "yes"

    monkeypatch.setattr("builtins.input", choose)
    with pytest.raises(GitHarnessError, match="changed during choice"):
        launch.confirm_running(selected, {}, {}, 1)
    assert session.read_registration(selected)["fixture"]["session_id"] == "B"


def test_expired_discovery_budget_never_starts_another_publication(sdk, monkeypatch, fake_clock):
    from git_harness import runtime

    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=fake_clock.monotonic))

    def slow(request):
        fake_clock.advance(2)
        sdk.child.stdin.close()
        sdk.child.stdin = None
        return DiscoverResult(sdk.native, ("synthetic complete but expired SDK read",))

    sdk.adapter.discover = slow
    monkeypatch.setattr(session, "register", lambda *a, **kw: pytest.fail("expired publication"))
    assert observe(sdk) is None and not sdk.target.path.exists()


def test_cancel_happens_before_configuration_or_history_operations(tmp_path, monkeypatch):
    from git_harness.commands import run
    from git_harness.defaults import Environment

    target = session.Target(tmp_path.resolve() / "chosen.json", tmp_path.resolve())
    monkeypatch.setattr(run, "resolve_target", lambda *a, **kw: target)
    monkeypatch.setattr(run, "confirm_running", lambda *a: False)
    monkeypatch.setattr(
        run, "configure_selected", lambda *a, **kw: pytest.fail("cancel configured")
    )
    monkeypatch.setattr(run, "interactive", lambda *a, **kw: pytest.fail("cancel launched"))
    monkeypatch.setattr(run, "run_with_diagnostics", lambda target, operation, **kw: operation())
    args = SimpleNamespace(
        target=".",
        launch_directory=tmp_path,
        environment=Environment.from_environ({}),
        harness="claude",
        print_only=False,
        timeout=1,
        verbose=False,
    )
    before = set(tmp_path.iterdir())
    assert run.RunCommand().execute(args) == 0
    assert set(tmp_path.iterdir()) == before


def test_pending_real_endpoint_waits_for_native_sid_without_placeholder(sdk, monkeypatch):
    from git_harness.harnesses.antigravity.addressing import pin

    sid = "11111111-1111-4111-8111-111111111111"
    before = pin(sdk.target, "localhost:12345", timeout=1)
    native = replace(
        sdk.native,
        harness="antigravity",
        session_id=sid,
        endpoints={"api_address": "localhost:12345"},
    )
    requests = []

    def discover(request):
        requests.append(request)
        if request.session_id is None:
            return Unsupported(Capability.DISCOVER, "Native has not supplied its SID")
        assert request.session_id == sid
        return DiscoverResult(native, ("synthetic SDK for actual owned Python child",))

    adapter = SimpleNamespace(name="antigravity", discover=discover)
    original = sdk.child.wait
    published = []

    def wait(*args, **kwargs):
        if not published:
            data = {**before, "antigravity": {**before["antigravity"], "session_id": sid}}
            session.atomic_json(sdk.target.path, data)
            published.append(data)
            raise subprocess.TimeoutExpired("fixture publication", kwargs.get("timeout"))
        return original(*args, **kwargs)

    monkeypatch.setattr(sdk.child, "wait", wait)
    result = launch.wait_registration(
        sdk.target,
        before,
        SimpleNamespace(harness="antigravity", session_id=None),
        sdk.child,
        sdk.identity,
        adapters={"antigravity": adapter},
        environment={},
        timeout=1,
    )
    assert result.session_id == sid and result.owner.process == sdk.identity
    assert requests[0].session_id is None and requests[-1].session_id == sid
    assert session.read_registration(sdk.target) == published[0]


@pytest.mark.parametrize("mode", ["active", "inactive", "observer-error", "keyboard"])
def test_capture_diagnostic_uses_natural_run_stream_without_extra_native_calls(
    sdk, monkeypatch, capsys, mode
):
    from git_harness import diagnostics
    from git_harness.cli import main
    from git_harness.commands import run
    from git_harness.errors import ExitCode

    requests = []
    secret = "PRIVATE-NATIVE-SID-BODY-" + str(sdk.target.path)

    def rejected(request):
        requests.append(request)
        if mode == "keyboard" and len(requests) == 1:
            raise KeyboardInterrupt
        sdk.child.stdin.close()
        sdk.child.stdin = None
        sdk.child.wait(timeout=3)
        raise PermissionError(13, secret)

    sdk.adapter.discover = rejected

    def operation(*args, **kwargs):
        assert observe(sdk) is None
        return ExitCode.UNCERTAIN

    if mode == "inactive":
        assert operation() == ExitCode.UNCERTAIN
    else:
        monkeypatch.setattr(
            run,
            "configure_selected",
            lambda *a, **k: SimpleNamespace(setup_actions=(), warnings=()),
        )
        monkeypatch.setattr(run, "interactive", operation)
        if mode == "observer-error":

            def failed_observer(*args, **kwargs):
                raise RuntimeError(secret)

            monkeypatch.setattr(diagnostics, "warn", failed_observer)
        assert (
            main(["run", "--harness", "opencode", "--target", str(sdk.target.path)])
            == ExitCode.UNCERTAIN
        )
    assert len(requests) == (2 if mode == "keyboard" else 1)
    assert sdk.child.poll() == 0 and not sdk.target.path.exists()
    path = sdk.target.path.parent / "diagnostics.log"
    if mode == "inactive":
        assert not path.exists()
    elif mode == "observer-error":
        assert path.read_text() == ""
    else:
        text = path.read_text()
        assert text.count("capture unconfirmed [child_ended]") == 1
        assert text.count("exception_class=PermissionError") == 1
        assert "exception_errno=13" in text
        assert "exception_file=launch.py" in text
        assert "exception_function=wait_registration" in text
        assert secret not in text and str(sdk.target.path) not in text
        assert sdk.native.session_id not in text and sdk.native.endpoints["socket"] not in text
        assert "KeyboardInterrupt" not in text
    assert not (sdk.target.runtime_directory).exists()
    captured = capsys.readouterr()
    assert captured.out == captured.err == ""
