"""Original managed foreground, shared backend and bounded exit settlement."""

import json
import sys
import threading
from dataclasses import asdict, replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import launch, local_state, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ProbeRequest
from git_harness.harnesses.opencode import exit as closing
from git_harness.harnesses.opencode.api import APIError
from git_harness.processes import ProcessIdentity
from tests.support.fake_harness import FakeHarness


def identity(pid=None):
    process = psutil.Process(pid)
    return ProcessIdentity(process.pid, process.create_time())


def receipt(native):
    value = asdict(native)
    value["launch_directory"] = str(native.launch_directory)
    value.pop("history_path")
    return value


@pytest.fixture
def managed(workspace, processes, monkeypatch):
    child = processes.spawn([sys.executable, "-I", "-c", "import time;time.sleep(60)"])
    child_identity, parent = identity(child.pid), identity()
    target = session.Target(workspace.work / "agent.json", workspace.work)
    adapter = FakeHarness()
    adapter.name = "opencode"
    selected = {
        "version": 1,
        "mode": "managed",
        "service_file": "/synthetic/service.json",
        "database": "/synthetic/opencode.db",
    }
    native = session.NativeSession(
        "opencode",
        "ses_original",
        workspace.work,
        owner=session.RuntimeOwner("", child_identity, "view"),
        runtime_context=json.dumps(
            {
                "backend": asdict(parent),
                "url": "http://127.0.0.1:1",
                "view": "/synthetic/view.sock",
                "origin": selected,
            }
        ),
    )
    data = session.register(target, native, adapter, 1)
    native = session.native_session(target, data)
    intent = {
        "boot": session.local_boot(),
        "parent": asdict(parent),
        "child": asdict(child_identity),
        "helper": asdict(child_identity),
        "previous": data,
        "harness": "opencode",
        "session_id": native.session_id,
        "receipt": receipt(native),
    }
    with session.mutation_lock(target, 1):
        local_state.write_launch(target, intent)
    child.terminate()
    child.wait(timeout=2)
    launch.reserve_exit(target, native, 1)
    state = SimpleNamespace(
        target=target,
        native=native,
        adapter=adapter,
        backend=parent,
        active=False,
        other_active=True,
        interrupts=0,
        queries=0,
        error=None,
        after_interrupt=None,
        ticks=0,
    )

    class Client:
        def busy(self, sid, cwd, timeout):
            assert sid == native.session_id and cwd == workspace.work and timeout > 0
            state.queries += 1
            return state.active

        def interrupt(self, sid, cwd, timeout):
            assert sid == native.session_id and cwd == workspace.work and timeout > 0
            state.interrupts += 1
            if state.error:
                raise state.error
            if state.after_interrupt:
                state.after_interrupt()
            else:
                state.active = False
            return True

    state.client = Client()
    monkeypatch.setattr(closing.read_context, "bound_client", lambda _: (state.client, parent))
    monkeypatch.setattr(closing.origin, "recheck", lambda selected, backend, client: None)
    return state


def prepare(state, timeout=1):
    return closing.prepare(ProbeRequest(state.native, timeout, registration_path=state.target.path))


@pytest.mark.parametrize("active", [False, True])
def test_one_sid_settles_and_rechecks_without_touching_shared_backend(managed, active):
    state = managed
    state.active = active
    guard = prepare(state)
    guard()
    guard()
    assert state.interrupts == int(active) and state.other_active
    assert session.process_alive(state.backend) is True
    assert state.queries >= 3
    assert (
        session.native_session(state.target, session.read_registration(state.target))
        == state.native
    )


def test_accepted_interrupt_waits_for_actual_settlement(managed, monkeypatch):
    state = managed
    state.active = True
    state.after_interrupt = lambda: None

    def settle(seconds):
        state.ticks += 1
        if state.ticks == 3:
            state.active = False

    monkeypatch.setattr(closing.time, "sleep", settle)
    guard = prepare(state)
    guard()
    assert state.ticks == 3 and state.interrupts == 1 and state.queries >= 6


def test_restart_refuses_without_a_second_interrupt(managed):
    state = managed
    state.active = True
    guard = prepare(state)
    state.active = True
    with pytest.raises(GitHarnessError, match="could not be settled"):
        guard()
    assert state.interrupts == 1 and state.other_active


@pytest.mark.parametrize("error", [APIError("ambiguous", ambiguous=True), OSError("private")])
def test_ambiguous_mutation_is_not_retried_or_exposed(managed, error):
    state = managed
    state.active, state.error = True, error
    with pytest.raises(GitHarnessError, match="could not be settled") as caught:
        prepare(state)
    assert "private" not in str(caught.value) and state.interrupts == 1


def test_nonsettling_session_exhausts_existing_budget_once(managed):
    state = managed
    state.active = True
    state.after_interrupt = lambda: None
    with pytest.raises(GitHarnessError):
        prepare(state, 0.03)
    assert state.interrupts == 1


@pytest.mark.parametrize(
    "change", ["generation", "session", "backend", "origin", "reservation", "parent", "unknown"]
)
def test_changed_or_unverified_association_refuses_before_interrupt(managed, monkeypatch, change):
    state = managed
    state.active = True
    if change == "generation":
        state.native = replace(state.native, owner=replace(state.native.owner, generation="f" * 32))
    elif change == "session":
        state.native = replace(state.native, session_id="ses_other")
    elif change == "backend":
        monkeypatch.setattr(
            closing.read_context,
            "bound_client",
            lambda _: (state.client, replace(state.backend, created_at=1)),
        )
    elif change == "origin":

        def changed(*args):
            raise APIError("private origin")

        monkeypatch.setattr(closing.origin, "recheck", changed)
    elif change in {"reservation", "parent"}:
        record = local_state.launch_record(state.target)
        record = (
            {**record, "finalizing": False}
            if change == "reservation"
            else {**record, "parent": {"pid": 1, "created_at": 1}}
        )
        with session.mutation_lock(state.target, 1):
            local_state.write_launch(state.target, record)
    else:
        monkeypatch.setattr(closing, "process_alive", lambda _: None)
    with pytest.raises(GitHarnessError):
        prepare(state)
    assert state.interrupts == 0 and state.queries == 0


def test_changed_reservation_after_ready_refuses(managed):
    state = managed
    guard = prepare(state)
    record = local_state.launch_record(state.target)
    with session.mutation_lock(state.target, 1):
        local_state.write_launch(state.target, {**record, "child": asdict(state.backend)})
    with pytest.raises(GitHarnessError):
        guard()
    assert not state.interrupts


def test_native_wait_does_not_hold_mutation_lock_and_successor_cannot_enter(managed):
    state = managed
    state.active = True
    result = []

    def concurrent_admission():
        # A separate thread must get the target lock while API settlement is running.
        with session.mutation_lock(state.target, 0.5):
            result.append("lock-free")
        candidate = replace(state.native, owner=session.RuntimeOwner("", state.backend, "new"))
        try:
            session.register(state.target, candidate, state.adapter, 0.5)
        except GitHarnessError as error:
            result.append(error.code)
        state.active = False

    def pending():
        worker = threading.Thread(target=concurrent_admission)
        worker.start()
        worker.join(timeout=1)
        assert not worker.is_alive()

    state.after_interrupt = pending
    prepare(state)()
    assert result == ["lock-free", "owner_finalizing"]
    assert (
        session.registered_owner(state.target, session.read_registration(state.target))[0]
        == state.native.owner
    )


def test_helpers_cannot_clear_or_replace_finalizing_original_receipt(managed):
    state = managed
    record = local_state.launch_record(state.target)
    helper = local_state.identity(record["helper"])
    with pytest.raises(GitHarnessError, match="finalizing"):
        local_state.begin_helper(state.target, state.backend, "opencode", "ses_other", 1)
    local_state.finish_helper(state.target, helper, 1)
    assert local_state.launch_record(state.target) == record
    with pytest.raises(GitHarnessError):
        local_state.helper_child(state.target, helper, state.backend, 1)
    assert local_state.launch_record(state.target) == record


@pytest.mark.parametrize(
    "fault",
    [None, "before-read", "after-read", "before-publication", "after-publication", "interrupt"],
)
def test_guarded_checkpoint_rejects_restart_and_preserves_original_cleanup(
    managed, monkeypatch, fault
):
    from git_harness import history, processes

    state = managed
    store = history.HistoryStore(state.target)
    store.enable()
    reads, guards, stopped, warnings = [], [], [], []
    original_read = state.adapter.read_history
    original_write = history.HistoryWriter.checkpoint

    def read(request):
        reads.append("read")
        assert request.session.owner == state.native.owner
        return original_read(request)

    def write(self, *args, **kwargs):
        result = original_write(self, *args, **kwargs)
        if fault == "after-publication":
            state.active = True
        return result

    def preparation(request):
        guard = closing.prepare(request)

        def observed():
            lock_errors = []

            def concurrent_lock():
                try:
                    with session.mutation_lock(state.target, 0.2):
                        pass
                except GitHarnessError as error:
                    lock_errors.append(error)

            contender = threading.Thread(target=concurrent_lock)
            contender.start()
            contender.join(timeout=1)
            assert not contender.is_alive() and not lock_errors
            guards.append(len(reads))
            # Core initial guard; before native read; after read; before publish.
            index = {"before-read": 2, "after-read": 3, "before-publication": 4}.get(fault)
            if len(guards) == index:
                state.active = True
            guard()

        return observed

    monkeypatch.setattr(state.adapter, "read_history", read)
    monkeypatch.setattr(history.HistoryWriter, "checkpoint", write)
    monkeypatch.setattr(processes, "stop_workers", lambda *a, **k: stopped.append(k))
    if fault == "interrupt":
        state.active, state.error = True, APIError("unknown mutation", ambiguous=True)
    clean = launch.checkpoint_exit(
        state.target,
        store,
        {"opencode": state.adapter},
        {},
        state.native,
        1,
        warning=warnings.append,
        fresh=True,
        normal=True,
        prepare_exit=preparation,
    )
    assert clean is (fault is None)
    assert len(stopped) == 1 and stopped[0]["expected_owner"] == state.native.owner
    assert stopped[0]["session_id"] == state.native.session_id
    assert bool(warnings) is (fault is not None)
    assert state.interrupts == int(fault == "interrupt")
    snapshot = store.snapshot()
    if fault in {None, "after-publication"}:
        assert history.SourceIdentity("opencode", state.native.session_id).key in snapshot.sessions
    else:
        assert not snapshot.sessions


def test_abnormal_exit_does_not_interrupt_or_checkpoint_but_cleans_original(managed, monkeypatch):
    from git_harness import history, processes

    state = managed
    calls = []
    monkeypatch.setattr(processes, "stop_workers", lambda *a, **k: calls.append(k))

    def forbidden(request):
        pytest.fail("abnormal foreground exit must not mutate native session")

    assert launch.checkpoint_exit(
        state.target,
        history.HistoryStore(state.target),
        {},
        {},
        state.native,
        1,
        warning=lambda _: None,
        fresh=False,
        normal=False,
        prepare_exit=forbidden,
    )
    assert calls[0]["expected_owner"] == state.native.owner


@pytest.mark.parametrize("status", ["busy", "offline", "unknown"])
def test_read_only_backend_status_after_foreground_exit_does_not_enable_delivery(managed, status):
    from git_harness.delivery import DeliveryStatus, deliver
    from git_harness.harnesses.base import Activity, Capabilities, Capability, ProbeResult

    state = managed
    state.adapter.capabilities = Capabilities(frozenset(Capability), probe_after_exit=True)
    expected = {
        "busy": (True, Activity.BUSY),
        "offline": (False, Activity.OFFLINE),
        "unknown": (None, Activity.UNKNOWN),
    }[status]
    state.adapter.probe = lambda request: ProbeResult(
        *expected, "verified backend", safe_queue=False
    )
    report = session.check_registration(state.target, {"opencode": state.adapter}, 1)
    assert report["status"] == status and report["available"] is expected[0]
    assert (
        deliver(state.target, "synthetic", {"opencode": state.adapter}, 1).status
        is not DeliveryStatus.ACCEPTED
    )
    assert state.adapter.sent == []
    state.adapter.capabilities = Capabilities(frozenset(Capability))
    assert (
        session.check_registration(state.target, {"opencode": state.adapter}, 1)["status"]
        == "offline"
    )


@pytest.mark.parametrize(
    "fault",
    [None, "stale-receipt", "wrong-child", "wrong-birth", "missing-receipt", "wrong-generation"],
)
def test_same_public_bytes_new_generation_requires_original_committed_child_receipt(
    workspace, processes, fault
):
    child = processes.spawn([sys.executable, "-I", "-c", "import time;time.sleep(60)"])
    child_identity, parent = identity(child.pid), identity()
    target = session.Target(workspace.work / "startup.json", workspace.work)
    adapter = FakeHarness()
    native = session.NativeSession(
        "fake", "A", workspace.work, owner=session.RuntimeOwner("", child_identity, "scope")
    )
    first = session.register(target, native, adapter, 1)
    old = session.native_session(target, first)
    before = target.path.read_bytes()
    intent = {
        "boot": session.local_boot(),
        "parent": asdict(parent),
        "child": asdict(child_identity),
        "previous": first,
        "harness": "fake",
        "session_id": "A",
        "receipt": None,
    }
    with session.mutation_lock(target, 1):
        local_state.write_launch(target, intent)
    admitted = session.register(
        target, native, adapter, 1, retired_owner=old.owner, return_receipt=True
    )
    assert target.path.read_bytes() == before and admitted.descriptor == first
    assert admitted.owner.generation != old.owner.generation
    current = session.native_session(target, first, admitted.owner)
    captured = local_state.launch_record(target)
    assert local_state.native(target, captured["receipt"]) == current
    selected_child = child_identity
    if fault == "stale-receipt":
        captured["receipt"] = receipt(old)
    elif fault == "wrong-child":
        selected_child = parent
    elif fault == "wrong-birth":
        selected_child = replace(child_identity, created_at=child_identity.created_at + 1)
    elif fault == "missing-receipt":
        captured["receipt"] = None
    elif fault == "wrong-generation":
        captured["receipt"]["owner"]["generation"] = "f" * 32
    with session.mutation_lock(target, 1):
        local_state.write_launch(target, captured)
    prepared = SimpleNamespace(harness="fake", session_id="A")
    assert launch.initialized(target, first, prepared, selected_child) is (fault is None)


@pytest.mark.parametrize("change", ["old-boot", "dead-parent"])
def test_positively_stale_finalization_record_cannot_block_a_fresh_owner(managed, change):
    state = managed
    record = local_state.launch_record(state.target)
    if change == "old-boot":
        record["boot"] = "previous-boot"
    else:
        record["parent"] = asdict(state.native.owner.process)  # Positively reaped child.
    with session.mutation_lock(state.target, 1):
        local_state.write_launch(state.target, record)
    candidate = replace(state.native, owner=session.RuntimeOwner("", state.backend, "new"))
    result = session.register(state.target, candidate, state.adapter, 1, return_receipt=True)
    assert result.owner != state.native.owner and result.owner.generation


def test_loopback_settlement_preserves_both_inboxes_and_other_session_execution(managed):
    from tests.unit.test_opencode_api import server

    state = managed
    sid, other = state.native.session_id, "ses_other"
    pending = {sid: ["synthetic pending original"], other: ["synthetic pending other"]}
    before = {key: list(value) for key, value in pending.items()}
    active = {sid: {"type": "running"}, other: {"type": "running"}}
    with server() as (wire, client):
        state.client = client
        wire["overrides"][("GET", "/api/session/" + sid)] = (
            200,
            {"data": {"id": sid, "location": {"directory": str(state.native.launch_directory)}}},
        )
        wire["overrides"][("GET", "/api/session/active")] = (200, {"data": active})

        def interrupt(handler):
            active.pop(sid)
            raw = json.dumps({"interrupted": True}).encode()
            handler.send_response(200)
            handler.send_header("Content-Length", str(len(raw)))
            handler.end_headers()
            handler.wfile.write(raw)

        wire["overrides"][("POST", "/api/session/" + sid + "/interrupt?resume=false")] = interrupt
        prepare(state)()
        assert active == {other: {"type": "running"}} and pending == before
        posts = [
            (method, path, body)
            for method, path, body, headers in wire["requests"]
            if method == "POST"
        ]
        assert posts == [("POST", "/api/session/" + sid + "/interrupt?resume=false", None)]


@pytest.mark.parametrize("mode", ["busy", "unknown", "changed", "error"])
def test_check_reports_fresh_adapter_reason_and_preserves_json_quiet_and_exit(
    managed, monkeypatch, capsys, mode
):
    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import Activity, Capabilities, Capability, ProbeResult
    from git_harness.harnesses.opencode.witness import BACKEND_ACTIVE_REASON

    state = managed
    state.adapter.capabilities = Capabilities(frozenset(Capability), probe_after_exit=True)
    unknown = "native root or backend is unknown"

    def probe(request):
        if mode == "error":
            raise OSError("PRIVATE_API_PAYLOAD")
        if mode == "changed":
            data = session.read_registration(state.target)
            session.atomic_json(state.target.path, {**data, "agent_id": "new-logical-target"})
        return (
            ProbeResult(None, Activity.UNKNOWN, unknown)
            if mode == "unknown"
            else ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
        )

    state.adapter.probe = probe
    monkeypatch.setitem(HARNESSES, "opencode", state.adapter)
    expected = BACKEND_ACTIVE_REASON if mode == "busy" else unknown if mode == "unknown" else None
    status = main(["check", "--target", str(state.target.path), "--json", "--quiet"])
    report = json.loads(capsys.readouterr().out)
    assert status == (0 if mode == "busy" else 5)
    assert report["reason"] == expected
    if mode != "changed":
        status = main(["check", "--target", str(state.target.path), "--verbose"])
        output = capsys.readouterr()
        detail = output.out if mode == "busy" else output.err
        assert not (output.err if mode == "busy" else output.out)
        assert "PRIVATE_API_PAYLOAD" not in detail
        assert (expected in detail) if expected else (BACKEND_ACTIVE_REASON not in detail)
        assert main(["check", "--target", str(state.target.path), "--quiet"]) == status
        assert capsys.readouterr().out == ""
    assert state.interrupts == 0


@pytest.mark.parametrize("reason", ["x" * 321, "PRIVATE\nAPI", "PRIVATE\x1b[31m", None])
def test_nonpresentable_adapter_reason_is_not_exported_or_used_by_launch(managed, reason):
    from git_harness.harnesses.base import Activity, Capabilities, Capability, ProbeResult

    state = managed
    state.adapter.capabilities = Capabilities(frozenset(Capability), probe_after_exit=True)
    state.adapter.probe = lambda _: ProbeResult(True, Activity.BUSY, reason)
    assert (
        session.check_registration(state.target, {"opencode": state.adapter}, 1)["reason"] is None
    )
    with pytest.raises(GitHarnessError, match="native session is active") as caught:
        launch.inactive(state.native, {"opencode": state.adapter}, 1)
    assert str(caught.value) == "native session is active" and state.interrupts == 0


def test_blocked_launch_reports_selected_native_session_recovery_without_interrupt(managed):
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.harnesses.opencode.witness import BACKEND_ACTIVE_REASON

    state = managed
    state.adapter.probe = lambda _: ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
    with pytest.raises(GitHarnessError) as caught:
        launch.inactive(
            state.native, {"opencode": state.adapter}, 1, registration_path=state.target.path
        )
    assert caught.value.code == "live_owner" and caught.value.exit_code == 6
    assert BACKEND_ACTIVE_REASON in str(caught.value)
    assert "selected session" in str(caught.value) and "native client" in str(caught.value)
    assert state.interrupts == 0 and state.other_active


def test_expired_whole_observation_clears_earlier_backend_reason(managed, monkeypatch):
    import time

    from git_harness import processes
    from git_harness.harnesses.base import Activity, Capabilities, Capability, ProbeResult
    from git_harness.harnesses.opencode.witness import BACKEND_ACTIVE_REASON

    state = managed
    state.adapter.capabilities = Capabilities(frozenset(Capability), probe_after_exit=True)
    state.adapter.probe = lambda _: ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
    elapsed = [0]
    monotonic = time.monotonic
    monkeypatch.setattr(
        session, "time", SimpleNamespace(monotonic=lambda: monotonic() + elapsed[0])
    )

    def workers(*args):
        elapsed[0] = 10
        return []

    monkeypatch.setattr(processes, "read_workers", workers)
    report = session.check_registration(state.target, {"opencode": state.adapter}, 1)
    assert report["available"] is None and report["status"] == "unknown"
    assert report["transports"][0]["available"] is None
    assert report["reason"] is None
