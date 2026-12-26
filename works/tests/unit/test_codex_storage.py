"""Fresh imports, exact offline lookup and tamper/replacement boundaries."""

import hashlib
import json
import os
import sqlite3
import sys
from contextlib import closing
from dataclasses import asdict, replace
from pathlib import Path
from uuid import UUID, uuid4

import pytest

from git_harness.harnesses.base import MissingHistory, ReadHistoryRequest, WriteHistoryRequest
from git_harness.harnesses.codex import storage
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

pytestmark = [pytest.mark.unit, pytest.mark.usefixtures("codex_import_provider")]


def request(tmp_path):
    event = PortableEvent(
        "canonical-1",
        Provenance("fake", "source", 0),
        EventKind.MESSAGE,
        MessageContent("same\n世界"),
        Role.USER,
        "2026-11-27T00:00:00Z",
    )
    return WriteHistoryRequest(
        tmp_path,
        {"HOME": str(tmp_path / "private-home")},
        (
            event,
            replace(
                event, event_id="canonical-2", provenance=replace(event.provenance, record_index=1)
            ),
        ),
        ProjectionBoundary(1, 2, "canonical-2"),
        10,
    )


def test_fresh_native_publication_is_private_verified_and_never_reused(tmp_path):
    source = request(tmp_path)
    first = storage.materialize(source)
    second = storage.materialize(source)
    assert (
        first.verified and second.verified and first.session.session_id != second.session.session_id
    )
    path = first.session.history_path
    original = path.read_bytes()
    result = storage.read(ReadHistoryRequest(first.session, 10), source.environment)
    assert first.projection == source.projection and result.projection is None
    assert first.imported_events == result.events
    assert [e.content.text for e in result.events] == ["same\n世界"] * 2
    assert result.events[0].event_id != result.events[1].event_id
    assert path.read_bytes() == original and path.stat().st_mode & 0o777 == 0o600
    assert not list(storage.native_home(source.environment).rglob(".git-harness-import-*"))
    assert not storage._sidecar_path(
        storage.native_home(source.environment), first.session.session_id
    ).exists()


def test_append_validates_original_import_prefix_and_does_not_repeat_projection(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    before = storage.read(ReadHistoryRequest(native, 10), source.environment)
    line = {
        "timestamp": "2026-11-27T01:00:00Z",
        "type": "event_msg",
        "payload": {"type": "agent_message", "message": "new response"},
    }
    with native.history_path.open("ab") as stream:
        stream.write((json.dumps(line) + "\n").encode())
    after = storage.read(ReadHistoryRequest(native, 10, before.cursor), source.environment)
    assert after.projection is None and len(after.events) == 1
    assert after.events[0].content.text == "new response"
    native.history_path.write_bytes(native.history_path.read_bytes().replace(b"same", b"evil", 1))
    changed = storage.read(ReadHistoryRequest(native, 10), source.environment)
    assert changed.events[0].content.text == "evil\n世界"
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(native, 10, before.cursor), source.environment)


def index_row(home, native, path=None, cwd=None, version="0.165.0"):
    database = home / "state_5.sqlite"
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute(
            "CREATE TABLE threads(id TEXT PRIMARY KEY, rollout_path TEXT, "
            "cwd TEXT, cli_version TEXT)"
        )
        connection.execute(
            "INSERT INTO threads VALUES(?,?,?,?)",
            (
                native.session_id,
                str(path or native.history_path),
                str(cwd or native.launch_directory),
                version,
            ),
        )
    return database


def test_exact_readonly_native_index_lookup_and_proved_missing_file(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    home = storage.native_home(source.environment)
    database = index_row(home, native)
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    no_path = replace(native, history_path=None)
    assert (
        storage.read(ReadHistoryRequest(no_path, 10), source.environment).projection is None
    )
    assert hashlib.sha256(database.read_bytes()).hexdigest() == before
    native.history_path.unlink()
    assert isinstance(
        storage.read(ReadHistoryRequest(no_path, 10), source.environment), MissingHistory
    )


@pytest.mark.parametrize(
    "case",
    ["different_path", "different_cwd", "unknown_uuid", "malformed_index"],
)
def test_unknown_or_contradictory_index_is_not_guessed(tmp_path, case):
    source = request(tmp_path)
    native = storage.materialize(source).session
    home = storage.native_home(source.environment)
    if case == "malformed_index":
        (home / "state_5.sqlite").write_text("not a database")
    else:
        index_row(
            home,
            native,
            path=tmp_path / "other.jsonl" if case == "different_path" else None,
            cwd=tmp_path / "other" if case == "different_cwd" else None,
            version="0.166.0" if case == "different_version" else "0.165.0",
        )
    candidate = (
        replace(native, history_path=None, session_id=str(uuid4()))
        if case == "unknown_uuid"
        else native
    )
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(candidate, 10), source.environment)


@pytest.mark.parametrize(
    "case", ["projection", "hash", "cursor", "path_escape", "duplicate", "symlink"]
)
def test_legacy_import_evidence_refuses_bad_recovery_without_blocking_full_read(tmp_path, case):
    source = request(tmp_path)
    native = storage.materialize(source).session
    path = (
        storage.native_home(source.environment)
        / ".git-harness-imports"
        / (native.session_id + ".json")
    )
    home = storage.native_home(source.environment)
    exported = storage.read(ReadHistoryRequest(native, 10), source.environment)
    path.parent.mkdir()
    value = {
        "version": 1, "session_id": native.session_id,
        "relative_path": str(native.history_path.relative_to(home)),
        "prefix_sha256": exported.cursor.prefix_sha256,
        "byte_offset": exported.cursor.byte_offset,
        "record_count": exported.cursor.record_count,
        "projection": asdict(source.projection),
    }
    if case == "projection":
        value["projection"]["event_count"] = -1
    elif case == "hash":
        value["prefix_sha256"] = "0" * 64
    elif case == "cursor":
        value["record_count"] += 1
    elif case == "path_escape":
        value["relative_path"] = "sessions/../../outside-" + native.session_id + ".jsonl"
    path.write_text(json.dumps(value))
    if case == "duplicate":
        path.write_text(json.dumps(value)[:-1] + ',"version":1}')
    elif case == "symlink":
        other = path.with_suffix(".saved")
        path.rename(other)
        path.symlink_to(other)
    else:
        path.write_text(json.dumps(value))
    before = native.history_path.read_bytes()
    with pytest.raises(HistoryConflict):
        storage.legacy_import_evidence(native, 10)
    assert storage.read(ReadHistoryRequest(native, 10), source.environment).events == (
        exported.events
    )
    assert native.history_path.read_bytes() == before


@pytest.mark.parametrize("timeout", [0, -1, float("inf"), float("nan")])
def test_invalid_budget_and_dry_run_never_publish_native_files(tmp_path, timeout):
    source = replace(request(tmp_path), timeout=timeout)
    with pytest.raises(HistoryConflict):
        storage.materialize(source)
    assert not (tmp_path / "private-home").exists()
    with pytest.raises(HistoryConflict):
        storage.materialize(replace(source, timeout=10, dry_run=True))
    assert not (tmp_path / "private-home").exists()


def test_collision_preserves_native_file_and_ownership_evidence(tmp_path, monkeypatch):
    source = request(tmp_path)
    native = storage.materialize(source).session
    original = native.history_path.read_bytes()
    monkeypatch.setattr(storage.uuid, "uuid4", lambda: UUID(native.session_id))
    with pytest.raises(HistoryConflict, match="already exists"):
        storage.materialize(source)
    assert native.history_path.read_bytes() == original
    assert (
        storage.read(ReadHistoryRequest(native, 10), source.environment).projection is None
    )


def test_invalid_projection_and_relative_home_never_publish(tmp_path):
    source = request(tmp_path)
    with pytest.raises(HistoryConflict):
        storage.materialize(replace(source, projection=ProjectionBoundary(1, 3, "different")))
    with pytest.raises(HistoryConflict):
        storage.materialize(replace(source, environment={"CODEX_HOME": "relative"}))
    with pytest.raises(HistoryConflict):
        storage.native_home({})
    assert not (tmp_path / "private-home").exists()


def test_atomic_collision_does_not_follow_or_replace_existing_symlink(tmp_path):
    original = tmp_path / "original"
    original.write_text("keep")
    link = tmp_path / "destination"
    link.symlink_to(original)
    with pytest.raises(FileExistsError):
        storage._create(link, b"new bytes")
    assert original.read_text() == "keep" and link.is_symlink()
    assert not list(tmp_path.glob(".git-harness-import-*"))


def test_unattested_missing_path_is_not_reported_as_proved_absence(tmp_path):
    native_id = str(uuid4())
    native_path = (
        tmp_path
        / "private-home/.codex/sessions/2026/01/01"
        / ("rollout-2026-01-01T00-00-00-" + native_id + ".jsonl")
    )
    native = NativeSession("codex", native_id, tmp_path, history_path=native_path)
    missing = storage.read(
        ReadHistoryRequest(native, 10), {"HOME": str(tmp_path / "private-home")},
    )
    assert isinstance(missing, MissingHistory) and missing.reason == "not_found"
    assert not (tmp_path / "private-home").exists()


def test_changed_native_index_refuses_stale_rollout_snapshot(tmp_path, monkeypatch):
    source = request(tmp_path)
    native = storage.materialize(source).session
    database = index_row(storage.native_home(source.environment), native)
    original_decode = storage.decode

    def advanced(*args, **kwargs):
        result = original_decode(*args, **kwargs)
        with closing(sqlite3.connect(database)) as connection, connection:
            connection.execute(
                "UPDATE threads SET rollout_path=? WHERE id=?",
                (str(tmp_path / "replacement.jsonl"), native.session_id),
            )
        return result

    monkeypatch.setattr(storage, "decode", advanced)
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(replace(native, history_path=None), 10), source.environment)


def test_native_file_fsync_failure_does_not_publish_partial_rollout(tmp_path, monkeypatch):
    destination = tmp_path / "fresh.jsonl"

    def fail(*args):
        raise OSError("synthetic fsync failure")

    monkeypatch.setattr(storage.os, "fsync", fail)
    with pytest.raises(OSError):
        storage._create(destination, b"complete native record\n")
    assert not destination.exists()
    assert not list(tmp_path.glob(".git-harness-import-*"))


def test_import_verification_refuses_changed_published_bytes_and_keeps_evidence(
    tmp_path, monkeypatch
):
    source = request(tmp_path)
    original_create = storage._create

    def changed(path, raw):
        original_create(path, raw)
        if path.suffix == ".jsonl":
            path.write_bytes(raw.replace(b"same", b"evil", 1))

    monkeypatch.setattr(storage, "_create", changed)
    with pytest.raises(HistoryConflict, match="could not be verified"):
        storage.materialize(source)
    home = storage.native_home(source.environment)
    assert len(list(home.glob("sessions/**/*.jsonl"))) == 1
    assert not list((home / ".git-harness-imports").glob("*.json"))


def test_repeated_canonical_identity_cannot_be_materialized(tmp_path):
    source = request(tmp_path)
    duplicate = (source.events[0], source.events[0])
    invalid = replace(
        source, events=duplicate, projection=ProjectionBoundary(1, 2, duplicate[-1].event_id)
    )
    with pytest.raises(HistoryConflict):
        storage.materialize(invalid)
    assert not (tmp_path / "private-home").exists()


def test_native_index_cannot_redirect_reader_into_auth_store(tmp_path, monkeypatch):
    source = request(tmp_path)
    native = storage.materialize(source).session
    home = storage.native_home(source.environment)
    auth = home / "auth.json"
    auth.write_text('{"synthetic":"must remain unread"}')
    index_row(home, native, path=auth)
    original_open = Path.open
    original_descriptor = storage.os.open

    def guarded(path, *args, **kwargs):
        if path == auth:
            raise AssertionError("auth store was opened")
        return original_open(path, *args, **kwargs)

    def guarded_descriptor(path, *args, **kwargs):
        if Path(path) == auth:
            raise AssertionError("auth store was opened by descriptor")
        return original_descriptor(path, *args, **kwargs)

    with monkeypatch.context() as scoped:
        scoped.setattr(storage.os, "open", guarded_descriptor)
        scoped.setattr(Path, "open", guarded)
        with pytest.raises(HistoryConflict, match="supported native history paths"):
            storage.read(
                ReadHistoryRequest(replace(native, history_path=None), 10), source.environment
            )
    assert auth.read_text() == '{"synthetic":"must remain unread"}'


def test_rollout_fifo_is_rejected_without_waiting_for_a_writer(tmp_path, processes):
    source = request(tmp_path)
    native = storage.materialize(source).session
    native.history_path.unlink()
    os.mkfifo(native.history_path)
    program = """
import json,sys
from pathlib import Path
from git_harness.harnesses.codex.storage import read
from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.session import NativeSession
from git_harness.history import HistoryConflict
native=NativeSession('codex',sys.argv[1],Path(sys.argv[2]),history_path=Path(sys.argv[3]))
try:read(ReadHistoryRequest(native,1),json.loads(sys.argv[4]))
except HistoryConflict:print('REJECTED_NONREGULAR')
else:raise AssertionError('nonregular rollout accepted')
"""
    child = processes.spawn(
        [
            sys.executable,
            "-c",
            program,
            native.session_id,
            str(tmp_path),
            str(native.history_path),
            json.dumps(source.environment),
        ]
    )
    stdout, stderr = child.communicate()
    assert child.returncode == 0 and stdout.strip() == b"REJECTED_NONREGULAR", stderr


def test_rollout_symlink_is_not_followed_or_changed(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    link = native.history_path.parent / (
        "rollout-2000-01-01T00-00-00-" + native.session_id + ".jsonl"
    )
    link.symlink_to(native.history_path)
    original = native.history_path.read_bytes()
    with pytest.raises(HistoryConflict, match="regular file"):
        storage.read(ReadHistoryRequest(replace(native, history_path=link), 10), source.environment)
    assert link.is_symlink() and native.history_path.read_bytes() == original


def test_explicit_empty_codex_home_does_not_read_the_default_home(tmp_path):
    with pytest.raises(HistoryConflict):
        storage.native_home({"CODEX_HOME": "", "HOME": str(tmp_path / "private-home")})
    assert not (tmp_path / "private-home").exists()


def test_captured_history_home_survives_environment_change_without_supplied_path(tmp_path):
    from git_harness.harnesses.codex import read_context

    source = request(tmp_path)
    result = storage.materialize(source)
    native = result.session
    assert read_context.home(native) == storage.native_home(source.environment)
    index_row(storage.native_home(source.environment), native)
    no_path = replace(native, history_path=None)
    # A first read has captured this storage choice. Subsequent reads do not
    # inspect even malformed ambient selectors, much less fall back to them.
    read = storage.read(ReadHistoryRequest(no_path, 10), {"CODEX_HOME": "relative-and-wrong"})
    assert read.session.history_path == native.history_path
    assert read.session.history_context == native.history_context
    assert read.projection is None
    assert len(read.events) == len(source.events)


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", True),
        ("version", 2),
        ("client_version", {}),
        ("harness", "other"),
        ("session_id", str(uuid4())),
        ("launch_directory", "/other"),
        ("home", "relative"),
        ("home", "/tmp/../not-canonical"),
        ("home", "\x00"),
    ],
)
def test_bad_captured_origin_never_uses_valid_ambient_home(tmp_path, field, value):
    native = storage.materialize(request(tmp_path)).session
    context = json.loads(native.history_context)
    context[field] = value
    native = replace(native, history_context=json.dumps(context))
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(native, 10), request(tmp_path).environment)


@pytest.mark.parametrize("context", ["null", "[]", "{}", "not json", '{"version":1,"version":1}'])
def test_malformed_origin_refuses_without_fallback(tmp_path, context):
    native = storage.materialize(request(tmp_path)).session
    with pytest.raises(HistoryConflict):
        storage.read(
            ReadHistoryRequest(replace(native, history_context=context), 10),
            request(tmp_path).environment,
        )


def test_context_is_bound_to_original_source_and_cwd_not_runtime_authority(tmp_path):
    native = storage.materialize(request(tmp_path)).session
    assert native.owner is None
    with pytest.raises(HistoryConflict):
        storage.read(
            ReadHistoryRequest(replace(native, session_id=str(uuid4())), 10),
            request(tmp_path).environment,
        )
    relocated_caller = replace(native, launch_directory=tmp_path / "other")
    result = storage.read(ReadHistoryRequest(relocated_caller, 10), request(tmp_path).environment)
    assert result.session.launch_directory == native.launch_directory
    assert result.events


def test_missing_captured_origin_does_not_search_other_home(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    # Rename the captured store out of the way; an unrelated valid home does not
    # repair its missing import/index evidence.
    captured = storage.native_home(source.environment)
    captured.rename(captured.with_name("moved-away"))
    environment = {"CODEX_HOME": str(tmp_path / "different-home")}
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(replace(native, history_path=None), 10), environment)


def test_context_home_alias_change_is_not_silently_followed(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    captured = storage.native_home(source.environment)
    moved = captured.with_name("moved-away")
    captured.rename(moved)
    captured.symlink_to(moved, target_is_directory=True)
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(native, 10), source.environment)


def test_context_encoder_refuses_another_harness(tmp_path):
    from git_harness.harnesses.codex import read_context

    native = storage.materialize(request(tmp_path)).session
    with pytest.raises(HistoryConflict):
        read_context.encode(replace(native, harness="other"), tmp_path)


@pytest.mark.parametrize("context", [1, b"{}", {}])
def test_nonstring_context_is_not_an_ambient_read_request(tmp_path, context):
    native = storage.materialize(request(tmp_path)).session
    with pytest.raises(HistoryConflict):
        storage.read(
            ReadHistoryRequest(replace(native, history_context=context), 10),
            request(tmp_path).environment,
        )


def test_origin_capture_preserves_existing_launch_directory_alias_support(tmp_path):
    from git_harness.harnesses.codex import read_context

    launch = tmp_path / "real-work"
    launch.mkdir()
    alias = tmp_path / "alias-work"
    alias.symlink_to(launch, target_is_directory=True)
    source = replace(request(tmp_path), launch_directory=alias)
    native = storage.materialize(source).session
    context = json.loads(native.history_context)
    assert context["launch_directory"] == str(launch.resolve())
    assert native.launch_directory == alias
    assert read_context.home(native) == storage.native_home(source.environment)
    result = storage.read(ReadHistoryRequest(native, 10), {})
    assert result.projection is None


def test_materialized_header_uses_native_destination_provider(tmp_path, monkeypatch):
    from git_harness.harnesses.codex import import_config

    source = request(tmp_path)
    calls = []

    def selected(cwd, environment, deadline):
        calls.append((cwd, environment))
        assert deadline > storage.time.monotonic()
        return "destination-native-provider", "new-observed-release"

    monkeypatch.setattr(import_config, "provider", selected)
    result = storage.materialize(source)
    header = json.loads(result.session.history_path.read_bytes().splitlines()[0])
    assert header["payload"]["model_provider"] == "destination-native-provider"
    assert header["payload"]["cli_version"] == "new-observed-release"
    assert calls == [(source.launch_directory, source.environment)]
    verified = storage.read(ReadHistoryRequest(result.session, 10), source.environment)
    assert verified.projection is None and verified.events
    assert json.loads(verified.session.history_context)["client_version"] == "new-observed-release"


def test_index_and_opaque_context_release_change_do_not_reject_same_native_origin(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    home = storage.native_home(source.environment)
    index_row(home, native, version="future-release")
    context = json.loads(native.history_context)
    context["client_version"] = "previous-observed-release"
    native = replace(native, history_context=json.dumps(context))
    result = storage.read(ReadHistoryRequest(native, 10), source.environment)
    assert result.events and result.projection is None
    assert result.session.history_context == native.history_context


def test_fresh_read_context_captures_rollout_release_without_a_pin(tmp_path):
    source = request(tmp_path)
    native = storage.materialize(source).session
    records = [json.loads(line) for line in native.history_path.read_text().splitlines()]
    records[0]["payload"]["cli_version"] = "future-observed-release"
    # This is an ordinary source, not a sealed generated import: remove its
    # import sidecar before constructing a fresh unbound read request.
    assert not storage._sidecar_path(
        storage.native_home(source.environment), native.session_id
    ).exists()
    native.history_path.write_text("\n".join(json.dumps(row) for row in records) + "\n")
    native = replace(native, history_context=None)
    result = storage.read(ReadHistoryRequest(native, 10), source.environment)
    assert json.loads(result.session.history_context)["client_version"] == "future-observed-release"


def test_config_lookup_failure_publishes_no_import(tmp_path, monkeypatch):
    from git_harness.harnesses.codex import import_config

    source = request(tmp_path)

    def failed(*args):
        raise HistoryConflict("native config query failed")

    monkeypatch.setattr(import_config, "provider", failed)
    with pytest.raises(HistoryConflict, match="native config query failed"):
        storage.materialize(source)
    home = storage.native_home(source.environment)
    assert not (home / ".git-harness-imports").exists()
    assert not (home / "sessions").exists()


def test_preview_read_and_collision_do_not_resolve_native_config(tmp_path, monkeypatch):
    from git_harness.harnesses.codex import import_config

    source = request(tmp_path)
    native = storage.materialize(source).session
    original = native.history_path.read_bytes()
    monkeypatch.setattr(
        import_config, "provider", lambda *args: pytest.fail("no native config backend permitted")
    )
    assert storage.read(ReadHistoryRequest(native, 10), source.environment).events
    with pytest.raises(HistoryConflict, match="planning"):
        storage.materialize(replace(source, dry_run=True))
    monkeypatch.setattr(storage.uuid, "uuid4", lambda: UUID(native.session_id))
    with pytest.raises(HistoryConflict, match="already exists"):
        storage.materialize(source)
    assert native.history_path.read_bytes() == original


def test_actual_path_or_native_index_read_does_not_require_old_prefix_progress(tmp_path):
    source = request(tmp_path)
    written = storage.materialize(source)
    old = storage._sidecar_path(storage.native_home(source.environment), written.session.session_id)
    old.parent.mkdir()
    old.write_bytes(b"{unparseable old progress")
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
