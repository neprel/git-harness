"""Only an exact pending sealed Pi candidate qualifies as unlaunched."""

import json
import os
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import Activity, ProbeRequest, SendRequest
from git_harness.harnesses.pi import managed, native, protocol, read_context, storage
from git_harness.history import HistoryConflict, HistoryStore, NativeCursor, SourceIdentity
from git_harness.processes import ProcessIdentity
from git_harness.session import RuntimeOwner, Target, atomic_json, local_boot
from tests.unit.test_pi_storage import incoming as incoming


@pytest.fixture
def candidate(incoming, monkeypatch):
    target = Target(incoming.launch_directory / "agent.json", incoming.launch_directory)
    atomic_json(
        target.path, {"agent_id": "source", "harness": "alpha", "alpha": {"session_id": "A"}}
    )
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.checkpoint(
            SourceIdentity("alpha", "A"),
            incoming.events,
            NativeCursor("alpha", "A", "fixture", 2, "a" * 64),
        )
        written = storage.materialize(
            replace(incoming, events=writer.snapshot.events, projection=writer.snapshot.boundary)
        )
        pending = writer.begin_import("pi")
        writer.record_import_result(
            pending["id"],
            SourceIdentity("pi", written.session.session_id),
            verified=True,
            losses=written.losses,
            history_context=written.session.history_context,
        )
    monkeypatch.setattr(native, "supported_platform", lambda: True)

    def unavailable(*args):
        raise HistoryConflict("synthetic SDK is not current")

    monkeypatch.setattr(managed, "current", unavailable)
    request = ProbeRequest(written.session, 2, registration_path=target.path)
    return SimpleNamespace(**locals())


def test_exact_pending_candidate_is_readonly_not_current_or_send_authority(candidate, monkeypatch):
    value = candidate
    paths = (
        value.target.path,
        value.store.index_path,
        value.store.local_path,
        value.store.import_path,
        value.written.session.history_path,
    )
    before = {path: path.read_bytes() for path in paths}
    state = managed.ManagedAdapter().probe(value.request)
    assert state.available is False and state.status is Activity.OFFLINE
    assert not state.safe_queue and not state.safe_terminal
    assert all(path.read_bytes() == raw for path, raw in before.items())
    monkeypatch.setattr(protocol.socket, "socket", lambda *args: pytest.fail("candidate SDK write"))
    result = managed.ManagedAdapter().send(SendRequest(value.written.session, "literal", 2, None))
    assert result.status is DeliveryStatus.UNAVAILABLE


@pytest.mark.parametrize(
    "change",
    [
        "absent",
        "no-candidate",
        "context",
        "source",
        "projection",
        "extended",
        "mutated",
        "selected",
        "foreign-target",
        "owner",
        "endpoint",
        "backend",
        "alias",
    ],
)
def test_unproven_candidate_is_unknown(candidate, change):
    value = candidate
    request, selected = value.request, value.written.session
    pending = json.loads(value.store.import_path.read_bytes())
    if change == "absent":
        value.store.import_path.unlink()
    elif change == "no-candidate":
        pending.pop("candidate")
        atomic_json(value.store.import_path, pending)
    elif change == "context":
        pending["candidate"]["history_context"] += " "
        atomic_json(value.store.import_path, pending)
    elif change == "source":
        pending["candidate"]["source"]["session_id"] = "another"
        atomic_json(value.store.import_path, pending)
    elif change == "projection":
        pending["boundary"]["canonical_revision"] += 1
        atomic_json(value.store.import_path, pending)
    elif change in {"extended", "mutated"}:
        raw = selected.history_path.read_bytes()
        selected.history_path.write_bytes(raw + b"\n" if change == "extended" else b"x" + raw[1:])
    elif change == "selected":
        atomic_json(
            value.target.path,
            {"agent_id": "source", "harness": "pi", "pi": {"session_id": selected.session_id}},
        )
    elif change == "foreign-target":
        target = value.target.path.parent / "elsewhere/agent.json"
        target.parent.mkdir()
        atomic_json(target, {"agent_id": "other", "harness": "alpha", "alpha": {"session_id": "A"}})
        request = replace(request, registration_path=target)
    elif change == "owner":
        selected = replace(
            selected,
            owner=RuntimeOwner(
                "source", ProcessIdentity(os.getpid(), psutil.Process().create_time())
            ),
        )
    elif change == "endpoint":
        selected = replace(selected, endpoints={"socket": "/old/sdk.sock"})
    elif change == "backend":
        selected = replace(
            selected,
            history_context=read_context.with_backend(
                selected, ProcessIdentity(os.getpid(), psutil.Process().create_time()), local_boot()
            ),
        )
    else:
        raw = selected.history_path.read_bytes()
        selected.history_path.unlink()
        other = selected.history_path.with_suffix(".other")
        other.write_bytes(raw)
        selected.history_path.symlink_to(other)
    result = managed.ManagedAdapter().probe(replace(request, session=selected))
    assert result.available is None and result.status is Activity.UNKNOWN
    assert not result.safe_queue and not result.safe_terminal


@pytest.mark.parametrize("change", ["pending", "canonical", "selection", "file"])
def test_candidate_and_history_basis_are_rechecked_after_read(candidate, monkeypatch, change):
    value = candidate
    read = storage.read_import

    def changing(request):
        result = read(request)
        if change == "pending":
            pending = json.loads(value.store.import_path.read_bytes())
            pending["id"] = "f" * 32
            atomic_json(value.store.import_path, pending)
        elif change == "canonical":
            value.store.local_path.write_bytes(value.store.local_path.read_bytes() + b" ")
        elif change == "selection":
            atomic_json(
                value.target.path,
                {
                    "agent_id": "source",
                    "harness": "pi",
                    "pi": {"session_id": request.session.session_id},
                },
            )
        else:
            request.session.history_path.write_bytes(
                request.session.history_path.read_bytes() + b"\n"
            )
        return result

    monkeypatch.setattr(storage, "read_import", changing)
    assert managed.ManagedAdapter().probe(value.request).available is None
