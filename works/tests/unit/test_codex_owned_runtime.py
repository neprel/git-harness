"""Private runtime integration: native protocol fakes and actual Python flocks."""

import fcntl
import json
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import (
    Activity,
    DiscoverRequest,
    DiscoverResult,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
    WriteHistoryRequest,
)
from git_harness.harnesses.codex import api, owned, read_context, registration, runtime, storage
from git_harness.harnesses.codex.api import Client as ProtocolClient
from git_harness.harnesses.codex.owned import server as NativeServer
from git_harness.history import HistoryConflict, ProjectionBoundary
from git_harness.processes import ProcessIdentity
from git_harness.runtime import Budget
from git_harness.session import RuntimeOwner

pytestmark = pytest.mark.usefixtures("codex_import_provider")


def current():
    process = psutil.Process()
    return ProcessIdentity(process.pid, process.create_time())


@pytest.mark.parametrize("change", [None, "target", "sid", "profile", "replaced", "duplicate"])
def test_launched_remote_view_is_separate_from_backend_and_uses_exact_process_tree(
    native, workspace, processes, monkeypatch, change
):
    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    frontend = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    target = workspace.work / "chosen.json"
    environment = {**workspace.environment, registration.REGISTRATION: str(target)}
    if change == "target":
        environment[registration.REGISTRATION] = str(workspace.work / "foreign.json")
    if change == "profile":
        environment["CODEX_HOME"] = str(workspace.work / "foreign-profile")
    args = (sys.executable, "--remote", "unix:///exact/native.sock", "resume", native.session_id)
    facts = (frontend, os.getuid(), Path(sys.executable), args, workspace.work, environment)
    original_snapshot = registration._snapshot
    calls = []

    def snapshot(process):
        if process.pid != child.pid:
            return original_snapshot(process)
        calls.append("snapshot")
        if change == "replaced" and len(calls) > 1:
            return (*facts[:4], workspace.root, environment)
        return facts

    monkeypatch.setattr(registration, "_snapshot", snapshot)
    if change == "duplicate":
        original_children = psutil.Process.children
        monkeypatch.setattr(
            psutil.Process,
            "children",
            lambda process, **kw: (
                [psutil.Process(child.pid), psutil.Process(child.pid)]
                if process.pid == os.getpid()
                else original_children(process, **kw)
            ),
        )

    def backend(request):
        assert request.launch_process is None and request.session_id == native.session_id
        assert request.endpoints == {"socket": "/exact/native.sock"}
        assert request.registration_path == target
        return DiscoverResult(native, ("separately checked backend",))

    monkeypatch.setattr(runtime, "discover", backend)
    request = DiscoverRequest(
        workspace.work,
        workspace.environment,
        native.session_id if change != "sid" else "01900000-0000-7000-8000-000000000099",
        registration_path=target,
        launch_process=current(),
        timeout=1,
    )
    if change is None:
        result = runtime._launched(request)
        assert result.frontend == frontend and result.session.owner == native.owner
        assert result.session.owner.process != frontend
    else:
        with pytest.raises(api.APIError):
            runtime._launched(request)


@pytest.fixture
def imported(workspace, monkeypatch, fake_clock):
    controlled_time = SimpleNamespace(monotonic=fake_clock.monotonic)
    monkeypatch.setattr(activation, "time", controlled_time)
    monkeypatch.setattr(storage, "time", controlled_time)
    native = storage.materialize(
        WriteHistoryRequest(
            workspace.work, workspace.environment, (), ProjectionBoundary(0, 0, None), 1
        )
    ).session
    return native


@pytest.fixture
def native(imported):
    return replace(
        imported,
        owner=RuntimeOwner("captured-owner", current()),
        endpoints={"socket": "/tmp/private-codex/control.sock"},
    )


@pytest.fixture
def live(native, workspace, monkeypatch):
    calls = []
    row = api.Thread(
        native.session_id,
        native.launch_directory,
        native.history_path,
        "idle",
        (),
        True,
        True,
        None,
        False,
    )
    state = SimpleNamespace(row=row, calls=calls, fail_after=False, queue_error=None)

    def facts(*args, **kwargs):
        calls.append("facts")
        if state.fail_after and calls.count("facts") > 1:
            raise api.APIError("process changed")

    monkeypatch.setattr(owned, "server", facts)
    physical = Path("/tmp/verified-native.sock")
    monkeypatch.setattr(
        owned, "endpoint_identity", lambda endpoint: owned.Endpoint((1, 1), physical, (2, 2))
    )

    class Client:
        def __init__(self, endpoint, process, home, timeout):
            calls.append("connect")
            assert endpoint == physical
            assert process == native.owner.process
            assert home == Path(workspace.environment["CODEX_HOME"])
            assert 0 < timeout <= 1

        def __enter__(self):
            return self

        def __exit__(self, *args):
            calls.append("close")

        def thread(self, sid, cwd):
            calls.append("thread")
            assert sid == native.session_id and cwd == native.launch_directory
            return state.row

        def queue(self, sid, cwd, text, client_id):
            calls.append(("queue", sid, cwd, text, client_id))
            if state.queue_error:
                raise state.queue_error
            return api.QueueReceipt("native-receipt", client_id)

    monkeypatch.setattr(runtime.api, "Client", Client)
    monkeypatch.setattr(
        subprocess, "Popen", lambda *args, **kwargs: pytest.fail("probe/send never starts native")
    )
    return state


@pytest.mark.parametrize(
    "status,flags,expected",
    [
        ("idle", (), Activity.IDLE),
        ("active", (), Activity.BUSY),
        ("active", ("waitingOnApproval",), Activity.WAITING),
    ],
)
def test_live_probe_uses_owned_native_root_without_terminal(native, live, status, flags, expected):
    live.row = replace(live.row, status=status, active_flags=flags)
    result = runtime.OwnedAdapter().probe(ProbeRequest(native, 1, "unrelated terminal composer"))
    assert result.available is True and result.status == expected
    assert result.safe_queue and not result.safe_terminal
    assert live.calls == ["facts", "connect", "thread", "facts", "close"]


@pytest.mark.parametrize(
    "changes",
    [
        {"loaded": False},
        {"direct_input": False},
        {"ephemeral": True},
        {"parent_id": "other"},
        {"status": "notLoaded"},
    ],
)
def test_unsuitable_live_root_is_unknown_and_cannot_claim_cold_inactivity(native, live, changes):
    live.row = replace(live.row, **changes)
    result = runtime.OwnedAdapter().probe(ProbeRequest(native, 1))
    assert result.available is None and not result.safe_queue and not result.safe_terminal
    assert "queue" not in live.calls


def test_send_expected_owner_mismatch_performs_no_io(native, live):
    other = replace(native.owner, agent_id="other-owner")
    result = runtime.OwnedAdapter().send(SendRequest(native, "literal text", 1, other))
    assert result.status == DeliveryStatus.UNCERTAIN and not live.calls


def test_send_one_native_queue_admission_has_fresh_message_id_and_no_terminal(native, live):
    result = runtime.OwnedAdapter().send(SendRequest(native, "literal Ω\n世界", 1, native.owner))
    assert result.status == DeliveryStatus.ACCEPTED
    queue = live.calls[2]
    assert queue[:4] == ("queue", native.session_id, native.launch_directory, "literal Ω\n世界")
    assert len(queue[4]) == 32
    assert live.calls[:2] == ["facts", "connect"] and live.calls[3:] == ["facts", "close"]


@pytest.mark.parametrize(
    "error",
    [api.AdmissionUncertain("receipt lost"), TimeoutError(), api.APIError("preflight failed")],
)
def test_send_failure_never_produces_fallback_eligible_outcome_or_retry(native, live, error):
    live.queue_error = error
    result = runtime.OwnedAdapter().send(SendRequest(native, "one", 1, native.owner))
    assert result.status == DeliveryStatus.UNCERTAIN
    assert "do not retry" in result.reason
    assert sum(isinstance(call, tuple) and call[0] == "queue" for call in live.calls) == 1


def test_changed_process_after_complete_receipt_preserves_single_submission(native, live):
    live.fail_after = True
    result = runtime.OwnedAdapter().send(SendRequest(native, "one", 1, native.owner))
    assert result.status == DeliveryStatus.ACCEPTED
    assert sum(isinstance(call, tuple) and call[0] == "queue" for call in live.calls) == 1


def test_completed_queue_survives_connection_close_error(native, live, monkeypatch):
    close = runtime.api.Client.__exit__

    def failed_close(self, *args):
        close(self, *args)
        raise OSError("synthetic connection cleanup failure")

    monkeypatch.setattr(runtime.api.Client, "__exit__", failed_close)
    result = runtime.OwnedAdapter().send(SendRequest(native, "one", 1, native.owner))
    assert result.status is DeliveryStatus.ACCEPTED
    assert sum(isinstance(call, tuple) and call[0] == "queue" for call in live.calls) == 1


def test_prequeue_native_process_failure_performs_no_submission(native, live, monkeypatch):
    def failed(*args, **kwargs):
        raise api.APIError("actual process changed before request")

    monkeypatch.setattr(owned, "server", failed)
    result = runtime.OwnedAdapter().send(SendRequest(native, "one", 1, native.owner))
    assert result.status is DeliveryStatus.UNCERTAIN and live.calls == []


@pytest.mark.parametrize("field", ["owner", "context", "socket", "logical_id"])
def test_incomplete_owned_context_cannot_connect(native, live, field):
    if field == "owner":
        native = replace(native, owner=None)
    elif field == "context":
        native = replace(native, history_context=None)
    elif field == "logical_id":
        native = replace(native, owner=replace(native.owner, agent_id=""))
    else:
        native = replace(native, endpoints={})
    result = runtime.OwnedAdapter().send(SendRequest(native, "one", 1, native.owner))
    assert result.status == DeliveryStatus.UNCERTAIN and not live.calls


def _lock_paths(native):
    directory = read_context.home(native) / "thread-writer-locks"
    directory.mkdir(exist_ok=True)
    paths = directory / ".coordination.lock", directory / (native.session_id + ".lock")
    for path in paths:
        path.touch()
    return paths


def _holder(processes, path):
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import fcntl,sys,time; f=open(sys.argv[1],'rb'); "
            "fcntl.flock(f,fcntl.LOCK_EX); print('ready',flush=True); "
            "import threading;threading.Event().wait()",
            str(path),
        ]
    )
    assert child.stdout.readline().strip() == b"ready"
    return child


def test_cold_import_without_lock_namespace_is_inactive_snapshot_without_creating_locks(
    imported, monkeypatch
):
    monkeypatch.setattr(owned.registration, "_supported_platform", lambda: True)
    home = read_context.home(imported)
    assert not (home / "thread-writer-locks").exists()
    result = runtime.OwnedAdapter().probe(ProbeRequest(imported, 1))
    assert result.available is False and result.status == Activity.OFFLINE
    assert not (home / "thread-writer-locks").exists()


def test_writer_namespace_probe_does_not_change_files_or_keep_flocks(imported, monkeypatch):
    monkeypatch.setattr(owned.registration, "_supported_platform", lambda: True)
    paths = _lock_paths(imported)
    before = [(path.stat().st_ino, path.stat().st_size, path.stat().st_mtime_ns) for path in paths]
    assert runtime.writer_active(imported, Budget(1)) is False
    assert before == [
        (path.stat().st_ino, path.stat().st_size, path.stat().st_mtime_ns) for path in paths
    ]
    for path in paths:
        with path.open("rb") as stream:
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def test_other_python_process_holding_selected_sid_blocks_cold_launch(
    imported, monkeypatch, processes
):
    monkeypatch.setattr(owned.registration, "_supported_platform", lambda: True)
    coordinator, writer = _lock_paths(imported)
    holder = _holder(processes, writer)
    result = runtime.OwnedAdapter().probe(ProbeRequest(imported, 1))
    assert result.available is True and result.status == Activity.BUSY and not result.safe_queue
    holder.terminate()
    holder.wait()
    assert runtime.OwnedAdapter().probe(ProbeRequest(imported, 1)).available is False
    assert coordinator.exists() and writer.exists()


def test_busy_native_coordinator_is_unknown_with_bounded_no_wait(imported, monkeypatch, processes):
    monkeypatch.setattr(owned.registration, "_supported_platform", lambda: True)
    coordinator, _ = _lock_paths(imported)
    _holder(processes, coordinator)
    result = runtime.OwnedAdapter().probe(ProbeRequest(imported, 1))
    assert result.available is None and result.status == Activity.UNKNOWN


def test_dead_owned_process_is_not_inactivity_when_native_writer_is_held(
    native, monkeypatch, processes
):
    monkeypatch.setattr(owned.registration, "_supported_platform", lambda: True)
    monkeypatch.setattr(runtime, "process_alive", lambda process: False)
    _, writer = _lock_paths(native)
    _holder(processes, writer)
    result = runtime.OwnedAdapter().probe(ProbeRequest(native, 1))
    assert result.available is True and not result.safe_queue


def test_unknown_owned_process_does_not_fall_through_to_cold_probe(native, monkeypatch):
    monkeypatch.setattr(runtime, "process_alive", lambda process: None)
    monkeypatch.setattr(
        storage, "read", lambda *args: pytest.fail("unknown process cannot fall through")
    )
    assert runtime.OwnedAdapter().probe(ProbeRequest(native, 1)).available is None


@pytest.mark.parametrize("kind", ["writer-symlink", "coordinator-symlink", "incomplete"])
def test_invalid_lock_namespace_is_unknown_not_repaired(imported, monkeypatch, kind):
    monkeypatch.setattr(owned.registration, "_supported_platform", lambda: True)
    coordinator, writer = _lock_paths(imported)
    if kind == "incomplete":
        coordinator.unlink()
    else:
        victim = writer if kind == "writer-symlink" else coordinator
        victim.unlink()
        victim.symlink_to(imported.history_path)
    before = sorted(str(path) for path in coordinator.parent.iterdir())
    assert runtime.OwnedAdapter().probe(ProbeRequest(imported, 1)).available is None
    assert before == sorted(str(path) for path in coordinator.parent.iterdir())


def test_captured_history_routing_ignores_later_wrong_home_and_requires_context(
    imported, workspace, monkeypatch
):
    monkeypatch.setenv("CODEX_HOME", str(workspace.root / "wrong-home"))
    result = runtime.OwnedAdapter().read_history(ReadHistoryRequest(imported, 1))
    assert result.session.history_path == imported.history_path
    with pytest.raises(HistoryConflict, match="origin is missing"):
        runtime.OwnedAdapter().read_history(
            ReadHistoryRequest(replace(imported, history_context=None), 1)
        )
    assert (
        runtime.OwnedAdapter()
        .probe(ProbeRequest(replace(imported, history_context=None), 1))
        .available
        is None
    )


def test_live_history_path_precedes_native_index(native, live):
    home = read_context.home(native)
    assert not (home / "state_5.sqlite").exists()
    assert not storage._sidecar_path(home, native.session_id).exists()
    original = native.history_path.read_bytes()
    result = runtime.OwnedAdapter().read_history(
        ReadHistoryRequest(replace(native, history_path=None), 1)
    )
    assert result.session.history_path == native.history_path
    assert native.history_path.read_bytes() == original
    assert live.calls == ["facts", "connect", "thread", "facts", "close"]


@pytest.mark.parametrize("changed_prefix", [False, True], ids=["delta-repeat", "changed-prefix"])
def test_live_path_preserves_cursor_dry_run_and_prefix(native, live, monkeypatch, changed_prefix):
    home = read_context.home(native)
    assert not storage._sidecar_path(home, native.session_id).exists()
    assert not (home / "state_5.sqlite").exists()
    original_read = storage.read
    before = original_read(ReadHistoryRequest(native, 1), {})
    if changed_prefix:
        records = [json.loads(line) for line in native.history_path.read_bytes().splitlines()]
        records[0]["payload"]["cli_version"] = "changed-observed-release"
        native.history_path.write_bytes(
            b"\n".join(json.dumps(row, separators=(",", ":")).encode() for row in records) + b"\n"
        )
        with pytest.raises(HistoryConflict):
            original_read(ReadHistoryRequest(native, 1, before.cursor), {})
    else:
        with native.history_path.open("ab") as stream:
            stream.write(
                (
                    json.dumps(
                        {
                            "timestamp": "2026-11-27T01:00:00Z",
                            "type": "event_msg",
                            "payload": {"type": "agent_message", "message": "new response"},
                        }
                    )
                    + "\n"
                ).encode()
            )
    expected_cursor = before.cursor

    def checked_read(request, environment):
        assert request.cursor is expected_cursor and request.dry_run is True
        assert request.session.history_path == native.history_path
        return original_read(request, environment)

    monkeypatch.setattr(storage, "read", checked_read)
    request = ReadHistoryRequest(replace(native, history_path=None), 1, before.cursor, True)
    if changed_prefix:
        with pytest.raises(HistoryConflict):
            runtime.OwnedAdapter().read_history(request)
    else:
        raw = native.history_path.read_bytes()
        delta = runtime.OwnedAdapter().read_history(request)
        assert [event.content.text for event in delta.events] == ["new response"]
        expected_cursor = delta.cursor
        repeated = runtime.OwnedAdapter().read_history(replace(request, cursor=delta.cursor))
        assert not repeated.events and native.history_path.read_bytes() == raw


@pytest.mark.parametrize(
    "changes",
    [
        {"loaded": False},
        {"direct_input": False},
        {"ephemeral": True},
        {"parent_id": "another-root"},
        {"path": None},
        {"path": Path("/tmp/unrelated-rollout.jsonl")},
    ],
)
def test_live_history_refuses_unverified_root_or_path(native, live, changes):
    live.row = replace(live.row, **changes)
    with pytest.raises(HistoryConflict):
        runtime.OwnedAdapter().read_history(
            ReadHistoryRequest(replace(native, history_path=None), 1)
        )


@pytest.mark.parametrize("changed", ["owner", "peer"])
def test_live_history_rechecks_original_owner_and_peer(native, live, changed):
    if changed == "owner":
        native = replace(native, owner=replace(native.owner, agent_id=""))
    else:
        live.fail_after = True
    with pytest.raises(HistoryConflict, match="live history path is unverified"):
        runtime.OwnedAdapter().read_history(
            ReadHistoryRequest(replace(native, history_path=None), 1)
        )


def test_cold_history_does_not_infer_path_or_start_backend(native, live, monkeypatch):
    home = read_context.home(native)
    assert not storage._sidecar_path(home, native.session_id).exists()
    monkeypatch.setattr(runtime, "process_alive", lambda process: False)
    with pytest.raises(HistoryConflict, match="no verified path"):
        runtime.OwnedAdapter().read_history(
            ReadHistoryRequest(replace(native, history_path=None), 1)
        )
    assert live.calls == []


@pytest.mark.parametrize("field", ["id", "sessionId", "cwd"])
def test_live_history_rejects_wrong_native_thread_identity(native, live, monkeypatch, field):
    row = {
        "id": native.session_id,
        "sessionId": native.session_id,
        "cwd": str(native.launch_directory),
        "path": str(native.history_path),
        "status": {"type": "idle"},
        "canAcceptDirectInput": True,
        "ephemeral": False,
        "parentThreadId": None,
    }
    row[field] = "/tmp/another-cwd" if field == "cwd" else "another-session"
    rpc = SimpleNamespace(_request=lambda method, params: {"thread": row})
    monkeypatch.setattr(
        api.Client, "thread", lambda client, sid, cwd: ProtocolClient.thread(rpc, sid, cwd)
    )
    with pytest.raises(HistoryConflict, match="live history path is unverified"):
        runtime.OwnedAdapter().read_history(
            ReadHistoryRequest(replace(native, history_path=None), 1)
        )


def test_live_history_shares_budget_with_storage(native, live, monkeypatch, fake_clock):
    original = api.Client.thread

    def delayed(client, sid, cwd):
        fake_clock.advance(0.4)
        return original(client, sid, cwd)

    monkeypatch.setattr(api.Client, "thread", delayed)
    original_read = storage.read

    def read(request, environment):
        assert request.timeout == pytest.approx(0.6)
        return original_read(request, environment)

    monkeypatch.setattr(storage, "read", read)
    runtime.OwnedAdapter().read_history(ReadHistoryRequest(replace(native, history_path=None), 1))


def test_private_runtime_does_not_replace_public_adapter():
    from git_harness.harnesses import HARNESSES

    assert runtime.OwnedAdapter().capabilities == runtime.Adapter.capabilities
    assert type(HARNESSES["codex"]) is runtime.Adapter


@pytest.mark.parametrize("route", ["selected", "alias", "foreign", "missing-native-target"])
def test_managed_action_checks_native_target_before_probe_or_queue(
    native, live, workspace, monkeypatch, route
):
    import os

    from git_harness.harnesses.codex import registration

    target = workspace.work / "selected.json"
    target.write_text("{}")
    selected = target
    if route == "foreign":
        selected = workspace.work / "foreign.json"
    elif route == "alias":
        selected = workspace.work / "target-alias"
        selected.symlink_to(target)
    environment = {**workspace.environment, registration.REGISTRATION: str(target)}
    if route == "missing-native-target":
        del environment[registration.REGISTRATION]
    binary = workspace.bin / "fake-native"
    endpoint = workspace.work / "native.sock"
    native = replace(native, endpoints={"socket": str(endpoint)})
    facts = (
        native.owner.process,
        os.getuid(),
        binary,
        (str(binary), "app-server", "--listen", "unix://" + str(endpoint)),
        native.launch_directory,
        environment,
    )
    monkeypatch.setattr(registration, "_snapshot", lambda process: facts)
    monkeypatch.setattr(owned, "executable", lambda *args: binary)
    monkeypatch.setattr(owned, "server", NativeServer)
    ready = runtime.OwnedAdapter().probe(ProbeRequest(native, 1, registration_path=selected))
    sent = runtime.OwnedAdapter().send(SendRequest(native, "one", 1, native.owner, selected))
    if route in {"foreign", "missing-native-target"}:
        assert ready.available is None and sent.status is DeliveryStatus.UNCERTAIN
        assert live.calls == []
    else:
        assert ready.available is True and sent.status is DeliveryStatus.ACCEPTED
        assert sum(isinstance(call, tuple) and call[0] == "queue" for call in live.calls) == 1


@pytest.mark.parametrize("change", [None, "no-opt-in", "nonempty", "known-source", "prior-cursor"])
def test_live_absent_rollout_needs_complete_sdk_empty_and_fresh_request(
    native, live, monkeypatch, change
):
    from git_harness.harnesses.base import MissingHistory

    before = storage.read(ReadHistoryRequest(native, 1), {})
    native.history_path.unlink()
    assert not storage._sidecar_path(read_context.home(native), native.session_id).exists()
    live.row = replace(live.row, path=None)
    selected = replace(native, history_path=None)
    checks = []

    def empty(client, sid, cwd):
        checks.append((sid, cwd))
        return change != "nonempty"

    monkeypatch.setattr(api.Client, "empty", empty, raising=False)
    if change == "known-source":
        selected = native
    request = ReadHistoryRequest(
        selected,
        1,
        cursor=before.cursor if change == "prior-cursor" else None,
        allow_empty=change != "no-opt-in",
    )
    if change is None:
        result = runtime.OwnedAdapter().read_history(request)
        assert isinstance(result, MissingHistory) and result.reason == "empty"
        assert checks == [(native.session_id, native.launch_directory)]
    elif change == "known-source":
        result = runtime.OwnedAdapter().read_history(request)
        assert isinstance(result, MissingHistory) and result.reason == "not_found"
        assert not checks and not live.calls
    else:
        with pytest.raises(HistoryConflict):
            runtime.OwnedAdapter().read_history(request)
