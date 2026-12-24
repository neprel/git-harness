"""Watchdog dispatch, bounded retries and reconciliation using owned fake time."""

import json
from types import SimpleNamespace

import pytest
from watchdog.events import EventsLostEvent, FileCreatedEvent, FileModifiedEvent, FileMovedEvent

from git_harness.commands.watcher import (
    RootChangedEvent,
    WatchPaths,
    WatchRuntime,
    WatchSettings,
    queue_fsevents_loss,
    stop_observer,
)
from git_harness.defaults import DEFAULTS
from git_harness.delivery import DeliveryResult, DeliveryStatus
from git_harness.errors import GitHarnessError

pytestmark = pytest.mark.unit


class Observer:
    def __init__(self):
        self.ident = None
        self.alive = False
        self.emitters = [SimpleNamespace(is_alive=self.is_alive)]
        self.watches = []

    def schedule(self, handler, path, recursive=False):
        self.watches.append((handler, path, recursive))

    def start(self):
        self.ident, self.alive = 1, True

    def is_alive(self):
        return self.alive

    def stop(self):
        self.alive = False

    def join(self, timeout):
        pass


class Session:
    def __init__(self):
        self.checks = 0
        self.sent = []
        self.status = DeliveryStatus.ACCEPTED

    def check_owner(self):
        pass

    def check(self):
        self.checks += 1

    def send(self, payload):
        self.sent.append(json.loads(payload))
        return DeliveryResult(self.status, "synthetic admission", "fake")


@pytest.fixture
def runtime(workspace, fake_clock):
    settings = WatchSettings(
        WatchPaths(workspace.work, ("tasks/**",)), DEFAULTS.events, 10, 60, 30, 600, 15
    )
    result = WatchRuntime(
        settings, Session(), observer_factory=Observer, clock=fake_clock.monotonic
    )
    result.initialize()
    try:
        yield result
    finally:
        result.stop()


def test_idle_initialization_does_not_replay_existing_files(runtime, fake_clock):
    assert runtime.pending.deadline is None and runtime.session.sent == []
    fake_clock.advance(29)
    runtime.tick()
    assert runtime.session.checks == 1
    fake_clock.advance(1)
    runtime.tick()
    assert runtime.session.checks == 2 and runtime.session.sent == []


def test_default_debounce_sends_one_utf8_object_with_ordered_changes(runtime, fake_clock):
    runtime.handler.dispatch(FileCreatedEvent("tasks/世界.md"))
    runtime.handler.dispatch(FileModifiedEvent("tasks/世界.md"))
    runtime.handler.dispatch(FileModifiedEvent("tasks/世界.md"))
    fake_clock.advance(9)
    runtime.tick()
    assert runtime.session.sent == []
    fake_clock.advance(1)
    runtime.tick()
    assert runtime.session.sent == [
        {
            "event": "fs.changed",
            "changes": [
                {"type": "created", "path": "tasks/世界.md"},
                {"type": "modified", "path": "tasks/世界.md"},
            ],
        }
    ]
    assert runtime.pending.deadline is None


def test_filtered_changes_do_not_delay_an_existing_batch(runtime, fake_clock):
    runtime.handler.dispatch(FileCreatedEvent("tasks/T.md"))
    fake_clock.advance(5)
    runtime.handler.dispatch(FileCreatedEvent("outside/T.md"))
    assert runtime.pending.deadline == 10
    fake_clock.advance(5)
    runtime.tick()
    assert len(runtime.session.sent) == 1


def test_busy_batch_is_bounded_and_waits_check_interval_before_retry(runtime, fake_clock):
    runtime.session.status = DeliveryStatus.DEFERRED
    runtime.handler.dispatch(FileCreatedEvent("tasks/T.md"))
    fake_clock.advance(10)
    runtime.tick()
    assert len(runtime.session.sent) == 1 and runtime.pending.deadline == 10
    for index in range(100):
        runtime.handler.dispatch(FileCreatedEvent(f"tasks/{index}.md"))
    fake_clock.advance(29)
    runtime.tick()
    assert len(runtime.session.sent) == 1
    runtime.session.status = DeliveryStatus.ACCEPTED
    fake_clock.advance(1)
    runtime.tick()
    assert runtime.session.sent[-1] == {
        "event": "fs.changed",
        "rescan": True,
        "paths": ["tasks/**"],
    }
    assert runtime.pending.deadline is None


def test_new_events_during_deferred_admission_merge_without_loss(runtime, fake_clock):
    runtime.handler.dispatch(FileCreatedEvent("tasks/first.md"))

    def deferred(payload):
        runtime.session.sent.append(json.loads(payload))
        runtime.handler.dispatch(FileCreatedEvent("tasks/next.md"))
        return DeliveryResult(DeliveryStatus.DEFERRED, "busy")

    runtime.session.send = deferred
    fake_clock.advance(10)
    runtime.tick()
    batch = runtime.pending.take(20)
    assert [value["path"] for value in batch.changes] == ["tasks/first.md", "tasks/next.md"]


def test_native_loss_signal_is_not_filtered_and_does_not_require_a_path_match(runtime, fake_clock):
    runtime.handler.dispatch(EventsLostEvent("unmatched-parent", is_directory=True))
    fake_clock.advance(10)
    runtime.tick()
    assert runtime.session.sent == [{"event": "fs.changed", "rescan": True, "paths": ["tasks/**"]}]


def test_unknown_filename_encoding_requests_rescan_without_invalid_payload(runtime, fake_clock):
    runtime.handler.dispatch(FileCreatedEvent(b"tasks/\xff.md"))
    fake_clock.advance(10)
    runtime.tick()
    assert runtime.session.sent[-1]["rescan"] is True


def test_recreated_root_rebinds_and_requests_rescan(runtime, workspace, fake_clock):
    old = runtime.observer
    (workspace.work / "tasks").mkdir()
    fake_clock.advance(30)
    runtime.tick()
    assert runtime.observer is not old and not old.is_alive()
    assert runtime.signature[0][0] == workspace.work / "tasks"
    (workspace.work / "tasks").rmdir()
    fake_clock.advance(30)
    runtime.tick()
    assert runtime.signature[0][0] == workspace.work
    fake_clock.advance(10)
    runtime.tick()
    assert runtime.session.sent[-1]["rescan"] is True


def test_native_root_change_rebinds_even_when_path_identity_looks_unchanged(runtime):
    old = runtime.observer
    runtime.handler.dispatch(RootChangedEvent(str(runtime.settings.paths.directory)))
    runtime.tick()
    assert runtime.observer is not old and not old.is_alive()
    assert not runtime.rebind.is_set()


def test_uncertain_admission_escapes_loop_without_automatic_retry(runtime, fake_clock):
    def uncertain(payload):
        runtime.session.sent.append(payload)
        raise GitHarnessError("delivery_uncertain", "synthetic uncertain admission", 5)

    runtime.session.send = uncertain
    runtime.handler.dispatch(FileCreatedEvent("tasks/T.md"))
    fake_clock.advance(10)
    with pytest.raises(GitHarnessError) as error:
        runtime.run()
    assert error.value.exit_code == 5 and len(runtime.session.sent) == 1
    assert runtime.pending.deadline is None


@pytest.mark.parametrize(
    "flag", ["must_scan_subdirs", "is_user_dropped", "is_kernel_dropped", "is_root_changed"]
)
def test_fsevents_native_loss_flags_are_mapped_before_normal_dispatch(flag):
    native = SimpleNamespace(
        must_scan_subdirs=False,
        is_user_dropped=False,
        is_kernel_dropped=False,
        is_root_changed=False,
    )
    setattr(native, flag, True)
    events = []
    emitter = SimpleNamespace(watch=SimpleNamespace(path="/watched"), queue_event=events.append)
    queue_fsevents_loss(emitter, [native])
    assert len(events) == 1 and isinstance(events[0], EventsLostEvent)
    assert isinstance(events[0], RootChangedEvent) is (flag == "is_root_changed")


def test_observer_start_failure_stops_partial_resources(runtime):
    observer = Observer()

    def fail():
        observer.alive = True
        raise OSError("synthetic native startup failure")

    observer.start = fail
    runtime.observer_factory = lambda: observer
    with pytest.raises(OSError):
        runtime._start_observer(runtime.signature)
    assert not observer.is_alive()


def test_observer_shutdown_is_bounded_even_if_dependency_stop_blocks():
    import threading

    release = threading.Event()
    observer = Observer()
    observer.start()
    observer.stop = lambda: release.wait()
    try:
        with pytest.raises(GitHarnessError) as error:
            stop_observer(observer, 0.01)
        assert error.value.exit_code == 5
    finally:
        release.set()


def test_stopped_runtime_ignores_late_callbacks_and_tick(runtime):
    runtime.stop()
    runtime.handler.dispatch(FileCreatedEvent("tasks/late.md"))
    runtime.tick()
    assert runtime.pending.deadline is None and runtime.session.sent == []


def test_ordinary_fsevents_flags_do_not_invent_lost_events():
    native = SimpleNamespace(
        must_scan_subdirs=False,
        is_user_dropped=False,
        is_kernel_dropped=False,
        is_root_changed=False,
    )
    events = []
    queue_fsevents_loss(SimpleNamespace(queue_event=events.append), [native])
    assert events == []


def test_directory_removed_during_native_start_retries_with_existing_ancestor(runtime, workspace):
    watched = workspace.work / "tasks"
    watched.mkdir()
    initial = runtime._signature()
    instances = []

    def factory():
        observer = Observer()
        instances.append(observer)
        if len(instances) == 1:

            def vanish():
                watched.rmdir()
                raise FileNotFoundError("root removed during native subscription")

            observer.start = vanish
        return observer

    runtime.observer_factory = factory
    runtime._start_observer(initial)
    assert runtime.signature[0][0] == workspace.work
    assert not instances[0].is_alive() and instances[1].is_alive()
    assert runtime.pending.take(10).rescan


def test_verbose_and_default_output_omit_payload(runtime, fake_clock, capsys):
    from dataclasses import replace

    runtime.settings = replace(runtime.settings, message="private marker")
    capsys.readouterr()
    runtime.handler.dispatch(FileCreatedEvent("tasks/T.md"))
    fake_clock.advance(10)
    runtime.tick()
    assert "private marker" not in capsys.readouterr().out
    runtime.verbose = True
    runtime.stop()
    runtime.stopped = False
    runtime.initialize()
    runtime.handler.dispatch(FileCreatedEvent("tasks/other.md"))
    fake_clock.advance(10)
    runtime.tick()
    output = capsys.readouterr().out
    assert "private marker" not in output and "Message sent." in output
    assert "send: accepted" in output


def test_observer_stop_failure_is_content_free_uncertainty():
    observer = Observer()

    def fail():
        raise RuntimeError("untrusted-sensitive-library-error")

    observer.stop = fail
    with pytest.raises(GitHarnessError) as error:
        stop_observer(observer, 0.1)
    assert error.value.exit_code == 5 and "untrusted-sensitive" not in str(error.value)


def test_explicit_event_filter_applies_to_the_normalized_change(runtime, fake_clock):
    from dataclasses import replace

    runtime.settings = replace(runtime.settings, events=("moved",))
    runtime.handler.dispatch(FileCreatedEvent("tasks/ignored.md"))
    runtime.handler.dispatch(FileMovedEvent("tasks/unknown.md", ""))
    assert runtime.pending.deadline is None
    runtime.handler.dispatch(FileMovedEvent("tasks/from.md", "tasks/to.md"))
    fake_clock.advance(10)
    runtime.tick()
    assert runtime.session.sent[0]["changes"] == [
        {"type": "moved", "from": "tasks/from.md", "to": "tasks/to.md"}
    ]


@pytest.mark.parametrize("changed_type", [False, True])
def test_directory_changes_during_snapshot_request_rescan_and_use_valid_ancestor(
    runtime, workspace, changed_type
):
    stale = workspace.work / "changed-root"
    if changed_type:
        stale.write_text("directory replaced by a file")
    snapshots = iter([(stale,), (workspace.work,)])
    runtime.settings.paths.roots = lambda: next(snapshots)
    signature = runtime._signature()
    assert signature[0][0] == workspace.work
    assert runtime.pending.take(10).rescan


def test_open_log_move_is_filtered_but_other_log_changes_are_delivered(
    workspace, fake_clock, capsys
):
    own_log, moved_log = workspace.work / "own.log", workspace.work / "moved.log"
    own_log.write_text("preserved output")
    settings = WatchSettings(
        WatchPaths(workspace.work, ("*.log",), own_log=own_log),
        DEFAULTS.events,
        10,
        60,
        30,
        600,
        15,
    )
    runtime = WatchRuntime(
        settings, Session(), observer_factory=Observer, clock=fake_clock.monotonic
    )
    runtime.initialize()
    assert capsys.readouterr().err.count("excluding own log:") == 1
    try:
        own_log.rename(moved_log)
        runtime.handler.dispatch(FileMovedEvent(str(own_log), str(moved_log)))
        runtime.handler.dispatch(FileModifiedEvent(str(moved_log)))
        runtime.handler.dispatch(FileModifiedEvent(str(workspace.work / "other.log")))
        fake_clock.advance(10)
        runtime.tick()
        assert runtime.session.sent == [
            {
                "event": "fs.changed",
                "changes": [{"type": "modified", "path": "other.log"}],
            }
        ]
        assert "excluding own log:" not in capsys.readouterr().err
    finally:
        runtime.stop()


def test_original_owner_health_runs_between_long_probe_intervals(runtime, fake_clock):
    runtime.next_check = 3600
    calls = []

    def health():
        calls.append(fake_clock.monotonic())
        if fake_clock.monotonic() >= 1:
            raise RuntimeError("original owner ended")

    runtime.session.check_owner = health
    for _ in range(4):
        fake_clock.advance(0.2)
        runtime.tick()
    fake_clock.advance(0.2)
    with pytest.raises(RuntimeError, match="original owner ended"):
        runtime.tick()
    assert len(calls) == 5
    assert runtime.session.checks == 1 and runtime.session.sent == []
    assert runtime.next_check == 3600


@pytest.fixture
def inactive(workspace, fake_clock):
    (workspace.work / "tasks").mkdir()
    log = workspace.work / "tasks/own.md"
    log.write_text("own log")
    settings = WatchSettings(
        WatchPaths(workspace.work, ("tasks/**",), ("tasks/private/**",), log),
        ("modified",),
        100,
        200,
        3,
        600,
        15,
        "status?",
        inactive_for=10,
    )
    value = WatchRuntime(
        settings,
        Session(),
        observer_factory=Observer,
        clock=fake_clock.monotonic,
        wall_clock=lambda: fake_clock.now().timestamp(),
        quiet=True,
    )
    value.initialize()
    try:
        yield value
    finally:
        value.stop()


def test_one_inactivity_boundary_uses_monotonic_time_and_activity_rearms(inactive, fake_clock):
    fake_clock.advance(9)
    fake_clock.jump_wall(1000)
    inactive.tick()
    assert inactive.session.sent == []
    fake_clock.advance(1)
    inactive.tick()
    assert inactive.session.sent == [
        {
            "event": "fs.inactive",
            "timestamp": "2026-01-01T00:00:10Z",
            "quiet_for": 10,
            "paths": ["tasks/**"],
            "message": "status?",
        }
    ]
    fake_clock.advance(100)
    inactive.tick()
    assert len(inactive.session.sent) == 1 and inactive.pending.deadline is None
    inactive.handler.dispatch(FileModifiedEvent("tasks/next.md"))
    fake_clock.advance(10)
    inactive.tick()
    assert len(inactive.session.sent) == 2
    assert all(v["event"] == "fs.inactive" for v in inactive.session.sent)


def test_ignored_unselected_and_own_log_events_do_not_rearm_quiet_clock(inactive, fake_clock):
    fake_clock.advance(9)
    for event in [
        FileCreatedEvent("tasks/unselected.md"),
        FileModifiedEvent("outside.md"),
        FileModifiedEvent("tasks/private/x.md"),
        FileModifiedEvent("tasks/own.md"),
    ]:
        inactive.handler.dispatch(event)
    assert inactive.pending.deadline == 10
    fake_clock.advance(1)
    inactive.tick()
    assert len(inactive.session.sent) == 1


@pytest.mark.parametrize("status", [DeliveryStatus.DEFERRED, DeliveryStatus.UNAVAILABLE])
def test_new_activity_drops_definitely_unadmitted_pending_inactivity(inactive, fake_clock, status):
    inactive.session.status = status
    fake_clock.advance(10)
    inactive.tick()
    assert len(inactive.session.sent) == 1
    fake_clock.advance(1)
    inactive.handler.dispatch(FileModifiedEvent("tasks/activity.md"))
    inactive.session.status = DeliveryStatus.ACCEPTED
    fake_clock.advance(2)
    inactive.tick()
    assert len(inactive.session.sent) == 1
    fake_clock.advance(8)
    inactive.tick()
    assert len(inactive.session.sent) == 2
    assert inactive.session.sent[-1]["timestamp"] == "2026-01-01T00:00:21Z"


def test_activity_during_deferred_send_cannot_restore_stale_period(inactive, fake_clock):
    def deferred(payload):
        inactive.session.sent.append(json.loads(payload))
        inactive.handler.dispatch(FileModifiedEvent("tasks/activity.md"))
        return DeliveryResult(DeliveryStatus.DEFERRED, "busy")

    inactive.session.send = deferred
    fake_clock.advance(10)
    inactive.tick()
    assert inactive.pending.deadline == 20
    fake_clock.advance(3)
    inactive.tick()
    assert len(inactive.session.sent) == 1


def test_quiet_notification_keeps_one_pending_boundary_during_busy_retry(inactive, fake_clock):
    inactive.session.status = DeliveryStatus.DEFERRED
    fake_clock.advance(10)
    inactive.tick()
    expected = inactive.session.sent[0]
    fake_clock.advance(2)
    inactive.tick()
    assert len(inactive.session.sent) == 1
    inactive.session.status = DeliveryStatus.ACCEPTED
    fake_clock.advance(1)
    inactive.tick()
    assert inactive.session.sent == [expected, expected]
    assert inactive.pending.deadline is None


def test_uncertain_quiet_admission_is_consumed_without_retry(inactive, fake_clock):
    def uncertain(payload):
        inactive.session.sent.append(json.loads(payload))
        raise GitHarnessError("delivery_uncertain", "possible admission", 5)

    inactive.session.send = uncertain
    fake_clock.advance(10)
    with pytest.raises(GitHarnessError):
        inactive.tick()
    fake_clock.advance(30)
    inactive.tick()
    assert len(inactive.session.sent) == 1


@pytest.mark.parametrize("event", [EventsLostEvent("unknown"), RootChangedEvent("tasks")])
def test_observation_loss_establishes_fresh_baseline_without_rescan_message(
    inactive, fake_clock, event
):
    old = inactive.observer
    fake_clock.advance(9)
    inactive.handler.dispatch(event)
    inactive.tick()
    assert inactive.observer is not old and not old.is_alive()
    assert inactive.pending.deadline == 19
    fake_clock.advance(1)
    inactive.tick()
    assert inactive.session.sent == []
    fake_clock.advance(9)
    inactive.tick()
    assert len(inactive.session.sent) == 1 and inactive.session.sent[0]["event"] == "fs.inactive"


def test_activity_after_due_take_discards_stale_payload_before_admission(
    inactive, fake_clock, monkeypatch
):
    take = inactive.pending.take

    def taken(now):
        value = take(now)
        inactive.handler.dispatch(FileModifiedEvent("tasks/new.md"))
        return value

    monkeypatch.setattr(inactive.pending, "take", taken)
    fake_clock.advance(10)
    inactive.tick()
    assert inactive.session.sent == [] and inactive.pending.deadline == 20


def test_restart_begins_a_fresh_interval_without_backfill(inactive, fake_clock):
    inactive.stop()
    fake_clock.advance(3600)
    inactive.stopped = False
    inactive.initialize()
    inactive.tick()
    assert inactive.session.sent == [] and inactive.pending.deadline == 3610
    fake_clock.advance(10)
    inactive.tick()
    assert len(inactive.session.sent) == 1
