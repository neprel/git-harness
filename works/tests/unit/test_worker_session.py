"""Trigger availability budgets and common admission policy with a fake adapter."""

from dataclasses import replace

import psutil
import pytest

from git_harness.delivery import DeliveryResult, DeliveryStatus
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import (
    Activity,
    Capability,
    DiscoverResult,
    ProbeResult,
    Unsupported,
)
from git_harness.processes import ProcessIdentity, WorkerSession, WorkerSpec
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def monitor(workspace, fake_harness, fake_clock):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    register(
        target, NativeSession("fake", "native-A", workspace.work, owner=owner), fake_harness, 1
    )
    owner = replace(owner, agent_id=read_registration(target)["agent_id"])
    native = NativeSession("fake", "native-A", workspace.work, owner=owner)
    fake_harness.discover = lambda request: DiscoverResult(
        native, ("actual fake Native association",)
    )
    spec = WorkerSpec(
        target, "timers", owner, {}, ("git-harness", "timer", "--every", "1m"), native=native
    )
    return WorkerSession(spec, {"fake": fake_harness}, 1, 600, clock=fake_clock.monotonic)


def state(available, status=Activity.IDLE, safe_queue=False):
    return ProbeResult(available, status, "synthetic state", safe_queue=safe_queue)


def test_default_offline_budget_uses_continuous_monotonic_time(monitor, fake_harness, fake_clock):
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.check()
    fake_clock.advance(599)
    fake_clock.jump_wall(-86400)
    monitor.check()
    fake_clock.advance(1)
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 3


@pytest.mark.parametrize("available", [True, None])
def test_reachable_or_unknown_breaks_confirmed_offline_budget(
    monitor, fake_harness, fake_clock, available
):
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.check()
    fake_clock.advance(599)
    fake_harness.probe = lambda _: state(available)
    monitor.check()
    assert monitor.offline_since is None
    fake_clock.advance(1000)
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.check()
    assert monitor.offline_since == fake_clock.monotonic()


def test_zero_and_never_offline_timeout(monitor, fake_harness, fake_clock):
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.unavailable_timeout = 0
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 3
    monitor.unavailable_timeout = None
    fake_clock.advance(100000)
    monitor.check()


@pytest.mark.parametrize("status", [Activity.BUSY, Activity.WAITING])
def test_busy_or_waiting_defers_until_queue_safety_is_verified(monitor, fake_harness, status):
    fake_harness.probe = lambda _: state(True, status)
    assert monitor.send("pending").status == DeliveryStatus.DEFERRED
    assert fake_harness.sent == []
    fake_harness.probe = lambda _: state(True, status, safe_queue=True)
    assert monitor.send("pending").status == DeliveryStatus.ACCEPTED
    assert fake_harness.sent == ["pending"]


def test_failed_or_unknown_probe_defers_without_counting_offline(monitor, fake_harness):
    def broken(_):
        raise OSError("synthetic endpoint failure")

    fake_harness.probe = broken
    assert monitor.check().available is None
    assert monitor.send("pending").status == DeliveryStatus.DEFERRED
    assert monitor.offline_since is None and fake_harness.sent == []


@pytest.mark.parametrize(
    "status,code", [(DeliveryStatus.UNCERTAIN, 5), (DeliveryStatus.UNSUPPORTED, 4)]
)
def test_uncertain_and_unsupported_delivery_exit_without_automatic_retry(
    monitor, fake_harness, status, code
):
    calls = []

    def send(request):
        calls.append(request.message)
        return DeliveryResult(status, "synthetic admission")

    fake_harness.send = send
    with pytest.raises(GitHarnessError) as error:
        monitor.send("one payload")
    assert error.value.exit_code == code and calls == ["one payload"]


def test_race_to_offline_before_transport_does_not_send(monitor, fake_harness):
    responses = iter([state(True), state(False, Activity.OFFLINE)])
    fake_harness.probe = lambda _: next(responses)
    monitor.unavailable_timeout = 0
    with pytest.raises(GitHarnessError) as error:
        monitor.send("pending")
    assert error.value.exit_code == 3 and fake_harness.sent == []


@pytest.mark.parametrize("removed", [True, False])
def test_removed_or_changed_owner_exits_before_admission(monitor, fake_harness, removed):
    target = monitor.spec.target
    if removed:
        target.path.unlink()
    else:
        data = read_registration(target)
        data["agent_id"] = "different-owner"
        atomic_json(target.path, data)
    with pytest.raises(GitHarnessError) as error:
        monitor.send("pending")
    assert error.value.exit_code == 6 and fake_harness.sent == []


def test_owner_change_during_probe_prevents_send(monitor, fake_harness):
    def change(_):
        monitor.spec.target.path.unlink()
        return state(True)

    fake_harness.probe = change
    with pytest.raises(GitHarnessError) as error:
        monitor.send("pending")
    assert error.value.exit_code == 6 and fake_harness.sent == []


def test_missing_or_unsupported_adapter_is_explicit(monitor, fake_harness):
    fake_harness.probe = lambda _: Unsupported(Capability.PROBE, "not implemented")
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 4
    monitor.adapters = {}
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 4


@pytest.mark.parametrize("ending", ["normal", "sigterm", "other_exit", "sigterm_cleanup"])
def test_only_explicit_sigterm_skips_duplicate_owner_ended_checkpoint(monitor, monkeypatch, ending):
    import signal

    from git_harness import history, processes, session

    monitor.check()
    assert monitor._source is not None
    monitor._owner_ended = True
    monkeypatch.setattr(session, "process_alive", lambda process: False)
    calls = []
    monkeypatch.setattr(
        history, "synchronize", lambda *args, **kwargs: calls.append((args, kwargs))
    )

    def finish():
        try:
            if ending.startswith("sigterm"):
                try:
                    processes._terminate_worker(signal.SIGTERM, None)
                finally:
                    if ending == "sigterm_cleanup":
                        raise OSError("cleanup failure")
            if ending == "other_exit":
                raise SystemExit(7)
        finally:
            monitor.finish()

    if ending == "normal":
        finish()
    else:
        with pytest.raises(OSError if ending == "sigterm_cleanup" else SystemExit) as error:
            finish()
        if ending != "sigterm_cleanup":
            assert error.value.code == (0 if ending == "sigterm" else 7)
    assert len(calls) == (0 if ending.startswith("sigterm") else 1)
    assert monitor._source is None
    monitor.finish()
    assert len(calls) == (0 if ending.startswith("sigterm") else 1)


@pytest.mark.parametrize("kind", ["timer", "watcher"])
@pytest.mark.parametrize("terminated", [False, True])
def test_timer_and_watcher_finally_keep_normal_checkpoint_but_skip_sigterm_duplicate(
    monitor, workspace, fake_harness, monkeypatch, kind, terminated
):
    import signal

    from git_harness import history, processes, session
    from git_harness.cli import build_parser
    from git_harness.commands import timer, watcher
    from git_harness.defaults import Environment
    from git_harness.harnesses import HARNESSES

    module = timer if kind == "timer" else watcher
    command = timer.TimerCommand() if kind == "timer" else watcher.WatcherCommand()
    application = [
        kind,
        *(["--every", "1m"] if kind == "timer" else ["--path", "tasks/**"]),
        "--target",
        str(monitor.spec.target.path),
        "--quiet",
    ]
    args = build_parser().parse_args(application)
    args.application_arguments = tuple(application)
    args.environment = Environment.from_environ(workspace.environment)
    args.launch_directory = workspace.work
    monkeypatch.setitem(HARNESSES, "fake", fake_harness)
    monitor.check()
    monkeypatch.setattr(module, "WorkerSession", lambda *args: monitor)
    calls = []
    monkeypatch.setattr(
        history, "synchronize", lambda *args, **kwargs: calls.append((args, kwargs))
    )

    def foreground(*args, **kwargs):
        monitor._owner_ended = True
        monkeypatch.setattr(session, "process_alive", lambda process: False)
        if terminated:
            processes._terminate_worker(signal.SIGTERM, None)

    monkeypatch.setattr(module, "run_foreground", foreground)
    if terminated:
        with pytest.raises(processes._WorkerTerminated):
            command.execute(args)
    else:
        assert command.execute(args) == 0
    assert len(calls) == (0 if terminated else 1)
    assert monitor._source is None


def test_unknown_native_process_keeps_pending_worker_without_counting_offline(
    monitor,
    monkeypatch,
    fake_harness,
):
    from git_harness import session

    monkeypatch.setattr(session, "process_alive", lambda process: None)
    assert monitor.check().available is None
    assert monitor.offline_since is None
    assert monitor.send("pending").status is DeliveryStatus.DEFERRED
    assert fake_harness.sent == []


@pytest.mark.parametrize("kind", ["timer", "watcher"])
def test_completed_trigger_clears_pending_and_logs_before_late_selection_refusal(
    monitor,
    fake_harness,
    fake_clock,
    workspace,
    capsys,
    kind,
):
    from watchdog.events import FileCreatedEvent

    from git_harness.commands.watcher import WatchPaths, WatchRuntime, WatchSettings
    from git_harness.defaults import DEFAULTS
    from git_harness.timers import TimerRuntime, TimerSettings
    from tests.unit.test_watcher_runtime import Observer

    original = fake_harness.send

    def accepted_then_changed(request):
        result = original(request)
        assert result.status == DeliveryStatus.ACCEPTED
        data = read_registration(monitor.spec.target)
        atomic_json(monitor.spec.target.path, {**data, "fake": {"session_id": "native-B"}})
        return result

    fake_harness.send = accepted_then_changed
    if kind == "timer":
        settings = TimerSettings(None, 1, None, None, 30, 600, 1, "literal")
        runtime = TimerRuntime(settings, monitor, clock=fake_clock.monotonic, wall=fake_clock.now)
    else:
        settings = WatchSettings(
            WatchPaths(workspace.work, ("tasks/**",)), DEFAULTS.events, 1, 60, 30, 600, 1
        )
        runtime = WatchRuntime(
            settings, monitor, observer_factory=Observer, clock=fake_clock.monotonic
        )
    runtime.initialize()
    try:
        if kind == "watcher":
            runtime.handler.dispatch(FileCreatedEvent("tasks/one.md"))
        fake_clock.advance(1)
        runtime.tick()
        assert len(fake_harness.sent) == 1
        assert runtime.retry_at == 0
        assert runtime.pending is None if kind == "timer" else runtime.pending.deadline is None
        output = capsys.readouterr()
        assert output.out.count("Message sent.") == 1 and not output.err
        with pytest.raises(GitHarnessError):
            runtime.tick()
        with pytest.raises(GitHarnessError):
            monitor.send("must not reach new recipient")
        assert len(fake_harness.sent) == 1
    finally:
        if kind == "watcher":
            runtime.stop()
