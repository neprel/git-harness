"""Initialized-index writer and real Core recovery; no Native executable run."""

import json
import os
import sqlite3
import sys
from contextlib import closing
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.antigravity import (
    history,
    native,
    read_context,
    runtime,
    selection,
    storage,
)
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.base import (
    Capability,
    MissingHistory,
    ProbeRequest,
    ReadHistoryRequest,
    Unsupported,
    WriteHistoryRequest,
)
from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
    SourceIdentity,
    SyncRequest,
    canonical_event_id,
    synchronize,
)
from git_harness.session import (
    NativeSession,
    atomic_json,
    read_registration,
    register,
)
from git_harness.session import (
    native_session as selected_native,
)
from tests.support.history_harness import HistoryHarness

OLD = "11111111-1111-4111-8111-111111111111"
TRAJECTORY = "22222222-2222-4222-8222-222222222222"


def events():
    values = []
    for i, role in enumerate((Role.USER, Role.ASSISTANT)):
        provenance = Provenance("source", "original", i)
        values.append(
            PortableEvent(
                canonical_event_id(provenance),
                provenance,
                EventKind.MESSAGE,
                MessageContent("Привет\nλ🙂" if i == 0 else "prior reply"),
                role,
            )
        )
    return tuple(values)


@pytest.fixture
def destination(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    home, work, bin_dir = root / "home", root / "work", root / "bin"
    for directory in (home, work, bin_dir):
        directory.mkdir(exist_ok=True)
    client = bin_dir / "agy"
    client.write_bytes(b"synthetic data only; never execute")
    client.chmod(0o700)
    monkeypatch.setattr(native, "SUPPORTED", True)
    monkeypatch.setattr(runtime.psutil, "process_iter", lambda *args: iter(()))
    env = {
        "HOME": str(home),
        "PATH": str(bin_dir),
        "GIT_HARNESS_DIR": ".sessions",
        "GIT_HARNESS_FILE": "chosen.json",
    }
    profile = home / ".gemini/antigravity-cli"
    (profile / "conversations").mkdir(parents=True)
    data = history.serialize_candidate(events(), OLD, TRAJECTORY, work, "2026-11-30T00:00:00Z")[0]
    index, cache = selection.render(data, OLD, TRAJECTORY, work, "2026-11-30T00:00:00Z")
    (profile / "conversations" / (OLD + ".db")).write_bytes(data)
    (profile / "conversation_summaries.db").write_bytes(index)
    (profile / "jetbox_summaries_proto.pb").write_bytes(cache)
    request = WriteHistoryRequest(
        work, env, events(), ProjectionBoundary(1, 2, events()[-1].event_id), 2
    )
    return request, profile, client


def legacy_receipt(native, request, client):
    from git_harness.history import _cursor_record

    path = read_context.receipt_path(native, Path(request.environment["HOME"]))
    exported = storage.read(ReadHistoryRequest(native, 2))
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(
        path,
        {
            "version": 1,
            "session_id": native.session_id,
            "launch_directory": str(native.launch_directory),
            "client": str(client),
            "target": str(runtime.selected(request.launch_directory, request.environment).path),
            "projection": asdict(request.projection),
            "cursor": _cursor_record(exported.cursor),
        },
    )
    return path


def test_writer_origin_projection_old_history_and_offline_probe(destination, monkeypatch):
    request, profile, _ = destination
    old = (profile / "conversations" / (OLD + ".db")).read_bytes()
    result = Adapter().write_history(request)
    assert result.verified and result.projection == request.projection
    assert result.session.session_id != OLD and result.session.owner is None
    assert (profile / "conversations" / (OLD + ".db")).read_bytes() == old
    monkeypatch.setenv("HOME", "/unrelated/caller")
    readback = storage.read(ReadHistoryRequest(result.session, 2))
    assert [e.content.text for e in readback.events] == [e.content.text for e in request.events]
    assert readback.projection is None and result.imported_events == readback.events
    assert read_context.origin(result.session) is None
    assert read_context.home(result.session) == Path(request.environment["HOME"])
    target = runtime.selected(request.launch_directory, request.environment)
    state = Adapter().probe(ProbeRequest(result.session, 2, registration_path=target.path))
    assert state.available is None
    assert (Capability.WRITE_HISTORY in Adapter().capabilities.supported) is (
        sys.platform in {"linux", "darwin"}
    )
    assert len(list((profile / "conversations").glob("*.db"))) == 2


def test_import_readback_rejects_changed_prefix(destination):
    request, profile, client = destination
    session = Adapter().write_history(request).session
    before = storage.read(ReadHistoryRequest(session, 2))
    legacy_receipt(session, request, client)
    with closing(sqlite3.connect(profile / "conversations" / (session.session_id + ".db"))) as db:
        db.execute("UPDATE steps SET metadata=? WHERE idx=0", (b"changed",))
        db.commit()
    assert storage.read(ReadHistoryRequest(session, 2)).events == before.events
    cursor, projection = read_context.legacy_import_evidence(session, 2)
    assert projection == request.projection
    with pytest.raises(HistoryConflict, match="prefix"):
        storage.read(ReadHistoryRequest(session, 2, cursor))


@pytest.mark.parametrize("change", ["session_id", "home", "projection", "cursor"])
def test_bad_import_receipt_cannot_select_callers_profile(destination, change):
    request, _, client = destination
    session = Adapter().write_history(request).session
    path = legacy_receipt(session, request, client)
    if change in {"session_id", "home"}:
        value = json.loads(session.history_context)
        value[change] = OLD if change == "session_id" else "relative"
        session = replace(session, history_context=json.dumps(value))
    else:
        value = json.loads(path.read_text())
        if change == "projection":
            value[change]["event_count"] = -1
        else:
            value[change]["format_version"] = "old"
        path.write_text(json.dumps(value))
    with pytest.raises(GitHarnessError):
        read_context.legacy_import_evidence(session, 2)
    if change in {"session_id", "home"}:
        with pytest.raises(GitHarnessError):
            storage.read(ReadHistoryRequest(session, 2))
    else:
        assert storage.read(ReadHistoryRequest(session, 2)).events


def test_same_profile_native_in_other_workspace_blocks_before_publication(destination, monkeypatch):
    request, profile, client = destination
    process = SimpleNamespace(
        info={"exe": str(client), "name": "agy", "uids": SimpleNamespace(real=os.geteuid())},
        environ=lambda: {"HOME": request.environment["HOME"]},
    )
    monkeypatch.setattr(runtime.psutil, "process_iter", lambda *args: iter([process]))
    assert isinstance(Adapter().write_history(request), Unsupported)
    assert len(list((profile / "conversations").glob("*.db"))) == 1


def test_failed_readback_is_uncertain_and_never_overwrites_old_history(destination, monkeypatch):
    request, profile, _ = destination

    def fail(*args):
        raise OSError("readback failed")

    monkeypatch.setattr(storage, "read", fail)
    with pytest.raises(GitHarnessError) as caught:
        Adapter().write_history(request)
    assert caught.value.code == "native_import_uncertain"
    assert len(list((profile / "conversations").glob("*.db"))) == 2


@pytest.mark.parametrize("missing_candidate", [False, "missing", "unavailable"])
def test_core_recovers_recorded_import_and_reuses_without_another_write(
    destination,
    monkeypatch,
    missing_candidate,
):
    request, profile, _ = destination
    source = HistoryHarness("source", profile.parent / "synthetic-source")
    from git_harness.harnesses.base import Capability, Unsupported

    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create("original", request.events)
    target = runtime.selected(request.launch_directory, request.environment)
    # Restored offline descriptor supplies history, not native ownership.
    target.path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "source", "source": {"session_id": "original"}},
    )
    store = HistoryStore(target)
    adapters = {"source": source, "antigravity": Adapter()}
    from git_harness import history as core

    complete, fail = core._Synchronization.save_import, [True]

    def interrupted(self, metadata, **kwargs):
        if fail[0] and metadata["unresolved"] is None:
            fail[0] = False
            raise OSError("interrupted before Core import completion")
        return complete(self, metadata, **kwargs)

    monkeypatch.setattr(core._Synchronization, "save_import", interrupted)
    with pytest.raises(OSError, match="interrupted"):
        synchronize(store, adapters, request.environment, SyncRequest(2, harness="antigravity"))
    assert len(list((profile / "conversations").glob("*.db"))) == 2
    if missing_candidate:
        from git_harness import launch
        from git_harness.history_origins import import_metadata

        pending = import_metadata(read_registration(target)["antigravity"])["unresolved"]
        sid = pending["candidate"]
        if missing_candidate == "missing":
            (profile / "conversations" / (sid + ".db")).unlink()
        else:
            original_read = storage.read

            def unavailable(request):
                if request.session.session_id == sid:
                    raise GitHarnessError(
                        "native_history_unavailable",
                        "candidate read unavailable",
                    )
                return original_read(request)

            monkeypatch.setattr(storage, "read", unavailable)
        pin = store.pin()
        monkeypatch.setattr("builtins.input", lambda _: pytest.fail("pending import fallback"))
        with pytest.raises(GitHarnessError):
            launch.prepare(
                target,
                store,
                adapters,
                request.environment,
                "antigravity",
                2,
                preview=False,
                warning=lambda _: None,
            )
        assert store.pin() == pin
        assert import_metadata(read_registration(target)["antigravity"])["unresolved"] == pending
        assert len(list((profile / "conversations").glob("*.db"))) == (
            1 if missing_candidate == "missing" else 2
        )
        return
    recovered = synchronize(
        store, adapters, request.environment, SyncRequest(2, harness="antigravity")
    )
    reused = synchronize(
        store, adapters, request.environment, SyncRequest(2, harness="antigravity")
    )
    assert recovered.target_session_id == reused.target_session_id and reused.direction == "reuse"
    assert len(list((profile / "conversations").glob("*.db"))) == 2
    with store.writer(timeout=2) as writer:
        assert writer.pending_import is None and len(writer.snapshot.events) == 2
    (profile / "conversations" / (reused.target_session_id + ".db")).unlink()
    before = store.pin(), target.path.read_bytes()
    with pytest.raises(GitHarnessError, match="copied context.*absent"):
        synchronize(store, adapters, request.environment, SyncRequest(2, harness="antigravity"))
    assert (store.pin(), target.path.read_bytes()) == before
    assert len(list((profile / "conversations").glob("*.db"))) == 1
    with store.writer(timeout=2) as writer:
        assert writer.pending_import is None and len(writer.snapshot.events) == 2


@pytest.mark.parametrize("state", ["other_home", "missing_home", "unknown", "other_uid"])
def test_profile_inactivity_distinguishes_other_profile_from_unknown_native_writer(
    destination, monkeypatch, state
):
    request, _, client = destination

    def environment():
        if state == "unknown":
            raise runtime.psutil.AccessDenied(123)
        return (
            {"HOME": str(Path(request.environment["HOME"]).parent / "another-home")}
            if state == "other_home"
            else {}
        )

    process = SimpleNamespace(
        info={
            "exe": str(client),
            "name": "agy",
            "uids": SimpleNamespace(real=os.geteuid() + int(state == "other_uid")),
        },
        environ=environment,
    )
    monkeypatch.setattr(runtime.psutil, "process_iter", lambda *args: iter([process]))
    result = Adapter().write_history(request)
    assert isinstance(result, Unsupported) == (state in {"missing_home", "unknown"})


def test_missing_import_history_is_definite_only_while_profile_inactive(destination):
    request, profile, _ = destination
    session = Adapter().write_history(request).session
    (profile / "conversations" / (session.session_id + ".db")).unlink()
    assert isinstance(storage.read(ReadHistoryRequest(session, 2)), MissingHistory)


def test_core_unknown_import_result_remains_pending_without_duplicate_write(
    destination, monkeypatch
):
    request, profile, _ = destination
    source = HistoryHarness("source", profile.parent / "synthetic-source")
    from git_harness.harnesses.base import Capability, Unsupported

    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create("original", request.events)
    target = runtime.selected(request.launch_directory, request.environment)
    # Restored offline descriptor supplies history, not native ownership.
    target.path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "source", "source": {"session_id": "original"}},
    )
    store = HistoryStore(target)
    adapters = {"source": source, "antigravity": Adapter()}
    from git_harness import history as core

    original = core._Synchronization.save_import

    def fail(self, metadata, **kwargs):
        if metadata["unresolved"] is not None and metadata["unresolved"]["candidate"] is not None:
            raise OSError("interrupted before result recording")
        return original(self, metadata, **kwargs)

    monkeypatch.setattr(core._Synchronization, "save_import", fail)
    with pytest.raises(OSError, match="interrupted"):
        synchronize(store, adapters, request.environment, SyncRequest(2, harness="antigravity"))
    monkeypatch.setattr(core._Synchronization, "save_import", original)
    with pytest.raises(GitHarnessError):
        synchronize(store, adapters, request.environment, SyncRequest(2, harness="antigravity"))
    assert len(list((profile / "conversations").glob("*.db"))) == 2


def test_native_enrollment_keeps_import_read_context_and_core_sync_mapping(
    destination, monkeypatch
):
    request, profile, client = destination
    source = HistoryHarness("source", profile.parent / "synthetic-source")
    from git_harness.harnesses.base import Capability, Unsupported

    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create("original", request.events)
    target = runtime.selected(request.launch_directory, request.environment)
    store = HistoryStore(target)
    prior = source.read_history(
        ReadHistoryRequest(NativeSession("source", "original", request.launch_directory), 2)
    )
    from git_harness.history import SourceIdentity

    with store.writer(create=True, timeout=2) as writer:
        writer.collect(SourceIdentity("source", "original"), prior.events)
    adapter = Adapter()
    adapters = {"source": source, "antigravity": adapter}
    imported = synchronize(
        store, adapters, request.environment, SyncRequest(2, harness="antigravity")
    )
    sid = imported.target_session_id
    captured = selected_native(target, read_registration(target)).history_context
    parent = SimpleNamespace(
        pid=123456,
        create_time=lambda: 5.0,
        exe=lambda: str(client),
        cmdline=lambda: [str(client)],
        environ=lambda: request.environment,
        cwd=lambda: str(request.launch_directory),
        uids=lambda: SimpleNamespace(real=os.geteuid()),
    )
    logs = profile / "log"
    logs.mkdir()
    log = logs / "cli-synthetic.log"
    log.write_text(
        f"Starting language server process with pid {parent.pid}\n"
        "Language server will attempt to listen on host localhost\n"
        "Language server listening on random port at 12345 for HTTP\n"
    )
    parent.open_files = lambda: [SimpleNamespace(path=str(log))]
    parent.net_connections = lambda **kwargs: [
        SimpleNamespace(
            status=native.psutil.CONN_LISTEN,
            laddr=SimpleNamespace(port=12345, ip="127.0.0.1"),
        )
    ]
    callback = SimpleNamespace(pid=123457, create_time=lambda: 6.0)
    monkeypatch.setattr(
        runtime,
        "parent",
        lambda payload: (
            parent,
            request.launch_directory,
            Path(request.environment["HOME"]),
            request.environment,
        ),
    )
    monkeypatch.setattr(runtime, "_process", lambda pid: callback if pid == os.getpid() else parent)
    monkeypatch.setattr(native, "_process", lambda pid: parent)
    monkeypatch.setattr(runtime, "process_alive", lambda identity: True)
    import git_harness.session as sessions

    monkeypatch.setattr(sessions, "process_alive", lambda identity: True)
    (profile / "settings.json").write_text(
        json.dumps(
            {
                "statusLine": {
                    "enabled": True,
                    "command": (
                        "exec /synthetic/python -I -B -m "
                        "git_harness.harnesses.antigravity.registration --delegate ''"
                    ),
                }
            }
        )
    )
    observed = runtime.observe(
        {
            "version": "1.5.20",
            "cwd": str(request.launch_directory),
            "conversation_id": sid,
            "agent_state": "idle",
        }
    ).session
    assert read_context.home(observed) == read_context.home(
        replace(observed, history_context=captured)
    )
    register(target, observed, adapter, 2)
    checkpoint = synchronize(
        store, adapters, request.environment, SyncRequest(2, harness="antigravity")
    )
    assert checkpoint.target_session_id == sid
    with store.writer(timeout=2) as writer:
        assert len(writer.snapshot.events) == 2


def test_saved_import_read_resolves_original_directory_after_file_alias_without_owner(destination):
    request, _, _ = destination
    session = Adapter().write_history(request).session
    caller = request.launch_directory / "different-caller"
    caller.mkdir()
    readback = storage.read(ReadHistoryRequest(replace(session, launch_directory=caller), 2))
    assert readback.session.launch_directory == request.launch_directory
    assert readback.projection is None
    assert len(readback.events) == 2


def test_core_recovers_saved_result_from_file_alias_with_different_caller_directory(
    destination, monkeypatch
):
    from git_harness.history import SourceIdentity
    from git_harness.session import Target

    request, profile, _ = destination
    source = HistoryHarness("source", profile.parent / "synthetic-source")
    from git_harness.harnesses.base import Capability, Unsupported

    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create("original", request.events)
    target = runtime.selected(request.launch_directory, request.environment)
    store = HistoryStore(target)
    prior = source.read_history(
        ReadHistoryRequest(NativeSession("source", "original", request.launch_directory), 2)
    )
    with store.writer(create=True, timeout=2) as writer:
        writer.collect(SourceIdentity("source", "original"), prior.events)
    adapters = {"source": source, "antigravity": Adapter()}
    from git_harness import history as core

    original = core._Synchronization.save_import

    def fail(self, metadata, **kwargs):
        if metadata["unresolved"] is None:
            raise OSError("before completion")
        return original(self, metadata, **kwargs)

    monkeypatch.setattr(core._Synchronization, "save_import", fail)
    with pytest.raises(OSError, match="before completion"):
        synchronize(store, adapters, request.environment, SyncRequest(2, harness="antigravity"))
    monkeypatch.setattr(core._Synchronization, "save_import", original)
    caller = request.launch_directory / "different-caller"
    caller.mkdir()
    alias = HistoryStore(Target(target.path, caller))
    recovered = synchronize(
        alias, adapters, request.environment, SyncRequest(2, harness="antigravity")
    )
    assert recovered.direction in {"recover", "reuse"}
    assert len(list((profile / "conversations").glob("*.db"))) == 2


def test_valid_native_read_does_not_require_an_old_runtime_scope(destination, monkeypatch):
    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner

    request, _, _ = destination
    session = Adapter().write_history(request).session
    owner = RuntimeOwner("", ProcessIdentity(123456, 1.0))
    monkeypatch.setattr(runtime, "current", lambda *args: pytest.fail("runtime admission for read"))
    result = storage.read(ReadHistoryRequest(replace(session, owner=owner), 2))
    assert result.projection is None
    assert [event.content.text for event in result.events] == [
        event.content.text for event in request.events
    ]


@pytest.mark.parametrize("with_images", [False, True])
@pytest.mark.parametrize("with_compaction", [False, True])
def test_core_imports_linked_error_tool_projection_and_reuses_without_duplicate_native_history(
    destination,
    with_images,
    with_compaction,
):
    from git_harness.history import (
        CompactionContent,
        Image,
        SourceIdentity,
        ToolCallContent,
        ToolResultContent,
    )

    request, profile, _ = destination
    source = HistoryHarness("source", profile.parent / "portable-source")
    values = list(events())
    pictures = (Image("image/png", "eA=="),) if with_images else ()
    values[0] = replace(values[0], content=MessageContent(values[0].content.text, pictures))
    for index, kind, content in [
        (2, EventKind.TOOL_CALL, ToolCallContent("call-A", "read", {"path": "λ/世界"})),
        (
            3,
            EventKind.TOOL_RESULT,
            ToolResultContent("call-A", "controlled failure", pictures, is_error=True),
        ),
    ]:
        provenance = Provenance("source", "original", index)
        values.append(PortableEvent(canonical_event_id(provenance), provenance, kind, content))
    if with_compaction:
        provenance = Provenance("source", "original", 4)
        values.append(
            PortableEvent(
                canonical_event_id(provenance),
                provenance,
                EventKind.COMPACTION,
                CompactionContent("public summary λ"),
            )
        )
    source.create("original", values)
    target = runtime.selected(request.launch_directory, request.environment)
    prior = source.read_history(
        ReadHistoryRequest(NativeSession("source", "original", request.launch_directory), 2)
    )
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.collect(SourceIdentity("source", "original"), prior.events)
    before = store.snapshot().events
    registry = {"source": source, "antigravity": Adapter()}
    result = synchronize(
        store, registry, request.environment, SyncRequest(2, harness="antigravity")
    )
    assert result.target_session_id != OLD
    assert store.snapshot().events == before
    assert any(
        x.reason == "antigravity.tool_role_normalized" and x.count == 2
        for x in result.projection_losses
    )
    native_session = selected_native(target, read_registration(target))
    read = storage.read(ReadHistoryRequest(native_session, 2))
    assert [e.content for e in read.events] == [e.content for e in before]
    assert read.events[3].content.is_error
    if with_compaction:
        assert read.events[-1].content == CompactionContent("public summary λ")
        assert any(
            v.reason == "antigravity.compaction_boundary_normalized" and v.count == 1
            for v in result.projection_losses
        )
    files = sorted((profile / "conversations").glob("*.db"))
    index = store.index_path.read_bytes()
    reused = synchronize(
        store, registry, request.environment, SyncRequest(2, harness="antigravity")
    )
    assert reused.target_session_id == result.target_session_id and reused.direction == "reuse"
    assert store.index_path.read_bytes() == index
    assert sorted((profile / "conversations").glob("*.db")) == files


def test_imported_destination_probe_refuses_another_selected_core_target(destination, monkeypatch):
    request, profile, client = destination
    written = Adapter().write_history(request)
    monkeypatch.setattr(
        runtime, "require_inactive_profile", lambda *a, **k: pytest.fail("foreign target scanned")
    )
    state = Adapter().probe(
        ProbeRequest(written.session, 1, registration_path=request.launch_directory / "other.json")
    )
    assert state.available is None and state.status.value == "unknown"


@pytest.mark.parametrize("missing", ["executable", "profile"])
def test_preflight_names_setup_without_initializing_profile(destination, monkeypatch, missing):
    request, profile, client = destination
    if missing == "executable":
        client.unlink()
        expected = "executable is unavailable"
    else:
        (profile / "conversation_summaries.db").unlink()
        expected = "native profile is not initialized"
    before = {p.relative_to(profile): p.read_bytes() for p in profile.rglob("*") if p.is_file()}
    result = Adapter().write_history(request)
    assert isinstance(result, Unsupported) and expected in result.reason
    assert str(profile) not in result.reason
    assert before == {
        p.relative_to(profile): p.read_bytes() for p in profile.rglob("*") if p.is_file()
    }


def test_core_keeps_named_preflight_reason_and_aborts_import_intent(destination):
    request, profile, client = destination
    source = HistoryHarness("source", profile.parent / "synthetic-source")
    from git_harness.harnesses.base import Capability, Unsupported

    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create("original", request.events)
    target = runtime.selected(request.launch_directory, request.environment)
    target.path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "source", "source": {"session_id": "original"}},
    )
    client.unlink()
    store = HistoryStore(target)
    with pytest.raises(GitHarnessError, match="Antigravity executable is unavailable") as caught:
        synchronize(
            store,
            {"source": source, "antigravity": Adapter()},
            request.environment,
            SyncRequest(2, harness="antigravity"),
        )
    assert caught.value.code == "unsupported" and caught.value.exit_code == 4
    assert caught.value.user_message == "Cannot start: install agy and check PATH."
    assert store._pending() is None


@pytest.mark.parametrize("state", ["active", "unknown"])
def test_profile_refusal_retains_bounded_diagnosis_and_human_action(
    destination, monkeypatch, state
):
    import psutil

    request, profile, client = destination
    before = {p.name: p.read_bytes() for p in profile.iterdir() if p.is_file()}

    def environment():
        if state == "unknown":
            raise psutil.AccessDenied(123)
        return {"HOME": request.environment["HOME"]}

    process = SimpleNamespace(
        info={"exe": str(client), "name": "agy", "uids": SimpleNamespace(real=os.geteuid())},
        environ=environment,
    )
    monkeypatch.setattr(runtime.psutil, "process_iter", lambda *a: iter([process]))
    result = Adapter().write_history(request)
    assert isinstance(result, Unsupported)
    if state == "active":
        assert "profile is active" in result.reason
        assert "another session is using" in result.user_message
    else:
        assert "inactivity is unknown" in result.reason
        assert "could not be verified" in result.user_message
    assert "Antigravity" not in result.user_message and str(profile) not in result.reason
    assert before == {p.name: p.read_bytes() for p in profile.iterdir() if p.is_file()}


@pytest.mark.parametrize("active", [False, True])
@pytest.mark.parametrize("kind", ["os", "conflict"])
def test_import_failure_closed_diagnostic_preserves_cause_and_existing_export(
    destination, monkeypatch, capsys, tmp_path, active, kind
):
    from git_harness import diagnostics
    from tests.native.cycle_controller import export_diagnostics

    request, profile, _ = destination
    target = runtime.selected(request.launch_directory, request.environment)
    error = (
        PermissionError(13, "PRIVATE BODY /private/profile")
        if kind == "os"
        else HistoryConflict("PRIVATE BODY")
    )

    def fail(*args):
        raise error

    monkeypatch.setattr(storage, "read", fail)

    def operation():
        return Adapter().write_history(request)

    with pytest.raises(GitHarnessError) as caught:
        if active:
            diagnostics.run_with_diagnostics(target, operation)
        else:
            operation()
    assert caught.value.code == "native_import_uncertain"
    assert int(caught.value.exit_code) == 5
    assert caught.value.__cause__ is error
    log = target.path.parent / "diagnostics.log"
    if active:
        text = log.read_text()
        assert f"exception_class={type(error).__name__}" in text
        assert "exception_file=write.py" in text and "exception_function=write" in text
        assert f"exception_errno={13 if kind == 'os' else 'unknown'}" in text
        assert "PRIVATE" not in text and str(profile) not in text
        out = tmp_path / "export"
        out.mkdir()
        case = SimpleNamespace(target=target, env={}, report={"result": "failed"})
        export_diagnostics(case, out)
        log.unlink()
        retained = json.loads((out / "diagnostics.json").read_text())
        assert retained["text"] == text
    else:
        assert not log.exists()
    captured = capsys.readouterr()
    assert not captured.out and not captured.err


def test_import_diagnostic_observer_error_preserves_original_failure(destination, monkeypatch):
    from git_harness import diagnostics

    request, _, _ = destination
    original = ValueError("PRIVATE BODY")

    def fail(*args):
        raise original

    def observer(*args):
        raise OSError("observer unavailable")

    monkeypatch.setattr(storage, "read", fail)
    monkeypatch.setattr(diagnostics, "warn_exception", observer)
    with pytest.raises(GitHarnessError) as caught:
        Adapter().write_history(request)
    assert caught.value.code == "native_import_uncertain"
    assert caught.value.__cause__ is original and int(caught.value.exit_code) == 5


def test_successful_import_has_no_failure_diagnostic(destination):
    from git_harness import diagnostics

    request, _, _ = destination
    target = runtime.selected(request.launch_directory, request.environment)
    result = diagnostics.run_with_diagnostics(target, lambda: Adapter().write_history(request))
    assert result.verified
    assert (
        "Antigravity native import unverified"
        not in (target.path.parent / "diagnostics.log").read_text()
    )


def test_known_missing_source_reaches_core_saved_choice_without_inactivity(
    destination,
    monkeypatch,
):
    import sys

    from git_harness import launch
    from git_harness.session import atomic_json

    request, profile, _ = destination
    adapter = Adapter()
    native_session = adapter.write_history(request).session
    exported = adapter.read_history(ReadHistoryRequest(native_session, 2))
    target = runtime.selected(request.launch_directory, request.environment)
    target.path.parent.mkdir(exist_ok=True)
    atomic_json(
        target.path,
        {
            "agent_id": "known-source",
            "harness": "antigravity",
            "antigravity": {"session_id": native_session.session_id},
        },
    )
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.collect(SourceIdentity("antigravity", native_session.session_id), exported.events)
    from git_harness.history_origins import preserve

    atomic_json(target.path, preserve(target, native_session, data=read_registration(target)))
    path = profile / "conversations" / (native_session.session_id + ".db")
    path.unlink()
    before = store.pin()
    monkeypatch.setattr(
        runtime,
        "require_inactive_profile",
        lambda *a, **k: pytest.fail("read absence must not require inactive Native writers"),
    )
    result = adapter.read_history(ReadHistoryRequest(native_session, 2, exported.cursor))
    assert isinstance(result, MissingHistory) and result.reason == "not_found"
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    questions = []
    monkeypatch.setattr("builtins.input", lambda prompt: questions.append(prompt) or "no")
    with pytest.raises(GitHarnessError) as error:
        launch.prepare(
            target,
            store,
            {"antigravity": adapter},
            request.environment,
            None,
            2,
            preview=False,
            warning=lambda _: None,
        )
    assert error.value.code == "cancelled" and len(questions) == 1
    assert store.pin() == before and not path.exists()


@pytest.mark.parametrize("change", ["sid", "format", "hash", "offset", "no-origin"])
def test_missing_ag_source_does_not_accept_foreign_or_unbound_cursor(destination, change):
    request, profile, _ = destination
    adapter = Adapter()
    native_session = adapter.write_history(request).session
    cursor = adapter.read_history(ReadHistoryRequest(native_session, 2)).cursor
    (profile / "conversations" / (native_session.session_id + ".db")).unlink()
    if change == "sid":
        cursor = replace(cursor, session_id="another")
    elif change == "format":
        cursor = replace(cursor, format_version="unknown")
    elif change == "hash":
        cursor = replace(cursor, prefix_sha256="invalid")
    elif change == "offset":
        cursor = replace(cursor, byte_offset=1)
    else:
        native_session = replace(native_session, history_context=None, runtime_context=None)
    with pytest.raises(GitHarnessError):
        adapter.read_history(ReadHistoryRequest(native_session, 2, cursor))


def test_actual_readback_identities_return_without_creating_prefix_receipt(destination):
    request, profile, _ = destination
    previous = (profile / "conversations" / (OLD + ".db")).read_bytes()
    written = Adapter().write_history(request)
    actual = storage.read(ReadHistoryRequest(written.session, 2))
    assert written.verified and written.projection == request.projection
    assert written.imported_events == actual.events and actual.projection is None
    assert all(
        event.provenance.session_id == written.session.session_id
        for event in written.imported_events
    )
    assert not read_context.receipt_path(
        written.session, Path(request.environment["HOME"])
    ).exists()
    assert (profile / "conversations" / (OLD + ".db")).read_bytes() == previous


def test_native_database_read_ignores_old_progress_receipt_without_modifying_it(destination):
    request, profile, _ = destination
    written = Adapter().write_history(request)
    old = read_context.receipt_path(written.session, Path(request.environment["HOME"]))
    old.parent.mkdir()
    old.write_bytes(b"{old progress, no longer admission")
    before = (
        old.read_bytes(),
        (profile / "conversations" / (written.session.session_id + ".db")).read_bytes(),
    )
    actual = storage.read(ReadHistoryRequest(written.session, 2))
    assert actual.events == written.imported_events
    assert (
        old.read_bytes(),
        (profile / "conversations" / (written.session.session_id + ".db")).read_bytes(),
    ) == before


def test_managed_sqlite_cache_rechecks_wal_before_reusing_decoded_source(destination, monkeypatch):
    request, _, _ = destination
    written = Adapter().write_history(request)
    decoded = []
    original = storage.decode

    def decode(*args, **kwargs):
        decoded.append(None)
        return original(*args, **kwargs)

    monkeypatch.setattr(storage, "decode", decode)
    incoming = ReadHistoryRequest(written.session, 2, poll=True, cache={})
    first = storage.read(incoming)
    assert storage.read(incoming) is first and len(decoded) == 1
    with sqlite3.connect(first.session.history_path) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE cache_test(value TEXT)")
        db.execute("INSERT INTO cache_test VALUES('new committed Native state')")
        db.commit()
        assert storage.read(incoming).events == first.events and len(decoded) == 2


def test_actual_association_probe_never_consults_old_import_progress(destination, monkeypatch):
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner

    request, _, _ = destination
    written = Adapter().write_history(request)
    selected = replace(
        written.session,
        owner=RuntimeOwner(
            "actual-association",
            ProcessIdentity(os.getpid(), runtime.psutil.Process().create_time()),
        ),
    )
    monkeypatch.setattr(
        read_context,
        "origin",
        lambda *_: pytest.fail("old import receipt admission"),
    )
    expected = ProbeResult(True, Activity.IDLE, "owning current association", safe_queue=True)
    calls = []

    def current(native_session, timeout):
        calls.append(native_session)
        assert native_session == selected and timeout > 0
        return expected

    monkeypatch.setattr(runtime, "current_selected", current)
    assert Adapter().probe(ProbeRequest(selected, 2)) is expected and calls == [selected]
