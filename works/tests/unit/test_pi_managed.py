"""Private Pi source composition with synthetic SDK replies and native fixtures."""

import ast
import json
import os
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
    MissingHistory,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
)
from git_harness.harnesses.pi import managed, native, protocol, read_context
from git_harness.history import HistoryConflict
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

pytestmark = pytest.mark.unit
SID = "11111111-1111-4111-8111-111111111111"
FIXTURE = Path(__file__).parents[1] / "fixtures/v1/pi-0.80.6.jsonl"


@pytest.fixture
def scope(workspace, monkeypatch, fake_clock):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    records = [json.loads(line) for line in FIXTURE.read_bytes().splitlines()]
    records[0]["cwd"] = str(workspace.work)
    folder = workspace.root / "profile/sessions/known"
    folder.mkdir(parents=True)
    file = folder / "native.jsonl"
    file.write_bytes(
        b"".join(json.dumps(row, separators=(",", ":")).encode() + b"\n" for row in records)
    )
    process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    session = NativeSession(
        "pi",
        SID,
        workspace.work,
        {"socket": "/synthetic/endpoint"},
        owner=RuntimeOwner("original", process),
    )
    session = replace(
        session,
        history_context=read_context.encode(
            session,
            agent_dir=folder.parent.parent,
            session_file=file,
            session_dir=folder,
        ),
    )
    value = {
        "client_version": "0.80.6",
        "client_entry": "/synthetic/cli.js",
        "client_executable": "/synthetic/node",
        "explicit_extension": False,
        "mode": "tui",
        "pid": process.pid,
        "session_id": SID,
        "launch_directory": str(workspace.work),
        "agent_directory": str(folder.parent.parent),
        "session_directory": str(folder),
        "session_file": str(file),
        "leaf_id": "00000005",
        "idle": True,
        "pending": False,
        "closing": False,
    }
    calls = []

    def exchange(selected, operation, timeout, **options):
        calls.append((selected, operation, timeout, options))
        return {
            "status": "current" if operation == "probe" else "uncertain",
            "native": value.copy(),
        }

    monkeypatch.setattr(native, "supported_platform", lambda: True)
    monkeypatch.setattr(protocol, "exchange", exchange)
    return session, value, file, calls


def test_current_probe_reports_idle_busy_and_no_terminal_proof(scope):
    session, value, _, calls = scope
    adapter = managed.ManagedAdapter()
    result = adapter.probe(ProbeRequest(session, 1))
    assert result.available is True and result.status is Activity.IDLE
    assert result.safe_queue is True and result.safe_terminal is False
    value.update(idle=False, pending=True)
    assert adapter.probe(ProbeRequest(session, 1)).status is Activity.BUSY
    value["closing"] = True
    assert adapter.probe(ProbeRequest(session, 1)).safe_queue is False
    assert len(calls) == 3


@pytest.mark.parametrize("change", ["ownerless", "sid", "pid", "profile", "leaf", "version"])
def test_uncertain_runtime_is_never_reported_offline_or_safe_to_queue(scope, change):
    session, value, _, _ = scope
    if change == "ownerless":
        session = replace(session, owner=None)
    elif change == "sid":
        value["session_id"] = "22222222-2222-4222-8222-222222222222"
    elif change == "pid":
        value["pid"] += 1
    elif change == "profile":
        value["agent_directory"] = "/different"
    elif change == "leaf":
        value["leaf_id"] = "unknown"
    else:
        value["client_version"] = []
    result = managed.ManagedAdapter().probe(ProbeRequest(session, 1))
    assert result.available is None and result.safe_queue is False


def test_live_read_uses_verified_sdk_leaf_and_fixed_file_origin(scope):
    session, value, file, calls = scope
    result = managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 1))
    assert len(result.events) == 5 and result.cursor.branch_head == value["leaf_id"]
    assert result.session.history_path == file
    assert len(calls) == 3 and all(call[1] == "probe" for call in calls)


def test_diagnostic_release_refresh_does_not_change_verified_live_history(scope, monkeypatch):
    session, value, file, _ = scope
    unchanged = file.read_bytes()
    releases = iter([None, "observed-current", "observed-refreshed"])

    def exchange(*_args, **_options):
        return {"status": "current", "native": {**value, "client_version": next(releases)}}

    monkeypatch.setattr(protocol, "exchange", exchange)
    result = managed.live_read(ReadHistoryRequest(session, 1))
    assert len(result.events) == 5 and file.read_bytes() == unchanged
    assert result.session.history_context == session.history_context


def test_sdk_leaf_move_without_file_bytes_is_conflict(scope, monkeypatch):
    session, value, file, _ = scope
    unchanged = file.read_bytes()
    count = 0

    def exchange(*_args, **_options):
        nonlocal count
        count += 1
        return {
            "status": "current",
            "native": {**value, "leaf_id": "00000005" if count == 1 else "00000001"},
        }

    monkeypatch.setattr(protocol, "exchange", exchange)
    with pytest.raises(HistoryConflict, match="branch or file changed"):
        managed.live_read(ReadHistoryRequest(session, 1))
    assert file.read_bytes() == unchanged


def test_file_change_during_decode_is_not_returned_as_stable(scope, monkeypatch):
    session, _, file, _ = scope
    decode = managed.history.decode

    def changed(*args, **options):
        result = decode(*args, **options)
        file.write_bytes(file.read_bytes() + b"\n")
        return result

    monkeypatch.setattr(managed.history, "decode", changed)
    with pytest.raises(HistoryConflict, match="during decoding"):
        managed.live_read(ReadHistoryRequest(session, 1))


def test_absent_assigned_native_file_is_unknown_not_missinghistory(scope):
    session, _, file, _ = scope
    file.unlink()
    with pytest.raises(HistoryConflict, match="not been verified on disk"):
        managed.live_read(ReadHistoryRequest(session, 1))


def test_send_is_once_and_uncertain_even_on_success_or_transport_failure(scope, monkeypatch):
    session, _, _, calls = scope
    message = "/literal\nПривет 🦉"
    request = SendRequest(session, message, 1, session.owner)
    result = managed.ManagedAdapter().send(request)
    assert result.status is DeliveryStatus.UNCERTAIN
    assert len(calls) == 1 and calls[0][1:] == ("send", 1, {"message": message})

    def failed(*_args, **_options):
        calls.append("invoked once")
        raise protocol.SubmissionUnknown("reply lost after invocation")

    monkeypatch.setattr(protocol, "exchange", failed)
    assert managed.ManagedAdapter().send(request).status is DeliveryStatus.UNCERTAIN
    assert len(calls) == 2
    changed = replace(request, expected_owner=replace(session.owner, agent_id="newer"))
    assert managed.ManagedAdapter().send(changed).status is DeliveryStatus.UNAVAILABLE
    assert len(calls) == 2


def test_unreachable_old_view_does_not_claim_no_writer(scope, monkeypatch):
    session, _, _, _ = scope

    def absent(*_args, **_options):
        raise FileNotFoundError

    monkeypatch.setattr(protocol, "exchange", absent)
    assert managed.ManagedAdapter().probe(ProbeRequest(session, 1)).available is None


@pytest.fixture
def ended_checkpoint(scope, processes):
    session, value, file, calls = scope
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=identity))
    value["pid"] = child.pid
    snapshot = managed.live_read(ReadHistoryRequest(session, 2))
    child.terminate()
    child.wait()
    return session, snapshot, file, calls


def test_ended_view_reads_exact_explicit_checkpoint_without_sdk_query(ended_checkpoint):
    session, snapshot, file, calls = ended_checkpoint
    before = file.read_bytes()
    result = managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2, snapshot.cursor))
    assert result.cursor == snapshot.cursor and not result.events
    assert result.session.owner == session.owner and file.read_bytes() == before
    assert len(calls) == 3


def test_ended_linear_view_can_checkpoint_first_completed_turn_without_sdk_query(ended_checkpoint):
    session, snapshot, file, calls = ended_checkpoint
    before = file.read_bytes()
    result = managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2))
    assert result.events == snapshot.events and result.cursor == snapshot.cursor
    assert result.session.owner == session.owner and file.read_bytes() == before
    assert len(calls) == 3


@pytest.mark.parametrize("change", ["appended", "leaf", "prefix"])
def test_cold_read_never_infers_a_changed_or_missing_checkpoint(ended_checkpoint, change):
    session, snapshot, file, calls = ended_checkpoint
    cursor = snapshot.cursor
    if change == "appended":
        file.write_bytes(file.read_bytes() + b"\n")
    elif change == "leaf":
        cursor = replace(cursor, branch_head="ffffffff")
    else:
        cursor = replace(cursor, prefix_sha256="f" * 64)
    with pytest.raises(HistoryConflict):
        managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2, cursor))
    assert len(calls) == 3


def test_native_read_protocol_uncertainty_becomes_common_history_conflict(scope, monkeypatch):
    session, _, _, _ = scope

    def unavailable(*_args, **_options):
        raise protocol.ProtocolError("unknown native branch")

    monkeypatch.setattr(protocol, "exchange", unavailable)
    with pytest.raises(HistoryConflict, match="branch/endpoint"):
        managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2))


@pytest.mark.parametrize("alive", [True, None])
def test_missing_transcript_distinguishes_live_sdk_uncertainty_from_cold_absence(
    scope, monkeypatch, alive
):
    session, _, file, _ = scope
    file.unlink()
    monkeypatch.setattr(managed, "process_alive", lambda _: alive)
    if alive is True:
        with pytest.raises(HistoryConflict):
            managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2))
    else:
        result = managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2))
        assert isinstance(result, MissingHistory) and result.reason == "not_found"


def test_socket_loss_during_owner_exit_does_not_hide_existing_transcript(scope, monkeypatch):
    session, _, file, _ = scope
    suffix = {
        "type": "message",
        "id": "00000006",
        "parentId": "00000005",
        "timestamp": "2026-01-01T00:00:00.000Z",
        "message": {"role": "user", "content": "unsynced suffix", "timestamp": 1767225600000},
    }
    file.write_bytes(file.read_bytes() + json.dumps(suffix).encode() + b"\n")
    original = file.read_bytes()
    ended = False
    monkeypatch.setattr(managed, "process_alive", lambda _: not ended)

    def retired_socket(*args, **kwargs):
        nonlocal ended
        ended = True
        raise FileNotFoundError("retired native socket")

    monkeypatch.setattr(protocol, "exchange", retired_socket)
    with pytest.raises(HistoryConflict, match="transcript absence"):
        managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2))
    assert file.is_file() and file.read_bytes() == original


@pytest.mark.parametrize(
    "mode,phase",
    [("success", None), ("current-unknown", 2), ("select-error", 1), ("association-error", 3)],
)
def test_test_only_observation_preserves_real_probe_path_and_first_failure(
    scope, monkeypatch, mode, phase
):
    from git_harness.harnesses.pi import registration

    session, value, _, _ = scope
    path = Path(__file__).parents[1] / "native/pi/controller.py"
    functions = [
        node
        for node in ast.parse(path.read_text()).body
        if isinstance(node, ast.FunctionDef)
        and node.name in {"_probe_error_metadata", "_observe_probe_call"}
    ]
    namespace = {
        "registration": registration,
        "protocol": protocol,
        "report": {"failure_observation": {}},
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    calls = []

    data = {
        "agent_id": session.owner.agent_id,
        "harness": "pi",
        "pi": {"session_id": session.session_id, "socket": session.endpoints["socket"]},
    }

    def select(target):
        calls.append("select")
        if mode == "select-error":
            raise HistoryConflict("PRIVATE_SELECTION")
        return data.copy()

    def association(value, process, cwd):
        calls.append("association")
        if mode == "association-error":
            raise HistoryConflict("PRIVATE_ASSOCIATION")
        return session.owner.process, {native.REGISTRATION: "/synthetic/registration"}

    def exchange(selected_session, operation, timeout, **options):
        assert selected_session == session and operation == "probe" and options == {}
        assert 0 < timeout <= 5
        calls.append("exchange")
        return {
            "status": "unknown" if mode == "current-unknown" else "current",
            "native": value.copy(),
        }

    monkeypatch.setattr(protocol, "exchange", exchange)
    monkeypatch.setattr(managed, "read_registration", select)
    monkeypatch.setattr(native, "observe", association)
    request = ProbeRequest(session, 5, registration_path=Path("/synthetic/registration"))
    baseline = managed.ManagedAdapter().probe(request)
    baseline_calls = list(calls)
    calls.clear()
    observe = namespace["_observe_probe_call"]
    monkeypatch.setattr(managed, "read_registration", observe(1, managed.read_registration))
    monkeypatch.setattr(managed, "current", observe(2, managed.current))
    monkeypatch.setattr(native, "observe", observe(3, native.observe))
    actual = managed.ManagedAdapter().probe(request)
    assert actual == baseline
    assert calls == baseline_calls
    facts = namespace["report"]["failure_observation"]
    if phase is None:
        assert actual.available is True and actual.safe_queue is True and facts == {}
    else:
        assert actual.available is None and actual.status is Activity.UNKNOWN
        assert facts["probe_error_phase"] == phase and facts["probe_error_kind"] == 8
        if phase == 2:
            assert facts["probe_error_site"] == 12
            assert "exchange" in baseline_calls and baseline_calls.count("exchange") == 1
    assert "PRIVATE" not in json.dumps(facts)


def test_completed_sdk_call_is_submission_without_receipt(scope, monkeypatch):
    session, value, _, _ = scope
    calls = []

    def completed(*args, **kwargs):
        calls.append((args, kwargs))
        return {"status": "submitted", "native": value}

    monkeypatch.setattr(protocol, "exchange", completed)
    result = managed.ManagedAdapter().send(SendRequest(session, "literal", 1, session.owner))
    assert result.status is DeliveryStatus.ACCEPTED
    assert len(calls) == 1


@pytest.mark.parametrize("change", [None, "no-opt-in", "has-leaf", "prior-cursor", "changed-sdk"])
def test_live_zero_turn_waits_for_exact_empty_sdk_without_fabricated_cursor(
    scope, monkeypatch, change
):
    from git_harness.harnesses.base import MissingHistory

    selected, value, path, calls = scope
    original = managed.live_read(ReadHistoryRequest(selected, 1))
    path.unlink()
    value["leaf_id"] = "00000005" if change == "has-leaf" else None
    if change == "changed-sdk":
        exchange = protocol.exchange
        seen = []

        def changing(*args, **kwargs):
            reply = exchange(*args, **kwargs)
            seen.append(True)
            if len(seen) == 2:
                reply["native"]["leaf_id"] = "00000005"
            return reply

        monkeypatch.setattr(protocol, "exchange", changing)
    request = ReadHistoryRequest(
        selected,
        1,
        cursor=original.cursor if change == "prior-cursor" else None,
        allow_empty=change != "no-opt-in",
    )
    if change is None:
        result = managed.live_read(request)
        assert isinstance(result, MissingHistory) and result.reason == "empty"
        assert len(calls) == 5  # Initial stable read3 + exact empty SDK before/after2.
    elif change == "prior-cursor":
        result = managed.ManagedAdapter().read_history(request)
        assert isinstance(result, MissingHistory) and result.reason == "not_found"
    else:
        with pytest.raises(HistoryConflict):
            managed.live_read(request)
    assert not path.exists()


@pytest.mark.parametrize("change", [None, "suffix", "prefix"])
def test_known_nonphysical_branch_can_only_noop_cold(scope, change):
    selected, _, path, _ = scope
    inactive = dict(
        type="message",
        id="00000006",
        parentId=None,
        timestamp="2026-01-01T00:00:00Z",
        message=dict(role="user", content="inactive branch"),
    )
    path.write_bytes(path.read_bytes() + (json.dumps(inactive) + "\n").encode())
    live = managed.live_read(ReadHistoryRequest(selected, 1))
    assert live.cursor.branch_head == "00000005" and live.cursor.last_record_id == "00000006"
    cold = replace(selected, owner=None, endpoints={})
    if change == "suffix":
        row = {**inactive, "id": "00000007", "parentId": "00000005"}
        path.write_bytes(path.read_bytes() + (json.dumps(row) + "\n").encode())
    elif change == "prefix":
        path.write_bytes(path.read_bytes().replace(b'"cwd":', b'"cwd": ', 1))
    retained = path.read_bytes()
    request = ReadHistoryRequest(cold, 1, live.cursor)
    if change is None:
        result = managed.storage.read_checkpoint(request)
        assert result.cursor == live.cursor and result.events == result.losses == ()
    else:
        with pytest.raises(HistoryConflict):
            managed.storage.read_checkpoint(request)
    assert path.read_bytes() == retained


def test_managed_ram_cache_reuses_decode_but_never_hides_sdk_branch_switch(scope, monkeypatch):
    session, value, file, calls = scope
    decoded = []
    original = managed.history.decode

    def decode(*args, **kwargs):
        decoded.append(kwargs["leaf_id"])
        return original(*args, **kwargs)

    monkeypatch.setattr(managed.history, "decode", decode)
    request = ReadHistoryRequest(session, 1, poll=True, cache={})
    first = managed.live_read(request)
    original_file = file.read_bytes()
    assert managed.live_read(request) is first
    assert decoded == ["00000005"] and len(calls) == 5
    value["leaf_id"] = "00000001"
    changed = managed.live_read(request)
    assert changed.cursor.branch_head == "00000001" and changed is not first
    assert decoded == ["00000005", "00000001"] and len(calls) == 8
    assert file.read_bytes() == original_file


def test_selected_ancestor_can_collect_without_crediting_missing_copied_context(scope, monkeypatch):
    from git_harness import history, history_origins
    from git_harness.session import Target, atomic_json

    session, value, file, _ = scope
    adapter = managed.ManagedAdapter()
    full = adapter.read_history(ReadHistoryRequest(session, 2))
    target = Target(session.launch_directory / "selected-branch.json", session.launch_directory)
    record = {
        "agent_id": session.owner.agent_id,
        "harness": "pi",
        "pi": {"session_id": SID, **session.endpoints},
    }
    record = history_origins.preserve(target, session, data=record)
    record["pi"]["history_import"] = json.dumps(
        {
            "imports": {
                SID: {
                    "canonical": [event.event_id for event in full.events],
                    "native": {
                        event.event_id: history._payload_digest(event) for event in full.events
                    },
                    "location": history_origins.native_location(session),
                }
            },
            "unresolved": None,
        }
    )
    atomic_json(target.path, record)
    store = history.HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.collect(history.SourceIdentity("pi", SID), full.events)
    original = store.snapshot().events
    before_native = file.read_bytes()
    value["leaf_id"] = "00000001"
    monkeypatch.setattr(adapter, "write_history", lambda *_: pytest.fail("automatic replacement"))
    observed = []
    owning_read = adapter.read_history

    def read(request):
        result = owning_read(request)
        observed.append(result)
        assert request.session.owner == session.owner
        assert request.session.endpoints == session.endpoints
        assert result.cursor.branch_head == "00000001"
        assert len(result.events) < len(full.events)
        return result

    monkeypatch.setattr(adapter, "read_history", read)
    history.synchronize(
        store,
        {"pi": adapter},
        {},
        history.SyncRequest(
            2,
            expected_owner=session.owner,
            expected_source=history.SourceIdentity("pi", SID),
            require_owner=True,
        ),
        _poll=True,
    )
    assert len(observed) == 1
    assert store.snapshot().events == original and file.read_bytes() == before_native
    from git_harness import session as core_session

    # This seam supplies the already owning-validated live association; the
    # actual SDK reader still observes the changed leaf and unchanged file.
    monkeypatch.setattr(core_session, "current_session", lambda *a, **k: session)
    with pytest.raises(HistoryConflict, match="copied context"):
        history.synchronize(store, {"pi": adapter}, {}, history.SyncRequest(2, harness="pi"))
    assert store.snapshot().events == original and file.read_bytes() == before_native


def test_full_live_read_ignores_old_import_progress_but_recovery_validates_it(scope):
    from dataclasses import asdict

    from git_harness.harnesses.pi import storage
    from git_harness.history import ProjectionBoundary

    selected, _, file, _ = scope
    full = managed.live_read(ReadHistoryRequest(selected, 2))
    context = json.loads(selected.history_context)
    context["import"] = {
        "projection": asdict(ProjectionBoundary(1, len(full.events), full.events[-1].event_id)),
        "byte_offset": full.cursor.byte_offset,
        "prefix_sha256": full.cursor.prefix_sha256,
        "leaf_id": full.cursor.branch_head,
    }
    legacy = replace(selected, history_context=json.dumps(context))
    original = file.read_bytes()
    file.write_bytes(original.replace(b"SYNTHETIC_USER_MARKER", b"CHANGED_NATIVE_USER"))
    assert file.read_bytes() != original
    result = managed.live_read(ReadHistoryRequest(legacy, 2))
    assert result.projection is None and len(result.events) == len(full.events)
    assert result.events != full.events
    with pytest.raises(HistoryConflict, match="prefix changed"):
        storage.legacy_import_evidence(legacy, 2)
