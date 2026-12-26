"""Real file-only Pi/Core import with synthetic native activity, no Pi process."""

import json
import os
import sys
from dataclasses import replace

import psutil
import pytest

from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest
from git_harness.harnesses.pi import (
    native,
    protocol,
    read_context,
    registration,
    storage,
)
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
from git_harness.history_origins import import_metadata
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    atomic_json,
    read_registration,
    register,
    resolve_target,
    retained_native_sessions,
)
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


@pytest.fixture
def pi_source(workspace, monkeypatch, processes, request):
    for key, value in getattr(request, "param", {}).items():
        workspace.environment[key] = value
        monkeypatch.setenv(key, value)
    source = HistoryHarness("alpha", workspace.root / "native")
    source.create(
        "A",
        (
            PortableEvent(
                "event-A",
                Provenance("alpha", "A", 0),
                EventKind.MESSAGE,
                MessageContent("prior 世界"),
                Role.USER,
                "2026-11-29T00:00:00Z",
            ),
        ),
    )
    target = resolve_target(
        ".", workspace.work, Environment.from_environ(workspace.environment), create=True
    )
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    register(
        target,
        NativeSession(
            "alpha",
            "A",
            workspace.work,
            owner=RuntimeOwner("", identity),
            history_context="synthetic-source-context",
        ),
        source,
        2,
    )
    child.terminate()
    child.wait()
    pi = HARNESSES["pi"]
    adapters = {"alpha": source, "pi": pi}
    monkeypatch.setattr(native, "supported_platform", lambda: True)
    return target, adapters


@pytest.fixture
def imported(pi_source, workspace):
    target, adapters = pi_source
    result = synchronize(
        HistoryStore(target),
        adapters,
        workspace.environment,
        SyncRequest(2, harness="pi", enable=True),
    )
    (session,) = retained_native_sessions(target, "pi", result.target_session_id)
    assert session.session_id == result.target_session_id
    return target, session, adapters


def native_reference(target, session, adapters, *, sid=None, process=None):
    sid = sid or session.session_id
    origin = read_context.decode(session)
    process = process or ProcessIdentity(os.getpid(), psutil.Process().create_time())
    bare = NativeSession(
        "pi",
        sid,
        session.launch_directory,
        {"socket": "/synthetic/endpoint"},
        history_path=origin["session_file"]
        if sid == session.session_id
        else origin["session_directory"] / "other.jsonl",
        owner=RuntimeOwner("", process),
    )
    bare = replace(
        bare,
        history_context=read_context.encode(
            bare,
            agent_dir=origin["agent_directory"],
            session_file=bare.history_path,
            session_dir=origin["session_directory"],
        ),
    )
    captured = bare
    data = register(target, captured, adapters["pi"], 2, adapters=adapters)
    return replace(captured, owner=replace(captured.owner, agent_id=data["agent_id"]))


def test_common_fresh_import_promotes_and_reuses_without_prior_b_owner(imported, workspace):
    target, session, adapters = imported
    path = read_context.decode(session)["session_file"]
    original = path.read_bytes()
    result = synchronize(
        HistoryStore(target),
        adapters,
        workspace.environment,
        SyncRequest(2, harness="pi", enable=True),
    )
    assert result.target_session_id == session.session_id
    assert list(path.parent.glob("*.jsonl")) == [path] and path.read_bytes() == original
    assert not HistoryStore(target).snapshot().pending_import
    assert adapters["pi"].probe(ProbeRequest(session, 2)).available is None
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path)).available
        is None
    )


def test_absent_or_distinct_folder_selector_is_unknown_without_creating_files(imported, workspace):
    target, session, adapters = imported
    unrelated = target.path.with_name("absent.json")
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=unrelated)).available
        is None
    )
    assert not unrelated.exists() and not unrelated.with_name(".unrelated.json.runtime").exists()
    other_folder = workspace.work / "other"
    other_folder.mkdir()
    other = resolve_target(
        ".", other_folder, Environment.from_environ(workspace.environment), create=True
    )
    other.path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(
        other.path,
        {"agent_id": "unrelated-offline", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=other.path)).available
        is None
    )
    alias = workspace.work / "alias.json"
    alias.symlink_to(target.path)
    assert adapters["pi"].probe(ProbeRequest(session, 2, registration_path=alias)).available is None
    selected = resolve_target(
        str(alias), workspace.work, Environment.from_environ(workspace.environment)
    )
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=selected.path)).available
        is None
    )


def sdk_value(session, reference):
    origin = read_context.decode(session)
    return {
        "client_version": "0.80.6",
        "client_entry": "/synthetic/cli.js",
        "client_executable": "/synthetic/node",
        "explicit_extension": False,
        "mode": "tui",
        "pid": reference.owner.process.pid,
        "session_id": session.session_id,
        "launch_directory": str(session.launch_directory),
        "agent_directory": str(origin["agent_directory"]),
        "session_directory": str(origin["session_directory"]),
        "session_file": str(origin["session_file"]),
        "leaf_id": storage.read_checkpoint(ReadHistoryRequest(session, 2)).cursor.branch_head,
        "idle": True,
        "pending": False,
        "closing": False,
    }


def test_live_native_b_requires_actual_sdk_capture_not_ownerless_receipt(imported, monkeypatch):
    target, session, adapters = imported
    reference = native_reference(target, session, adapters)
    assert reference.history_context == session.history_context
    value = sdk_value(session, reference)
    monkeypatch.setattr(
        protocol, "exchange", lambda *_args, **_options: {"status": "current", "native": value}
    )
    monkeypatch.setattr(
        native,
        "observe",
        lambda value, process, cwd: (
            reference.owner.process,
            {native.REGISTRATION: str(target.path)},
        ),
    )
    request = ProbeRequest(reference, 2, registration_path=target.path)
    assert adapters["pi"].probe(request).available is True
    # Positive native writer evidence takes precedence even after file extension.
    path = read_context.decode(session)["session_file"]
    path.write_bytes(path.read_bytes() + b"\n")
    assert adapters["pi"].probe(request).available is True


@pytest.mark.parametrize("change", ["owner-proof", "history-pin"])
def test_changed_selected_records_during_native_observation_remain_unknown(
    imported, monkeypatch, change
):
    target, session, adapters = imported
    reference = native_reference(target, session, adapters)
    value = sdk_value(session, reference)

    def changed(*_args, **_options):
        if change == "owner-proof":
            data = read_registration(target)
            data["agent_id"] = "changed-label"
            atomic_json(target.path, data)
        else:
            store = HistoryStore(target)
            index = json.loads(store.index_path.read_bytes())
            index["losses"].append({"reason": "changed.fixture", "count": 1})
            atomic_json(store.index_path, index)
            assert store.snapshot() is not None
        return {"status": "current", "native": value}

    monkeypatch.setattr(protocol, "exchange", changed)
    monkeypatch.setattr(
        native,
        "observe",
        lambda value, process, cwd: (
            reference.owner.process,
            {native.REGISTRATION: str(target.path)},
        ),
    )
    result = adapters["pi"].probe(ProbeRequest(reference, 2, registration_path=target.path))
    assert result.available is (None if change == "owner-proof" else True)
    assert result.safe_queue is (change == "history-pin")


def test_unknown_known_backend_lifetime_is_not_treated_as_dead(imported, monkeypatch):
    target, session, adapters = imported
    native_reference(target, session, adapters)
    result = adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path))
    assert result.available is None and result.safe_queue is False


@pytest.mark.parametrize("other_sid", [False, True])
def test_live_retired_view_or_different_sid_backend_remains_unknown(
    imported, monkeypatch, other_sid
):
    target, session, adapters = imported
    sid = "20000000-0000-4000-8000-000000000000" if other_sid else None
    native_reference(target, session, adapters, sid=sid)

    def retired(*_args, **_options):
        raise FileNotFoundError("retired endpoint, native Node still alive")

    monkeypatch.setattr(protocol, "exchange", retired)
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path)).available
        is None
    )


def test_completed_import_does_not_infer_inactivity_from_old_backend_death(
    imported, processes, workspace
):
    target, session, adapters = imported
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    process = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    native_reference(target, session, adapters, process=process)
    child.terminate()
    child.wait()
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path)).available
        is None
    )
    result = synchronize(
        HistoryStore(target),
        adapters,
        workspace.environment,
        SyncRequest(2, harness="pi", enable=True),
    )
    assert result.target_session_id == session.session_id
    assert not HistoryStore(target).snapshot().pending_import
    origin = read_context.decode(session)
    assert len(list(origin["session_directory"].glob("*.jsonl"))) == 1


def test_ownerless_import_without_origin_or_with_altered_receipt_stays_unknown(imported):
    target, session, adapters = imported
    assert (
        adapters["pi"]
        .probe(
            ProbeRequest(replace(session, history_context=None), 2, registration_path=target.path)
        )
        .available
        is None
    )

    changed = json.dumps({**json.loads(session.history_context), "harness": "foreign"})
    assert changed != session.history_context
    assert (
        adapters["pi"]
        .probe(
            ProbeRequest(
                replace(session, history_context=changed), 2, registration_path=target.path
            )
        )
        .available
        is None
    )


@pytest.mark.parametrize(
    "pi_source",
    [
        {"GIT_HARNESS_DIR": "custom-state", "GIT_HARNESS_FILE": "custom-session.json"},
    ],
    indirect=True,
)
def test_configured_directory_and_filename_flow_to_actual_import_selection(imported, workspace):
    target, session, adapters = imported
    assert target.path == workspace.work / "custom-state/custom-session.json"
    assert (
        registration.target_for({"launch_directory": str(workspace.work)}, workspace.environment)
        == target
    )
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path)).available
        is None
    )
    assert not (workspace.work / ".harness").exists()


@pytest.mark.parametrize("missing_candidate", [False, True])
def test_uncertain_import_recovers_same_candidate_without_republishing(
    pi_source,
    workspace,
    monkeypatch,
    missing_candidate,
):
    target, adapters = pi_source
    publish, read = storage.materialize, storage.read_checkpoint
    calls, fail = [], [False]

    def published(request):
        result = publish(request)
        calls.append(result.session)
        fail[0] = True
        return result

    def readback(request):
        if fail[0]:
            fail[0] = False
            raise OSError("synthetic postpublication readback failure")
        return read(request)

    monkeypatch.setattr(storage, "materialize", published)
    monkeypatch.setattr(storage, "read_checkpoint", readback)
    with pytest.raises(GitHarnessError) as error:
        synchronize(
            HistoryStore(target),
            adapters,
            workspace.environment,
            SyncRequest(2, harness="pi", enable=True),
        )
    assert error.value.code == "native_history_unavailable" and len(calls) == 1
    pending = import_metadata(read_registration(target)["pi"])["unresolved"]
    assert pending["candidate"] == calls[0].session_id
    path = calls[0].history_path
    prefix = path.read_bytes()
    if missing_candidate:
        from git_harness import launch
        from git_harness.history import HistoryConflict

        path.unlink()
        store = HistoryStore(target)
        pin = store.pin()
        monkeypatch.setattr("builtins.input", lambda _: pytest.fail("pending import fallback"))
        with pytest.raises(
            HistoryConflict, match="known Native import candidate history is missing"
        ):
            launch.prepare(
                target,
                store,
                adapters,
                workspace.environment,
                "pi",
                2,
                preview=False,
                warning=lambda _: None,
            )
        assert (
            store.pin() == pin
            and import_metadata(read_registration(target)["pi"])["unresolved"] == pending
            and len(calls) == 1
        )
        return
    result = synchronize(
        HistoryStore(target),
        adapters,
        workspace.environment,
        SyncRequest(2, harness="pi", enable=True),
    )
    assert result.target_session_id == calls[0].session_id and len(calls) == 1
    assert not HistoryStore(target).snapshot().pending_import
    assert path.read_bytes() == prefix
