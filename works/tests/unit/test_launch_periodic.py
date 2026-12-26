"""One managed-parent clock and selection-safe real history transactions."""

import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import launch, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import DiscoverResult
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SyncRequest,
    synchronize,
)
from git_harness.processes import ProcessIdentity
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("failure", [None, "temporary", "owner_changed"])
def test_five_second_wait_is_serial_without_backlog_and_keeps_native_status(failure):
    calls, warnings = [], []

    class Child:
        def wait(self, timeout):
            assert timeout == 5
            calls.append("wait5")
            if calls.count("wait5") <= 3:
                raise subprocess.TimeoutExpired("owned child", timeout)
            return 7

    def tick():
        calls.append("tick")
        # This operation can take any duration: no overlapping waiter or queued
        # callback exists, and the next opportunity begins with another wait5.
        if failure:
            raise GitHarnessError(failure, "private failure text")

    assert launch.wait_with_checkpoints(Child(), tick, warning=warnings.append) == 7
    if failure == "owner_changed":
        assert calls == ["wait5", "tick", "wait5", "wait5", "wait5"]
    else:
        assert calls == ["wait5", "tick"] * 3 + ["wait5"]
    assert len(warnings) == bool(failure)
    assert all("private failure text" not in warning for warning in warnings)


def test_recovery_allows_one_new_notice_for_a_later_failure_and_preserves_signal_exit():
    calls, warnings = [], []

    class Child:
        def wait(self, timeout):
            calls.append(timeout)
            if len(calls) < 4:
                raise subprocess.TimeoutExpired("owned child", timeout)
            return -15

    def tick():
        if len(calls) in (1, 3):
            raise OSError("private native content")

    assert launch.wait_with_checkpoints(Child(), tick, warning=warnings.append) == -15
    assert calls == [5] * 4 and len(warnings) == 2


@pytest.fixture
def running(workspace, processes):
    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    target = session.Target(workspace.work / "selected.json", workspace.work)
    adapter = HistoryHarness("clock", workspace.work / "native")
    native = session.NativeSession(
        "clock",
        "A",
        workspace.work,
        {"socket": str(workspace.work / "A.sock")},
        owner=session.RuntimeOwner("", identity),
    )
    case = SimpleNamespace(
        child=child,
        identity=identity,
        target=target,
        adapter=adapter,
        native=native,
        environment=workspace.environment,
    )

    def discover(request):
        selected = case.native if request.launch_process is not None else case.current
        return DiscoverResult(selected, ("actual owned Python process; synthetic SDK",))

    adapter.discover = discover
    adapter.create("A")
    case.adapters = {"clock": adapter}
    data = session.register(target, native, adapter, 2)
    case.native = replace(native, owner=replace(native.owner, agent_id=data["agent_id"]))
    case.captured = case.current = case.native
    case.store = HistoryStore(target)
    synchronize(case.store, case.adapters, workspace.environment, SyncRequest(2))
    return case


def tick(case):
    return launch.checkpoint_running(
        case.target,
        case.store,
        case.adapters,
        case.environment,
        case.captured,
        case.identity,
        2,
    )


def event(text):
    return PortableEvent(
        "fixture",
        Provenance("fixture", "native", 0),
        EventKind.MESSAGE,
        MessageContent(text),
        Role.USER,
    )


def test_live_ticks_append_once_leave_unchanged_bytes_and_account_loss_only(running):
    case = running
    initial = case.store.pin()
    assert tick(case).added_count == 0 and case.store.pin() == initial
    case.adapter.append("A", event("persisted completed turn"))
    assert tick(case).added_count == 1
    snapshot = case.store.snapshot()
    pin = case.store.pin()
    assert tick(case).changed is False and case.store.pin() == pin
    value = case.adapter.data("A")
    value["records"].append({"omitted": "native.private_reasoning"})
    case.adapter.save("A", value)
    assert tick(case).added_count == 0
    current = case.store.snapshot()
    assert current.events == snapshot.events and current.losses != snapshot.losses
    assert tick(case).changed is False


@pytest.mark.parametrize("during_read", [False, True])
def test_new_frontend_before_history_advance_cannot_publish_old_source(running, during_read):
    case = running
    case.adapter.append("A", event("late old frontend"))
    before = case.store.pin()
    old = case.native
    successor = replace(old, session_id="B", endpoints={"socket": "/different-view.sock"})

    def takeover():
        case.current = successor
        session.register(case.target, successor, case.adapter, 2)

    if during_read:
        read = case.adapter.read_history

        def changing(request):
            result = read(request)
            takeover()
            return result

        case.adapter.read_history = changing
    else:
        takeover()
    with pytest.raises(GitHarnessError, match="selection|frontend|registration"):
        tick(case)
    assert case.store.pin() == before
    assert session.read_registration(case.target)["clock"]["session_id"] == "B"


def test_actual_same_frontend_clear_reads_new_sid_without_reselecting(running):
    case = running
    old = case.native
    case.adapter.create("clear-SID", [event("new same-frontend turn")])
    case.current = case.native = replace(old, session_id="clear-SID")
    session.register(case.target, case.native, case.adapter, 2)
    descriptor = case.target.path.read_bytes()
    assert tick(case).added_count == 1
    assert case.target.path.read_bytes() == descriptor
    assert case.store.snapshot().events[-1].provenance.session_id == "clear-SID"


@pytest.mark.parametrize("mismatch", [False, True])
def test_claude_parent_tick_uses_real_inbox_dispatch_with_fresh_endpoint(
    running,
    monkeypatch,
    mismatch,
):
    from git_harness.harnesses.base import MissingHistory
    from git_harness.harnesses.claude import inbox
    from git_harness.harnesses.claude.adapter import Adapter

    case = running
    sid = "11111111-1111-4111-8111-111111111111"
    native = replace(case.native, harness="claude", session_id=sid)
    adapter = Adapter()
    session.atomic_json(
        case.target.path,
        {
            "agent_id": native.owner.agent_id,
            "harness": "claude",
            "claude": {"session_id": sid, "socket": native.endpoints["socket"]},
        },
    )
    requests, reads = [], []

    def native_inbox(request):
        requests.append(request)
        assert request.session_id == sid and request.endpoints == native.endpoints
        return DiscoverResult(
            replace(native, session_id="22222222-2222-4222-8222-222222222222")
            if mismatch and len(requests) > 1
            else native,
            ("synthetic Inbox peer of actual owned Python process",),
        )

    monkeypatch.setattr(inbox, "discover", native_inbox)

    def read(request):
        reads.append(request)
        return MissingHistory(request.session, "empty")

    monkeypatch.setattr(adapter, "read_history", read)
    before = case.store.pin()
    if mismatch:
        with pytest.raises(GitHarnessError):
            launch.checkpoint_running(
                case.target,
                case.store,
                {"claude": adapter},
                {},
                native,
                case.identity,
                2,
                fresh=True,
            )
        assert not reads
    else:
        result = launch.checkpoint_running(
            case.target,
            case.store,
            {"claude": adapter},
            {},
            native,
            case.identity,
            2,
            fresh=True,
        )
        assert result.added_count == 0 and len(reads) == 1 and len(requests) == 2
    assert case.store.pin() == before


def test_transient_read_keeps_prefix_then_recovers_once_without_ending_ui(running):
    case = running
    case.adapter.append("A", event("stable suffix after temporary read failure"))
    before = case.store.pin()
    case.adapter.fail_reads.add("A")
    with pytest.raises(GitHarnessError) as error:
        tick(case)
    assert error.value.code == "native_history_unavailable"
    assert case.store.pin() == before and case.child.poll() is None
    case.adapter.fail_reads.clear()
    assert tick(case).added_count == 1 and tick(case).changed is False
    assert case.child.poll() is None


@pytest.mark.parametrize("elapsed", [0.3, 2.1])
def test_tick_discovery_and_read_share_one_budget(running, monkeypatch, fake_clock, elapsed):
    from git_harness import runtime

    case = running
    before = case.store.pin()
    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    actual = case.adapter.discover

    def discover(request):
        result = actual(request)
        fake_clock.advance(elapsed)
        return result

    case.adapter.discover = discover
    if elapsed > 2:
        with pytest.raises(GitHarnessError, match="budget"):
            tick(case)
        assert case.store.pin() == before
    else:
        tick(case)
        assert case.adapter.reads[-1].timeout == pytest.approx(2 - 2 * elapsed)


def test_valid_address_only_native_selection_has_no_history_source_or_fabricated_sid(workspace):
    target = session.Target(workspace.work / "pending.json", workspace.work)
    session.atomic_json(
        target.path,
        {
            "agent_id": "pending-logical",
            "harness": "antigravity",
            "antigravity": {"api_address": "localhost:12345"},
        },
    )
    adapter = HistoryHarness("antigravity", workspace.work / "synthetic-native")
    store = HistoryStore(target)
    result = synchronize(store, {"antigravity": adapter}, workspace.environment, SyncRequest(1))
    assert result.direction == "no_history" and result.target_session_id is None
    assert store.snapshot().source is None and store.snapshot().events == ()
    assert not adapter.reads and not adapter.writes
    from git_harness.harnesses.base import LaunchPlan

    requested = []

    def plan(request):
        requested.append(request.session_id)
        return LaunchPlan(("synthetic-native",), workspace.work, workspace.environment)

    adapter.launch = plan
    before = target.path.read_bytes()
    _, prepared = launch.prepare(
        target,
        store,
        {"antigravity": adapter},
        workspace.environment,
        None,
        1,
        preview=False,
        warning=lambda _: None,
    )
    assert requested == [None] and prepared.session_id is None
    assert target.path.read_bytes() == before
    assert session.read_registration(target)["antigravity"] == {"api_address": "localhost:12345"}
