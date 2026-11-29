"""Real file-only Pi/Core import with synthetic native activity, no Pi process."""

import os
import sys
from dataclasses import replace

import psutil
import pytest

from git_harness.activation import Budget
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ProbeRequest
from git_harness.harnesses.pi import activity, managed, native, protocol, read_context, registration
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
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
    resolve_target,
)
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


@pytest.fixture
def imported(workspace, monkeypatch, processes):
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
    target = Target(workspace.work / "exact.json", workspace.work)
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(30)"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    register(
        target,
        NativeSession(
            "alpha",
            "A",
            workspace.work,
            owner=RuntimeOwner("", identity, "synthetic-alpha-runtime"),
            history_context="synthetic-source-context",
        ),
        source,
        2,
    )
    child.terminate()
    child.wait(timeout=2)
    pi = managed.ManagedAdapter()
    adapters = {"alpha": source, "pi": pi}
    monkeypatch.setattr(native, "supported_platform", lambda: True)
    with pytest.raises(GitHarnessError) as error:
        synchronize(
            HistoryStore(target),
            adapters,
            workspace.environment,
            SyncRequest(2, harness="pi", enable=True),
        )
    assert error.value.code == "native_import_uncertain"
    candidate = HistoryStore(target)._pending()["candidate"]
    session = NativeSession(
        "pi",
        candidate["source"]["session_id"],
        workspace.work,
        history_context=candidate["history_context"],
    )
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
        owner=RuntimeOwner("", process, "pi:" + sid),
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
    captured = registration.captured_origin(target, bare, Budget(2))
    register(target, captured, adapters["pi"], 2, adapters=adapters)
    return captured


def test_common_pending_import_does_not_repeat_without_exact_file_association(imported, workspace):
    target, session, adapters = imported
    path = read_context.decode(session)["session_file"]
    original = path.read_bytes()
    with pytest.raises(GitHarnessError) as error:
        synchronize(
            HistoryStore(target),
            adapters,
            workspace.environment,
            SyncRequest(2, harness="pi", enable=True),
        )
    assert error.value.code == "native_import_uncertain"
    assert (
        HistoryStore(target)._pending()["candidate"]["source"]["session_id"] == session.session_id
    )
    assert list(path.parent.glob("*.jsonl")) == [path] and path.read_bytes() == original
    assert HistoryStore(target).snapshot().pending_import
    assert adapters["pi"].probe(ProbeRequest(session, 2)).available is None
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path)).available
        is None
    )


def test_empty_or_other_same_cwd_selector_is_unknown_without_creating_files(imported, workspace):
    target, session, adapters = imported
    unrelated = workspace.work / "unrelated.json"
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=unrelated)).available
        is None
    )
    assert not unrelated.exists() and not unrelated.with_name(".unrelated.json.runtime").exists()
    # A different existing descriptor in the same cwd supplies no B association.
    other = Target(workspace.work / "other/agent.json", workspace.work)
    other.path.parent.mkdir()
    register(other, NativeSession("alpha", "A", workspace.work), adapters["alpha"], 2)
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
        "pid": reference.owner.process.pid,
        "session_id": session.session_id,
        "launch_directory": str(session.launch_directory),
        "agent_directory": str(origin["agent_directory"]),
        "session_directory": str(origin["session_directory"]),
        "session_file": str(origin["session_file"]),
        "leaf_id": origin["import"]["leaf_id"],
        "idle": True,
        "pending": False,
        "closing": False,
    }


def test_live_native_b_never_becomes_offline_from_ownerless_receipt(imported, monkeypatch):
    target, session, adapters = imported
    reference = native_reference(target, session, adapters)
    assert reference.history_context == session.history_context
    value = sdk_value(session, reference)
    monkeypatch.setattr(
        protocol, "exchange", lambda *_args, **_options: {"status": "current", "native": value}
    )
    request = ProbeRequest(session, 2, registration_path=target.path)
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
            pending = store._pending()
            pending["candidate"]["losses"].append({"reason": "changed.fixture", "count": 1})
            atomic_json(store.import_path, pending)
        return {"status": "current", "native": value}

    monkeypatch.setattr(protocol, "exchange", changed)
    result = adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path))
    assert result.available is None and result.safe_queue is False


def test_unknown_known_backend_lifetime_is_not_treated_as_dead(imported, monkeypatch):
    target, session, adapters = imported
    native_reference(target, session, adapters)
    monkeypatch.setattr(activity, "process_alive", lambda _: None)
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


def test_selected_known_backend_positive_death_can_establish_inactivity(
    imported, processes, workspace
):
    target, session, adapters = imported
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(30)"])
    process = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    native_reference(target, session, adapters, process=process)
    child.terminate()
    child.wait(timeout=2)
    assert (
        adapters["pi"].probe(ProbeRequest(session, 2, registration_path=target.path)).available
        is False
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
    changed = session.history_context.replace('"canonical_revision":1', '"canonical_revision":2')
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
