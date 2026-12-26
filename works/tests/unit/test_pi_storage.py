"""File-only Pi projections reuse the accepted codec and existing opaque context."""

import json
from dataclasses import asdict, replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest, WriteHistoryRequest
from git_harness.harnesses.pi import managed, read_context, storage
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def incoming(workspace):
    events = tuple(
        PortableEvent(
            f"event-{index}",
            Provenance("alpha", "A", index),
            EventKind.MESSAGE,
            MessageContent(text),
            role,
            "2026-11-29T00:00:00Z",
        )
        for index, (role, text) in enumerate(
            [
                (Role.USER, "repeated 世界"),
                (Role.ASSISTANT, "repeated 世界"),
            ]
        )
    )
    return WriteHistoryRequest(
        workspace.work,
        workspace.environment,
        events,
        ProjectionBoundary(2, 2, events[-1].event_id),
        2,
    )


def test_exclusive_publication_returns_copied_identities_without_progress_context(incoming):
    first = storage.materialize(incoming)
    path = first.session.history_path
    original = path.read_bytes()
    origin = read_context.decode(first.session)
    result = storage.read_checkpoint(ReadHistoryRequest(first.session, 2))
    assert [event.content.text for event in result.events] == [
        event.content.text for event in incoming.events
    ]
    assert first.projection == incoming.projection and result.projection is None
    assert first.imported_events == result.events and "import" not in origin
    assert path.stat().st_mode & 0o777 == 0o600
    assert path.parent.name == "--" + str(incoming.launch_directory)[1:].replace("/", "-") + "--"
    assert not (origin["agent_directory"] / ".git-harness-imports").exists()
    second = storage.materialize(incoming)
    assert second.session.session_id != first.session.session_id and path.read_bytes() == original
    assert first.verified is True
    assert {loss.reason: loss.count for loss in first.losses} == {
        "pi.added_model_usage_metadata": 1,
        "pi.timestamp_format_normalized": 2,
    }
    # No exact Core selector/association: sealed bytes alone are not inactivity.
    assert managed.ManagedAdapter().probe(ProbeRequest(first.session, 2)).available is None


@pytest.mark.parametrize("change", ["dry-run", "count", "last", "revision", "duplicate"])
def test_invalid_projection_is_rejected_before_any_native_file(incoming, change):
    if change == "dry-run":
        request = replace(incoming, dry_run=True)
    elif change == "count":
        request = replace(incoming, projection=replace(incoming.projection, event_count=1))
    elif change == "last":
        request = replace(incoming, projection=replace(incoming.projection, last_event_id="other"))
    elif change == "revision":
        request = replace(
            incoming, projection=replace(incoming.projection, canonical_revision=True)
        )
    else:
        request = replace(
            incoming,
            events=(incoming.events[0], incoming.events[0]),
            projection=replace(incoming.projection, last_event_id=incoming.events[0].event_id),
        )
    with pytest.raises(GitHarnessError):
        storage.materialize(request)
    folder = (
        read_context.agent_directory(incoming.environment, incoming.launch_directory) / "sessions"
    )
    assert not folder.exists()


@pytest.mark.parametrize("change", ["prefix", "leaf", "counter", "projection", "extra"])
def test_import_receipt_never_repairs_a_changed_or_malformed_origin(incoming, change):
    written = storage.materialize(incoming)
    session = written.session
    value = json.loads(session.history_context)
    exported = storage.read_checkpoint(ReadHistoryRequest(session, 2))
    value["import"] = {
        "projection": asdict(incoming.projection),
        "byte_offset": exported.cursor.byte_offset,
        "prefix_sha256": exported.cursor.prefix_sha256,
        "leaf_id": exported.cursor.branch_head,
    }
    if change == "prefix":
        session.history_path.write_bytes(
            session.history_path.read_bytes().replace(b"repeated", b"modified", 1)
        )
    elif change == "leaf":
        value["import"]["leaf_id"] = "ffffffff"
    elif change == "counter":
        value["import"]["byte_offset"] = True
    elif change == "projection":
        value["import"]["projection"]["event_count"] = -1
    else:
        value["import"]["extra"] = "no"
    with pytest.raises(GitHarnessError):
        storage.legacy_import_evidence(
            replace(session, history_context=json.dumps(value)),
            2,
        )


def test_extended_ownerless_file_does_not_guess_a_native_active_leaf(incoming):
    result = storage.materialize(incoming)
    path = result.session.history_path
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(HistoryConflict, match="divergent branch"):
        storage.read_checkpoint(ReadHistoryRequest(result.session, 2))


def test_ended_import_checkpoints_linear_suffix_without_duplicates(incoming, monkeypatch):
    written = storage.materialize(incoming)
    before = storage.read_checkpoint(ReadHistoryRequest(written.session, 2))
    path = written.session.history_path
    record = {
        "type": "message",
        "id": "1234abcd",
        "parentId": before.cursor.branch_head,
        "timestamp": "2026-12-18T00:00:00Z",
        "message": {"role": "user", "content": [{"type": "text", "text": "new native turn"}]},
    }
    with path.open("ab") as stream:
        stream.write((json.dumps(record) + "\n").encode())
    delta = storage.read_checkpoint(ReadHistoryRequest(written.session, 2, before.cursor))
    assert [event.content.text for event in delta.events] == ["new native turn"]
    assert delta.projection is None
    repeated = storage.read_checkpoint(ReadHistoryRequest(written.session, 2, delta.cursor))
    assert repeated.events == () and repeated.cursor == delta.cursor


@pytest.mark.parametrize("change", ["divergent", "partial", "unknown-owner"])
def test_cold_suffix_preserves_branch_and_waits_for_complete_records(incoming, monkeypatch, change):
    written = storage.materialize(incoming)
    before = storage.read_checkpoint(ReadHistoryRequest(written.session, 2))
    path = written.session.history_path
    parent = before.cursor.branch_head
    record = {
        "type": "message",
        "id": "1234abcd",
        "parentId": parent,
        "timestamp": "2026-12-18T00:00:00Z",
        "message": {"role": "user", "content": [{"type": "text", "text": "new"}]},
    }
    suffix = (json.dumps(record) + "\n").encode()
    if change == "divergent":
        suffix += (json.dumps({**record, "id": "abcd1234"}) + "\n").encode()
    elif change == "partial":
        suffix = suffix[:-1]
    path.write_bytes(path.read_bytes() + suffix)
    retained = path.read_bytes()
    request = ReadHistoryRequest(written.session, 2, before.cursor)
    if change == "divergent":
        with pytest.raises(HistoryConflict):
            storage.read_checkpoint(request)
    else:
        value = storage.read_checkpoint(request)
        if change == "partial":
            assert value.events == () and value.cursor == before.cursor
            path.write_bytes(retained + b"\n")
            value = storage.read_checkpoint(request)
        assert [event.content.text for event in value.events] == ["new"]
        again = storage.read_checkpoint(replace(request, cursor=value.cursor))
        assert again.events == again.losses == () and again.cursor == value.cursor
    assert path.read_bytes() == retained + (b"\n" if change == "partial" else b"")


def test_ended_import_empty_error_edit_checkpoints_without_rewriting_or_duplication(
    incoming, monkeypatch
):
    written = storage.materialize(incoming)
    before = storage.read_checkpoint(ReadHistoryRequest(written.session, 2))
    path = written.session.history_path
    original = path.read_bytes()
    seen = {json.loads(line).get("id") for line in original.splitlines()}
    error_id, edit_id = [f"{i:08x}" for i in range(16) if f"{i:08x}" not in seen][:2]
    stamp = "2026-12-23T00:00:00Z"
    appended = [
        {
            "type": "message",
            "id": error_id,
            "parentId": before.cursor.branch_head,
            "timestamp": stamp,
            "message": {
                "role": "assistant",
                "content": [],
                "stopReason": "error",
                "api": "openai-completions",
                "provider": "synthetic",
                "model": "synthetic",
                "timestamp": 1797984000000,
            },
        },
        {
            "type": "context_edit",
            "id": edit_id,
            "parentId": error_id,
            "timestamp": stamp,
            "targetId": error_id,
            "replacement": None,
        },
    ]
    path.write_bytes(original + b"".join((json.dumps(row) + "\n").encode() for row in appended))
    retained = path.read_bytes()
    delta = storage.read_checkpoint(ReadHistoryRequest(written.session, 2, before.cursor))
    assert delta.events == () and delta.cursor.branch_head == edit_id
    assert delta.cursor.byte_offset == len(retained)
    assert any(loss.reason == "pi.empty_error_context_edit" for loss in delta.losses)
    again = storage.read_checkpoint(ReadHistoryRequest(written.session, 2, delta.cursor))
    assert again.events == () and again.losses == () and again.cursor == delta.cursor
    assert path.read_bytes() == retained and retained.startswith(original)


@pytest.mark.parametrize("owner_state", ["unowned-import", "live", "unknown", "ended"])
def test_sdk_empty_edit_cold_read_is_independent_of_original_owner(
    incoming, processes, monkeypatch, owner_state
):
    import sys

    import psutil

    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner

    written = storage.materialize(incoming)
    selected = written.session
    original = storage.read_checkpoint(ReadHistoryRequest(selected, 2))
    path = selected.history_path
    prefix = path.read_bytes()
    stamp = "2026-12-24T00:00:00Z"
    rows = [
        dict(
            type="message",
            id="1234abc0",
            parentId=original.cursor.branch_head,
            timestamp=stamp,
            message=dict(
                role="assistant",
                content=[],
                stopReason="error",
                api="openai-completions",
                provider="fixture",
                model="test",
                timestamp=1798070400000,
            ),
        ),
        dict(
            type="context_edit",
            id="1234abc1",
            parentId="1234abc0",
            timestamp=stamp,
            targetId="1234abc0",
            replacement=None,
        ),
    ]
    with path.open("ab") as stream:
        stream.write(b"".join((json.dumps(row) + "\n").encode() for row in rows))
    assert path.read_bytes().startswith(prefix)
    if owner_state != "unowned-import":
        child = processes.spawn([sys.executable, "-I", "-c", "import time;time.sleep(60)"])
        process = psutil.Process(child.pid)
        selected = replace(
            selected,
            owner=RuntimeOwner(
                "original-fixture", ProcessIdentity(child.pid, process.create_time())
            ),
        )
        if owner_state == "ended":
            child.terminate()
            child.wait(timeout=2)
        if owner_state == "unknown":
            monkeypatch.setattr("git_harness.session.process_alive", lambda _: None)
    request = ReadHistoryRequest(selected, 2, original.cursor)
    result = storage.read_checkpoint(request)
    assert result.events == () and result.cursor.record_count == original.cursor.record_count + 2
    assert any(loss.reason == "pi.empty_error_context_edit" for loss in result.losses)
    repeated = storage.read_checkpoint(replace(request, cursor=result.cursor))
    assert repeated.events == repeated.losses == ()
    assert path.read_bytes().startswith(prefix)


@pytest.mark.parametrize("change", ["short-import", "cursor-shrink", "rewind", "malformed"])
def test_cold_read_never_hides_sealed_or_checkpoint_prefix_changes(incoming, change):
    written = storage.materialize(incoming)
    request = ReadHistoryRequest(written.session, 2)
    before = storage.read_checkpoint(request)
    path = written.session.history_path
    raw = path.read_bytes()
    if change == "short-import":
        path.write_bytes(raw[:-1])
    elif change == "cursor-shrink":
        path.write_bytes(raw.split(b"\n", 1)[0] + b"\n")
    elif change == "rewind":
        row = dict(
            type="message",
            id="1234abcd",
            parentId=None,
            timestamp="2026-12-18T00:00:00Z",
            message=dict(role="user", content="other branch"),
        )
        path.write_bytes(raw + (json.dumps(row) + "\n").encode())
    else:
        path.write_bytes(raw + b'{"complete but invalid":true}\n')
    retained = path.read_bytes()
    with pytest.raises(HistoryConflict):
        storage.read_checkpoint(replace(request, cursor=before.cursor))
    assert path.read_bytes() == retained


def test_cold_source_without_import_or_old_process_uses_exact_saved_header(incoming):
    written = storage.materialize(incoming)
    context = json.loads(written.session.history_context)
    assert "import" not in context
    selected = replace(written.session, history_context=json.dumps(context))
    result = managed.ManagedAdapter().read_history(ReadHistoryRequest(selected, 2))
    assert [value.content for value in result.events] == [
        value.content for value in incoming.events
    ]
    repeated = managed.ManagedAdapter().read_history(ReadHistoryRequest(selected, 2, result.cursor))
    assert repeated.events == repeated.losses == () and repeated.cursor == result.cursor
    assert managed.ManagedAdapter().probe(ProbeRequest(selected, 2)).available is None


def test_known_missing_pi_source_reaches_core_choice_without_old_process(incoming, monkeypatch):
    import sys

    from git_harness import launch, session
    from git_harness.harnesses.pi.adapter import Adapter
    from git_harness.history import HistoryStore, SourceIdentity

    native_session = storage.materialize(incoming).session
    adapter = Adapter()
    exported = adapter.read_history(ReadHistoryRequest(native_session, 2))
    target = session.Target(
        incoming.launch_directory / "missing-pi.json",
        incoming.launch_directory,
    )
    session.atomic_json(
        target.path,
        {
            "agent_id": "known-source",
            "harness": "pi",
            "pi": {"session_id": native_session.session_id},
        },
    )
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.collect(SourceIdentity("pi", native_session.session_id), exported.events)
    from git_harness.history_origins import preserve

    session.atomic_json(
        target.path,
        preserve(target, native_session, data=session.read_registration(target)),
    )
    native_session.history_path.unlink()
    before = store.pin()
    monkeypatch.setattr(
        "git_harness.session.process_alive",
        lambda _: pytest.fail("old-process read admission"),
    )
    result = adapter.read_history(ReadHistoryRequest(native_session, 2, exported.cursor))
    assert result.reason == "not_found"
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    questions = []
    monkeypatch.setattr("builtins.input", lambda prompt: questions.append(prompt) or "no")
    with pytest.raises(GitHarnessError) as error:
        launch.prepare(
            target,
            store,
            {"pi": adapter},
            incoming.environment,
            None,
            2,
            preview=False,
            warning=lambda _: None,
        )
    assert error.value.code == "cancelled" and len(questions) == 1
    assert store.pin() == before and not native_session.history_path.exists()


@pytest.mark.parametrize("change", ["sid", "format", "hash", "offset", "count", "last"])
def test_missing_pi_source_does_not_accept_a_foreign_cursor(incoming, change):
    native_session = storage.materialize(incoming).session
    adapter = managed.ManagedAdapter()
    exported = adapter.read_history(ReadHistoryRequest(native_session, 2))
    cursor = exported.cursor
    native_session.history_path.unlink()
    altered = {
        "sid": {"session_id": "other"},
        "format": {"format_version": "unknown"},
        "hash": {"prefix_sha256": "invalid"},
        "offset": {"byte_offset": None},
        "count": {"record_count": 0},
        "last": {"last_record_id": None},
    }[change]
    with pytest.raises(GitHarnessError):
        adapter.read_history(ReadHistoryRequest(native_session, 2, replace(cursor, **altered)))


def test_full_read_ignores_obsolete_process_and_prefix_proof_but_keeps_native_source_checks(
    incoming,
):
    written = storage.materialize(incoming)
    value = json.loads(written.session.history_context)
    value.update(
        backend={"invalid old process": "not read authority"},
        **{"import": {"invalid old prefix": "not read progress"}},
    )
    native = replace(written.session, history_context=json.dumps(value))
    result = managed.ManagedAdapter().read_history(ReadHistoryRequest(native, 2))
    assert result.events == written.imported_events
    assert (
        "backend" not in result.session.history_context
        and '"import"' not in result.session.history_context
    )
    assert written.session.history_path.read_bytes()
    value["session_id"] = "10000000-0000-4000-8000-000000000000"
    with pytest.raises(HistoryConflict):
        managed.ManagedAdapter().read_history(
            ReadHistoryRequest(replace(native, history_context=json.dumps(value)), 2)
        )
