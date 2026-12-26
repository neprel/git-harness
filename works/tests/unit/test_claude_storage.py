"""Exclusive fresh imports, native prefix validation and justified absence."""

import json
from dataclasses import asdict, replace
from uuid import UUID

import pytest

from git_harness.harnesses.base import MissingHistory, ReadHistoryRequest, WriteHistoryRequest
from git_harness.harnesses.claude import storage
from git_harness.harnesses.claude.history import serialize
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
)
from git_harness.session import NativeSession

SID = "10000000-0000-4000-8000-000000000000"


def request(tmp_path):
    event = PortableEvent(
        "canonical-1",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("same\n世界"),
        Role.USER,
        "2026-11-28T00:00:00Z",
    )
    return WriteHistoryRequest(
        tmp_path,
        {"CLAUDE_CONFIG_DIR": str(tmp_path / "native-home")},
        (
            event,
            replace(
                event, event_id="canonical-2", provenance=replace(event.provenance, record_index=1)
            ),
        ),
        ProjectionBoundary(1, 2, "canonical-2"),
        10,
    )


def test_exclusive_private_fresh_files_and_readback_projection(tmp_path):
    source = request(tmp_path)
    first, second = storage.materialize(source), storage.materialize(source)
    assert (
        first.verified and second.verified and first.session.session_id != second.session.session_id
    )
    path = first.session.history_path
    before = path.read_bytes()
    result = storage.read(
        ReadHistoryRequest(replace(first.session, history_path=None), 10), source.environment
    )
    assert first.projection == source.projection and result.projection is None
    assert first.imported_events == result.events
    assert [e.content.text for e in result.events] == ["same\n世界"] * 2
    assert len({e.event_id for e in result.events}) == 2
    assert path.read_bytes() == before and path.stat().st_mode & 0o777 == 0o600
    sidecar = storage._sidecar_path(
        storage.native_home(source.environment), first.session.session_id
    )
    assert not sidecar.exists()
    assert not list(storage.native_home(source.environment).rglob(".git-harness-import-*"))


def test_native_append_advances_cursor_and_clears_projection(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    before = storage.read(ReadHistoryRequest(native, 10), source.environment)
    event = replace(source.events[0], role=Role.ASSISTANT, content=MessageContent("native append"))
    raw, _ = serialize([event], native.session_id, native.launch_directory)
    record = json.loads(raw)
    record["parentUuid"] = json.loads(native.history_path.read_bytes().splitlines()[-1])["uuid"]
    with native.history_path.open("ab") as stream:
        stream.write((json.dumps(record) + "\n").encode())
    delta = storage.read(ReadHistoryRequest(native, 10, before.cursor), source.environment)
    assert (
        delta.projection is None
        and len(delta.events) == 1
        and delta.events[0].content.text == "native append"
    )
    native.history_path.write_bytes(native.history_path.read_bytes().replace(b"same", b"evil", 1))
    changed = storage.read(ReadHistoryRequest(native, 10), source.environment)
    assert changed.events[0].content.text == "evil\n世界"
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(native, 10, before.cursor), source.environment)


def test_exact_supported_path_attests_absence_without_claiming_empty_history(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    native.history_path.unlink()
    assert isinstance(
        storage.read(ReadHistoryRequest(native, 10), source.environment), MissingHistory
    )
    unknown = NativeSession("claude", SID, tmp_path)
    missing = storage.read(ReadHistoryRequest(unknown, 10), source.environment)
    assert isinstance(missing, MissingHistory) and missing.reason == "not_found"
    supplied = replace(
        unknown,
        history_path=storage.native_home(source.environment)
        / storage._relative(source.environment, tmp_path, SID),
    )
    missing = storage.read(ReadHistoryRequest(supplied, 10), source.environment)
    assert isinstance(missing, MissingHistory) and missing.reason == "not_found"


@pytest.mark.parametrize("kind", ["native", "other-project", "sidecar", "published-session"])
def test_identity_collisions_preserve_all_existing_bytes(tmp_path, monkeypatch, kind):
    source = request(tmp_path)
    home = storage.native_home(source.environment)
    monkeypatch.setattr(storage.uuid, "uuid4", lambda: UUID(SID))
    if kind == "native":
        path = home / storage._relative(source.environment, tmp_path, SID)
    elif kind == "other-project":
        path = home / "projects" / "other-project" / (SID + ".jsonl")
    elif kind == "sidecar":
        path = storage._sidecar_path(home, SID)
    else:
        path = home / "sessions" / "42.json"
    path.parent.mkdir(parents=True)
    original = (
        json.dumps({"sessionId": SID}) if kind == "published-session" else "foreign existing bytes"
    ).encode()
    path.write_bytes(original)
    with pytest.raises(HistoryConflict, match="already exists"):
        storage.materialize(source)
    assert path.read_bytes() == original


@pytest.mark.parametrize("kind", ["native", "sidecar", "project-parent", "sidecar-parent"])
def test_symlinks_are_preserved_without_writes_to_target(tmp_path, monkeypatch, kind):
    source = request(tmp_path)
    home = storage.native_home(source.environment)
    monkeypatch.setattr(storage.uuid, "uuid4", lambda: UUID(SID))
    native_path = home / storage._relative(source.environment, tmp_path, SID)
    path = storage._sidecar_path(home, SID) if kind.startswith("sidecar") else native_path
    if kind.endswith("parent"):
        path = path.parent
    path.parent.mkdir(parents=True)
    target = tmp_path / "untouched"
    if kind.endswith("parent"):
        target.mkdir()
    else:
        target.write_bytes(b"original")
    path.symlink_to(target, target_is_directory=target.is_dir())
    with pytest.raises(HistoryConflict):
        storage.materialize(source)
    assert path.is_symlink()
    assert list(target.iterdir()) == [] if target.is_dir() else target.read_bytes() == b"original"


@pytest.mark.parametrize(
    "change", ["hash", "cursor", "projection", "path", "duplicate", "oversized"]
)
def test_invalid_legacy_import_evidence_refuses_recovery_but_not_full_native_read(tmp_path, change):
    source = request(tmp_path)
    native = storage.materialize(source).session
    path = storage._sidecar_path(storage.native_home(source.environment), native.session_id)
    from git_harness.harnesses.claude import read_context

    home = storage.native_home(source.environment)
    native = replace(native, history_context=read_context.encode(native, home))
    exported = storage.read(ReadHistoryRequest(native, 10), source.environment)
    path.parent.mkdir()
    record = {
        "version": 1,
        "session_id": native.session_id,
        "relative_path": str(native.history_path.relative_to(home)),
        "prefix_sha256": exported.cursor.prefix_sha256,
        "byte_offset": exported.cursor.byte_offset,
        "record_count": exported.cursor.record_count,
        "projection": asdict(source.projection),
    }
    if change == "hash":
        record["prefix_sha256"] = "0" * 64
    elif change == "cursor":
        record["record_count"] += 1
    elif change == "projection":
        record["projection"]["event_count"] = -1
    elif change == "path":
        record["relative_path"] = "../escape"
    raw = json.dumps(record)
    if change == "duplicate":
        raw = raw[:-1] + ',"version":1}'
    if change == "oversized":
        raw += " " * 65537
    path.write_text(raw)
    before = path.read_bytes(), native.history_path.read_bytes()
    with pytest.raises(HistoryConflict):
        storage.legacy_import_evidence(native, 10)
    assert storage.read(ReadHistoryRequest(native, 10), source.environment).events == (
        exported.events
    )
    assert (path.read_bytes(), native.history_path.read_bytes()) == before


@pytest.mark.parametrize("variant", ["custom", "long", "projection", "dry-run", "budget", "home"])
def test_unsupported_inputs_leave_no_native_files(tmp_path, variant):
    source = request(tmp_path)
    if variant == "custom":
        source = replace(
            source, environment={**source.environment, "CLAUDE_CODE_PROJECT_DIR_NAME": "override"}
        )
    elif variant == "long":
        source = replace(source, launch_directory=tmp_path / ("x" * 201))
    elif variant == "projection":
        source = replace(source, projection=ProjectionBoundary(1, 3, "canonical-2"))
    elif variant == "dry-run":
        source = replace(source, dry_run=True)
    elif variant == "budget":
        source = replace(source, timeout=float("nan"))
    elif variant == "home":
        source = replace(source, environment={"CLAUDE_CONFIG_DIR": "relative"})
    with pytest.raises(HistoryConflict):
        storage.materialize(source)
    assert not (tmp_path / "native-home").exists()


def test_supplied_foreign_path_is_not_read(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    foreign = tmp_path / "foreign"
    foreign.write_bytes(native.history_path.read_bytes())
    with pytest.raises(HistoryConflict):
        storage.read(
            ReadHistoryRequest(replace(native, history_path=foreign), 10), source.environment
        )


@pytest.mark.parametrize("symlink", [False, True])
def test_publication_collision_at_link_preserves_existing_target(tmp_path, symlink):
    directory = tmp_path / "native-publication"
    directory.mkdir()
    target = directory / "target"
    existing = directory / "existing"
    existing.write_bytes(b"untouched")
    if symlink:
        target.symlink_to(existing)
    else:
        target.write_bytes(b"untouched")
    with pytest.raises(FileExistsError):
        storage._create(target, b"replacement")
    assert target.read_bytes() == b"untouched" and existing.read_bytes() == b"untouched"
    assert not list(directory.glob(".git-harness-import-*"))


def test_native_import_never_invokes_a_second_receipt_publication(tmp_path, monkeypatch):
    source = request(tmp_path)
    original, paths = storage._create, []

    def create(path, raw):
        assert path.parent.name != ".git-harness-imports"
        paths.append(path)
        return original(path, raw)

    monkeypatch.setattr(storage, "_create", create)
    result = storage.materialize(source)
    assert result.verified and paths == [result.session.history_path]
    assert storage.read(ReadHistoryRequest(result.session, 10), source.environment).events == (
        result.imported_events
    )


def test_unused_old_sidecar_directory_never_blocks_or_changes_native_publication(tmp_path):
    source = request(tmp_path)
    home = storage.native_home(source.environment)
    home.mkdir()
    old = home / ".git-harness-imports"
    old.write_text("existing file")
    result = storage.materialize(source)
    assert result.verified and result.session.history_path.exists()
    assert old.read_text() == "existing file"


@pytest.mark.parametrize("text,image_count", [("text 世界", 1), ("", 2), ("text 世界", 2)])
def test_mixed_message_block_transformation_reports_exact_extra_events(tmp_path, text, image_count):
    from git_harness.history import Image

    source = request(tmp_path)
    images = tuple(Image("image/png", "aW1hZ2UgYnl0ZXM=") for _ in range(image_count))
    event = replace(source.events[0], content=MessageContent(text, images))
    source = replace(source, events=(event,), projection=ProjectionBoundary(1, 1, event.event_id))
    materialized = storage.materialize(source)
    result = storage.read(ReadHistoryRequest(materialized.session, 10), source.environment)
    expected = ([MessageContent(text)] if text else []) + [
        MessageContent("", (image,)) for image in images
    ]
    assert [event.content for event in result.events] == expected
    assert all(event.role == Role.USER for event in result.events)
    assert len({event.event_id for event in result.events}) == len(expected)
    assert result.projection is None and materialized.projection == source.projection
    assert materialized.imported_events == result.events
    assert {loss.reason: loss.count for loss in materialized.losses} == {
        "claude.split_message_blocks": len(expected) - 1
    }


@pytest.mark.parametrize("environment", [{"CLAUDE_CONFIG_DIR": None}, {"HOME": None}])
def test_invalid_home_selection_does_not_fall_back_to_callers_profile(tmp_path, environment):
    source = replace(request(tmp_path), environment=environment)
    with pytest.raises(HistoryConflict, match="home"):
        storage.materialize(source)
    assert not (tmp_path / "native-home").exists()


@pytest.mark.parametrize("record", ["nonnumeric", "oversized", "nonobject", "unrelated"])
def test_published_session_inventory_is_bounded_and_preserves_other_sessions(tmp_path, record):
    source = request(tmp_path)
    home = storage.native_home(source.environment)
    registry = home / "sessions"
    registry.mkdir(parents=True)
    path = registry / ("unknown.json" if record == "nonnumeric" else "42.json")
    minimal = json.dumps({"sessionId": SID}).encode()
    raw = {
        "nonnumeric": b"{}",
        "oversized": minimal + b" " * (65537 - len(minimal)),
        "nonobject": b"[]",
        "unrelated": json.dumps({"sessionId": SID}).encode(),
    }[record]
    path.write_bytes(raw)
    if record == "unrelated":
        result = storage.materialize(source)
        assert result.verified and result.session.session_id != SID
    else:
        with pytest.raises(HistoryConflict, match="published session"):
            storage.materialize(source)
        assert not list(home.rglob("*.jsonl"))
    assert path.read_bytes() == raw


@pytest.mark.parametrize("change", [None, "no-opt-in", "other-sid", "other-birth", "unknown"])
def test_fresh_live_absence_needs_actual_same_native_metadata(tmp_path, monkeypatch, change):
    import os
    from types import SimpleNamespace

    import psutil

    from git_harness.harnesses.claude import metadata
    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner

    source = request(tmp_path)
    storage.native_home(source.environment).mkdir()
    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    selected = NativeSession(
        "claude", SID, tmp_path, owner=RuntimeOwner("fixture-new-launch", identity)
    )
    observations = []

    def observe(home, pid, sid, cwd, timeout):
        observations.append(pid)
        assert home == storage.native_home(source.environment) and 0 < timeout <= 10
        return SimpleNamespace(
            pid=identity.pid,
            created_at=identity.created_at + (change == "other-birth"),
            session_id="other" if change == "other-sid" else SID,
            cwd=tmp_path,
            status="idle",
        )

    monkeypatch.setattr(metadata, "observe", observe)
    if change == "unknown":
        monkeypatch.setattr("git_harness.session.process_alive", lambda _: None)
    selected_request = ReadHistoryRequest(selected, 10, allow_empty=change != "no-opt-in")
    if change is None:
        result = storage.read(selected_request, source.environment)
        assert isinstance(result, MissingHistory) and result.reason == "empty"
    else:
        result = storage.read(selected_request, source.environment)
        assert isinstance(result, MissingHistory) and result.reason == "not_found"
    assert len(observations) == (change not in {"no-opt-in", "unknown"})
    assert not (storage.native_home(source.environment) / "projects").exists()


def test_known_missing_cold_source_reaches_core_saved_choice_without_old_owner(
    tmp_path,
    monkeypatch,
):
    import sys

    from git_harness import launch, session
    from git_harness.harnesses.claude import read_context
    from git_harness.harnesses.claude.adapter import Adapter
    from git_harness.history import HistoryStore, SourceIdentity

    incoming = request(tmp_path)
    native = storage.materialize(incoming).session
    home = storage.native_home(incoming.environment)
    native = replace(native, history_context=read_context.encode(native, home))
    adapter = Adapter()
    exported = adapter.read_history(ReadHistoryRequest(native, 2))
    target = session.Target(tmp_path / "selected.json", tmp_path)
    session.atomic_json(
        target.path,
        {
            "agent_id": "known-source",
            "harness": "claude",
            "claude": {"session_id": native.session_id},
        },
    )
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.collect(SourceIdentity("claude", native.session_id), exported.events)
    from git_harness.history_origins import preserve

    session.atomic_json(
        target.path,
        preserve(target, native, data=session.read_registration(target)),
    )
    native.history_path.unlink()
    assert not storage._sidecar_path(home, native.session_id).exists()
    before = store.pin()
    with monkeypatch.context() as proof:
        proof.setattr(session, "process_alive", lambda _: pytest.fail("old-owner read admission"))
        missing = adapter.read_history(ReadHistoryRequest(native, 2, exported.cursor))
    assert isinstance(missing, MissingHistory) and missing.reason == "not_found"
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    questions = []
    monkeypatch.setattr("builtins.input", lambda prompt: questions.append(prompt) or "no")
    from git_harness.errors import GitHarnessError

    with pytest.raises(GitHarnessError) as error:
        launch.prepare(
            target,
            store,
            {"claude": adapter},
            incoming.environment,
            None,
            2,
            preview=False,
            warning=lambda _: None,
        )
    assert error.value.code == "cancelled" and len(questions) == 1
    assert store.pin() == before and not native.history_path.exists()


@pytest.mark.parametrize("change", ["sid", "format", "hash", "no-origin"])
def test_missing_claude_source_does_not_accept_foreign_or_unbound_cursor(tmp_path, change):
    from git_harness.harnesses.claude import read_context

    incoming = request(tmp_path)
    native = storage.materialize(incoming).session
    home = storage.native_home(incoming.environment)
    native = replace(native, history_context=read_context.encode(native, home))
    cursor = storage.read(ReadHistoryRequest(native, 2), incoming.environment).cursor
    native.history_path.unlink()
    assert not storage._sidecar_path(home, native.session_id).exists()
    if change == "sid":
        cursor = replace(cursor, session_id="another")
    elif change == "format":
        cursor = replace(cursor, format_version="unknown")
    elif change == "hash":
        cursor = replace(cursor, prefix_sha256="invalid")
    else:
        native = replace(native, history_context=None)
    from git_harness.errors import GitHarnessError

    if change == "no-origin":
        missing = storage.read(ReadHistoryRequest(native, 2, cursor), incoming.environment)
        assert isinstance(missing, MissingHistory) and missing.reason == "not_found"
    else:
        with pytest.raises(GitHarnessError):
            storage.read(ReadHistoryRequest(native, 2, cursor), incoming.environment)


def test_full_read_does_not_require_old_import_prefix_receipt(tmp_path):
    source = request(tmp_path)
    written = storage.materialize(source)
    old = storage._sidecar_path(storage.native_home(source.environment), written.session.session_id)
    old.parent.mkdir()
    old.write_bytes(b"{obsolete unparseable progress")
    before = written.session.history_path.read_bytes(), old.read_bytes()
    readback = storage.read(ReadHistoryRequest(written.session, 2), source.environment)
    assert readback.events == written.imported_events
    assert (written.session.history_path.read_bytes(), old.read_bytes()) == before


def test_managed_unchanged_source_reuses_actual_decoder_only_in_parent_ram(tmp_path, monkeypatch):
    source = request(tmp_path)
    written = storage.materialize(source)
    decoded = []
    original = storage.decode

    def decode(*args, **kwargs):
        decoded.append(None)
        return original(*args, **kwargs)

    monkeypatch.setattr(storage, "decode", decode)
    incoming = ReadHistoryRequest(written.session, 2, poll=True, cache={})
    first = storage.read(incoming, source.environment)
    assert storage.read(incoming, source.environment) is first and len(decoded) == 1
    before = written.session.history_path.read_bytes()
    written.session.history_path.write_bytes(before)
    assert storage.read(incoming, source.environment) == first and len(decoded) == 2
    assert written.session.history_path.read_bytes() == before


@pytest.mark.parametrize("context", ["null", "[]", "{}", "not json", 1, {"malformed": True}])
def test_invalid_saved_context_never_falls_through_to_valid_ambient_source(
    tmp_path, monkeypatch, context
):
    source = request(tmp_path)
    native = storage.materialize(source).session
    before = native.history_path.read_bytes()
    monkeypatch.setattr(storage, "_locate", lambda *a: pytest.fail("ambient source fallback"))
    with pytest.raises(HistoryConflict):
        storage.read(
            ReadHistoryRequest(replace(native, history_context=context), 2),
            source.environment,
        )
    assert native.history_path.read_bytes() == before
