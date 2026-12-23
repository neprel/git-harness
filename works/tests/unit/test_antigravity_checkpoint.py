"""Actual Core opt-in/no-op and captured native authority; no native executions."""

import io
import json
from dataclasses import replace
from pathlib import Path

import pytest

import git_harness.session as sessions
from git_harness.defaults import Environment
from git_harness.harnesses.antigravity import (
    checkpoint,
    configuration,
    history,
    registration,
    runtime,
)
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.base import ConfigureRequest
from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    canonical_event_id,
)
from git_harness.invocation import installed_invocation
from git_harness.session import Target, native_session, register
from tests.unit.test_antigravity_integration import OTHER, SID
from tests.unit.test_antigravity_integration import source as callback_source  # noqa: F401


@pytest.fixture
def paired(request, monkeypatch):
    source = request.getfixturevalue("callback_source")
    monkeypatch.setattr(sessions, "process_alive", lambda identity: True)
    observed = runtime.observe(source.payload).session
    target = Target(source.work / ".sessions/chosen.json", source.work)
    committed = register(target, observed, Adapter(), 1, return_receipt=True)
    data = committed.descriptor
    checkpoint.capture(replace(observed, owner=committed.owner), data, 1)
    saved = native_session(target, data)
    source.callback[0] += 1
    payload = {
        "conversationId": SID,
        "workspacePaths": [str(source.work)],
        "fullyIdle": True,
        "continuationActive": False,
    }
    store = HistoryStore(target, Environment.from_environ(source.parent.environ()))
    return source, target, saved, payload, store


def test_disabled_history_never_creates_or_enables_a_store(paired, monkeypatch):
    _, _, _, payload, store = paired
    monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("implicit sync"))
    assert checkpoint.on_stop(payload, 1) is None
    assert not store.index_path.exists() and not store.journal.exists()


@pytest.mark.parametrize(
    "change", ["busy", "continuation", "missing", "wrong_source", "unpaired", "old_event"]
)
def test_ineligible_or_delayed_event_never_adopts_current_descriptor(paired, monkeypatch, change):
    source, _, saved, payload, store = paired
    store.enable()
    monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("unverified source"))
    if change == "busy":
        payload["fullyIdle"] = False
    elif change == "continuation":
        payload["continuationActive"] = True
    elif change == "missing":
        payload.pop("continuationActive")
    elif change == "wrong_source":
        payload["conversationId"] = OTHER
    elif change == "old_event":
        source.callback[0] = 9.0
    else:
        path = Path(runtime.context(saved)["view"])
        value = json.loads(path.read_text())
        value.pop("checkpoint")
        path.write_text(json.dumps(value))
    if change == "wrong_source":
        with pytest.raises(HistoryConflict):
            checkpoint.on_stop(payload, 1)
    else:
        assert checkpoint.on_stop(payload, 1) is None


def test_native_parent_environment_and_original_owner_source_are_used(paired, monkeypatch):
    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    calls = []
    monkeypatch.setattr(checkpoint, "synchronize", lambda *args: calls.append(args))
    monkeypatch.setenv("HOME", str(source.work / "unrelated-caller"))
    assert checkpoint.on_stop(payload, 1) is None
    checkpoint.after_status(publish(source), 1)
    _, registry, environment, request = calls[0]
    assert registry["antigravity"].name == "antigravity"
    assert environment["HOME"] == str(source.home)
    assert request.enable is False and request.require_owner is True
    assert request.expected_owner == saved.owner
    assert request.expected_source == SourceIdentity("antigravity", SID)


@pytest.mark.parametrize("status", ["running", "unknown"])
def test_live_or_unverified_workers_are_not_stopped_or_checkpointed(paired, monkeypatch, status):
    _, _, _, payload, store = paired
    store.enable()
    monkeypatch.setattr(checkpoint, "read_workers", lambda *a: [{"status": status}])
    monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("worker mode"))
    assert checkpoint.on_stop(payload, 1) is None


def test_owned_run_retains_its_existing_actual_exit_finalizer(paired, monkeypatch):
    source, target, _, payload, store = paired
    store.enable()
    environment = {**source.parent.environ(), runtime.REGISTRATION: str(target.path)}
    monkeypatch.setattr(source.parent, "environ", lambda: environment)
    monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("owned run turn sync"))
    assert checkpoint.on_stop(payload, 1) is None


def test_first_receipt_survives_switch_and_old_generation_cannot_checkpoint(paired, monkeypatch):
    source, _, saved, payload, store = paired
    store.enable()
    path = Path(runtime.context(saved)["view"])
    original = json.loads(path.read_text())["checkpoint"]
    runtime.observe({**source.payload, "conversation_id": OTHER, "session_id": OTHER})
    assert json.loads(path.read_text())["checkpoint"] == original
    monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("changed generation"))
    with pytest.raises(HistoryConflict):
        checkpoint.on_stop(payload, 1)
    source.callback[0] += 1
    runtime.observe(source.payload)
    with pytest.raises(HistoryConflict):
        checkpoint.on_stop(payload, 1)


def test_real_sqlite_checkpoint_preserves_prefix_and_duplicate_is_noop(paired):
    source, _, saved, payload, store = paired
    events = []
    for index, (role, text) in enumerate(
        ((Role.USER, "controlled user"), (Role.ASSISTANT, "reply"))
    ):
        provenance = Provenance("fixture", "checkpoint", index)
        events.append(
            PortableEvent(
                canonical_event_id(provenance),
                provenance,
                EventKind.MESSAGE,
                MessageContent(text),
                role,
            )
        )
    raw, _ = history.serialize_candidate(
        tuple(events), SID, OTHER, source.work, "2026-12-01T00:00:00Z"
    )
    path = source.home / ".gemini/antigravity-cli/conversations" / (SID + ".db")
    path.parent.mkdir(parents=True)
    path.write_bytes(raw)
    store.enable()
    assert checkpoint.on_stop(payload, 1) is None
    first = checkpoint.after_status(publish(source), 1)
    assert first.added_count == 2
    before = store.snapshot()
    index = store.index_path.read_bytes()
    assert checkpoint.on_stop(payload, 1) is None
    second = checkpoint.after_status(publish(source), 1)
    assert second.added_count == 0
    assert store.snapshot().events == before.events and store.index_path.read_bytes() == index
    assert saved.owner.agent_id


def test_hook_configuration_preserves_other_events_and_is_idempotent(tmp_path):
    home, work = tmp_path / "home", tmp_path / "work"
    home.mkdir(exist_ok=True)
    work.mkdir(exist_ok=True)
    path = work / configuration.LOCAL_HOOKS
    path.parent.mkdir()
    user = {
        "user": {"Stop": [{"type": "command", "command": "printf user"}]},
        "git-harness": {
            "SessionStart": [{"type": "command", "command": "printf start"}],
            "Stop": [{"type": "command", "command": "printf mine"}],
        },
    }
    path.write_text(json.dumps(user))
    request = ConfigureRequest(
        work, work, {"HOME": str(home)}, installed_invocation(module="git_harness")
    )
    preview = configuration.configure(replace(request, dry_run=True))
    assert json.loads(path.read_text()) == user
    assert {change.path for change in preview.changes} == {
        path,
        work / configuration.LOCAL_SETTINGS,
        work / ".agents/mcp_config.json",
    }
    configuration.configure(request)
    value = json.loads(path.read_text())
    assert value["user"] == user["user"]
    assert value["git-harness"]["SessionStart"] == user["git-harness"]["SessionStart"]
    assert value["git-harness"]["Stop"][0] == user["git-harness"]["Stop"][0]
    assert len(value["git-harness"]["Stop"]) == 2
    assert configuration.checkpoint_hook(value["git-harness"]["Stop"][1]["command"])
    before = path.read_bytes()
    assert all(change.action == "unchanged" for change in configuration.configure(request).changes)
    assert path.read_bytes() == before


def test_stop_entry_is_best_effort_and_never_delegates_user_status(monkeypatch, capsys):
    monkeypatch.setattr(
        registration.sys, "stdin", type("Input", (), {"buffer": io.BytesIO(b"{}")})()
    )
    monkeypatch.setattr(
        checkpoint, "on_stop", lambda *a: (_ for _ in ()).throw(HistoryConflict("private"))
    )
    monkeypatch.setattr(registration, "delegate", lambda *a: pytest.fail("status delegate"))
    assert registration.main(["--completed-turn"]) == 0
    output = capsys.readouterr()
    assert output.out == "{}\n" and "private" not in output.err


def test_current_busy_turn_withdraws_completed_event_checkpoint(paired, monkeypatch):
    source, _, _, payload, store = paired
    store.enable()
    runtime.observe({**source.payload, "agent_state": "working"})
    monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("current turn is busy"))
    assert checkpoint.on_stop(payload, 1) is None


def test_replaced_core_owner_cannot_receive_old_captured_checkpoint(paired):
    source, target, _, payload, store = paired
    native_turns(source, 2)
    store.enable()
    before = store.index_path.read_bytes()
    value = sessions.read_registration(target)
    value["agent_id"] = "another-owner"
    sessions.atomic_json(target.path, value)
    assert checkpoint.on_stop(payload, 1) is None
    with pytest.raises(HistoryConflict):
        checkpoint.after_status(publish(source), 1)
    assert store.index_path.read_bytes() == before


@pytest.mark.parametrize("added", [0, 2])
def test_stop_entry_reports_content_free_real_sync_result(monkeypatch, capsys, added):
    from types import SimpleNamespace

    monkeypatch.setattr(
        registration.sys,
        "stdin",
        type("Input", (), {"buffer": io.BytesIO(b'{"private":"not-output"}')})(),
    )
    monkeypatch.setattr(checkpoint, "on_stop", lambda *a: SimpleNamespace(added_count=added))
    assert registration.main(["--completed-turn"]) == 0
    output = capsys.readouterr()
    assert output.out == "{}\n"
    assert output.err == f"git-harness: Antigravity checkpoint synchronized: added={added}\n"


def native_turns(source, count):
    events = []
    for index in range(count):
        provenance = Provenance("fixture", "pending", index)
        events.append(
            PortableEvent(
                canonical_event_id(provenance),
                provenance,
                EventKind.MESSAGE,
                MessageContent("controlled " + str(index)),
                Role.USER if index % 2 == 0 else Role.ASSISTANT,
            )
        )
    raw, _ = history.serialize_candidate(
        tuple(events), SID, OTHER, source.work, "2026-12-01T00:00:00Z"
    )
    path = source.home / ".gemini/antigravity-cli/conversations" / (SID + ".db")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def publish(source, state="idle", sid=SID):
    source.callback[0] += 1
    return runtime.observe(
        {**source.payload, "conversation_id": sid, "session_id": sid, "agent_state": state}
    ).session


def test_fresh_idle_status_completes_original_pending_stop_and_incremental_prefix(paired):
    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    path = Path(runtime.context(saved)["view"])
    marker = json.loads(path.read_text())["pending_stop"]
    assert marker["payload"]["conversationId"] == SID
    assert len(store.snapshot().events) == 0
    assert checkpoint.after_status(saved, 1) is None  # Same/working publication cannot sync.
    idle = publish(source)
    first = checkpoint.after_status(idle, 1)
    assert first.added_count == 2
    prefix = store.snapshot().events
    assert "pending_stop" not in json.loads(path.read_text())
    before = store.index_path.read_bytes()
    assert checkpoint.after_status(publish(source), 1) is None
    assert store.index_path.read_bytes() == before
    native_turns(source, 4)
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    second = checkpoint.after_status(publish(source), 1)
    assert second.added_count == 2 and store.snapshot().events[:2] == prefix
    assert len(store.snapshot().events) == 4


@pytest.mark.parametrize("change", ["disabled", "orphan", "worker", "owner", "generation"])
def test_pending_stop_never_bypasses_original_guards(paired, monkeypatch, change):
    source, target, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    path = Path(runtime.context(saved)["view"])
    assert "pending_stop" in json.loads(path.read_text())
    before = store.index_path.read_bytes()
    if change == "generation":
        publish(source, sid=OTHER)
        assert "pending_stop" not in json.loads(path.read_text())
        assert checkpoint.after_status(publish(source), 1) is None
    elif change == "owner":
        value = sessions.read_registration(target)
        value["agent_id"] = "new-owner"
        sessions.atomic_json(target.path, value)
        with pytest.raises(HistoryConflict):
            checkpoint.after_status(publish(source), 1)
    elif change == "orphan":
        local_before = store.local_path.read_bytes()
        pending_before = json.loads(path.read_bytes())["pending_stop"]
        store.index_path.unlink()
        monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("guard bypass"))
        with pytest.raises(HistoryConflict, match="local history state has no canonical history"):
            checkpoint.after_status(publish(source), 1)
        assert store.local_path.read_bytes() == local_before
        assert json.loads(path.read_bytes())["pending_stop"] == pending_before
    else:
        if change == "disabled":
            snapshot = store.snapshot()
            assert snapshot.events == () and snapshot.sessions == snapshot.portable_sessions == {}
            local = json.loads(store.local_path.read_bytes())
            assert (
                local["boundary"]
                == {
                    "canonical_revision": 0,
                    "event_count": 0,
                    "last_event_id": None,
                }
                and local["sessions"] == {}
            )
            store.index_path.unlink()
            store.local_path.unlink()
        else:
            monkeypatch.setattr(checkpoint, "read_workers", lambda *a: [{"status": "running"}])
        monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("guard bypass"))
        assert checkpoint.after_status(publish(source), 1) is None
    if change in {"disabled", "orphan"}:
        assert not store.index_path.exists()
    else:
        assert store.index_path.read_bytes() == before


def test_pending_stop_can_checkpoint_later_completed_same_session_prefix(paired):
    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    native_turns(source, 4)
    result = checkpoint.after_status(publish(source), 1)
    assert result.added_count == 4 and len(store.snapshot().events) == 4
    assert "pending_stop" not in json.loads(Path(runtime.context(saved)["view"]).read_text())


@pytest.mark.parametrize("state", ["idle", "unknown-native-activity"])
def test_every_completed_stop_waits_for_newer_verified_idle_publication(paired, monkeypatch, state):
    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, state)
    before = store.index_path.read_bytes()
    assert checkpoint.on_stop(payload, 1) is None
    marker = json.loads(Path(runtime.context(saved)["view"]).read_text())["pending_stop"]
    assert marker["payload"]["fullyIdle"] is True
    assert store.index_path.read_bytes() == before
    assert checkpoint.after_status(saved, 1) is None  # Cached idle is not newer.
    result = checkpoint.after_status(publish(source), 1)
    assert result.added_count == 2
    assert "pending_stop" not in json.loads(Path(runtime.context(saved)["view"]).read_text())


def test_recording_paired_stop_does_not_depend_on_racing_activity_probe(paired, monkeypatch):
    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    original = runtime.current
    monkeypatch.setattr(runtime, "current", lambda *a: pytest.fail("activity raced before receipt"))
    assert checkpoint.on_stop(payload, 1) is None
    assert "pending_stop" in json.loads(Path(runtime.context(saved)["view"]).read_text())
    monkeypatch.setattr(runtime, "current", original)
    result = checkpoint.after_status(publish(source), 1)
    assert result.added_count == 2


def test_fresh_idle_published_before_stop_marker_is_not_lost(paired):
    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    stop_birth = source.callback[0]
    publish(source)  # The newer Native idle publication wins the file-lock race.
    source.callback[0] = stop_birth  # The actual older Stop callback resumes.
    result = checkpoint.on_stop(payload, 1)
    assert result.added_count == 2 and len(store.snapshot().events) == 2
    assert "pending_stop" not in json.loads(Path(runtime.context(saved)["view"]).read_text())


@pytest.mark.parametrize(
    "default,elapsed,expired", [("15s", 1.5, False), ("500ms", 1.5, True), ("15s", 3.1, True)]
)
def test_completed_turn_mandatory_parent_over_one_second_uses_bounded_shared_budget(
    paired, monkeypatch, capsys, default, elapsed, expired
):
    from types import SimpleNamespace

    from git_harness import runtime as activation

    source, _, saved, payload, store = paired
    store.enable()
    publish(source, "working")
    view_path = Path(runtime.context(saved)["view"])
    before = store.index_path.read_bytes()
    clock = [100.0]
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(registration, "DEFAULTS", SimpleNamespace(timeout=default))
    parent = runtime.native_parent

    def slow_parent():
        result = parent()
        clock[0] += elapsed
        return result

    monkeypatch.setattr(runtime, "native_parent", slow_parent)
    monkeypatch.setattr(
        registration.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(payload).encode()))
    )
    monkeypatch.setattr(checkpoint, "synchronize", lambda *a: pytest.fail("working cannot sync"))
    assert registration.main(["--completed-turn"]) == 0
    output = capsys.readouterr()
    assert output.out == "{}\n"
    assert ("completed-turn checkpoint is unverified: GitHarnessError" in output.err) is expired
    assert ("pending_stop" in json.loads(view_path.read_text())) is (not expired)
    assert store.index_path.read_bytes() == before


@pytest.mark.parametrize(
    "mode,check_cost", [("status", 0.8), ("status", 3.2), ("direct", 0.8), ("direct", 3.2)]
)
def test_same_invocation_reuses_parent_and_keeps_current_check_budget(
    paired, monkeypatch, mode, check_cost
):
    from types import SimpleNamespace

    from git_harness import runtime as activation

    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    if mode == "status":
        publish(source, "working")
        assert checkpoint.on_stop(payload, 1) is None
        source.callback[0] += 1
    else:
        stamp = source.callback[0]
        publish(source)
        source.callback[0] = stamp
    parent, current = runtime.native_parent, runtime.current
    counts = {"parent": 0, "current": 0}
    clock = [100.0]
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=lambda: clock[0]))

    def checked_parent():
        counts["parent"] += 1
        return parent()

    def checked_current(*args):
        counts["current"] += 1
        result = current(*args)
        clock[0] += check_cost
        return result

    monkeypatch.setattr(runtime, "native_parent", checked_parent)
    monkeypatch.setattr(runtime, "current", checked_current)
    deadline = activation.Budget(3)
    if mode == "status":
        observed, origin = runtime._observe(source.payload, deadline.remaining())

        def complete():
            return checkpoint.after_status(observed.session, deadline.remaining(), origin=origin)
    else:

        def complete():
            return checkpoint.on_stop(payload, deadline.remaining())

    if check_cost > 3:
        from git_harness.errors import GitHarnessError

        with pytest.raises(GitHarnessError, match="time budget"):
            complete()
        assert len(store.snapshot().events) == 0
        assert "pending_stop" in json.loads(Path(runtime.context(saved)["view"]).read_text())
    else:
        result = complete()
        assert result.added_count == 2
        assert deadline.remaining() == pytest.approx(3 - check_cost)
        assert len(store.snapshot().events) == 2
        assert "pending_stop" not in json.loads(Path(runtime.context(saved)["view"]).read_text())
    assert counts == {"parent": 1, "current": 1}
    assert clock[0] == pytest.approx(100 + check_cost)


@pytest.mark.parametrize(
    "change",
    [
        "callback",
        "callback_pid",
        "pid",
        "birth",
        "uid",
        "cwd",
        "home",
        "target",
        "ancestry",
        "executable",
        "entry",
        "foreign",
    ],
)
def test_reused_callback_origin_refuses_changed_binding_before_checkpoint(
    paired, monkeypatch, change
):
    import os
    from types import SimpleNamespace

    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    source.callback[0] += 1
    observed, origin = runtime._observe(source.payload, 1)
    before = store.index_path.read_bytes()
    if change == "callback":
        source.callback[0] += 1
    elif change == "callback_pid":
        original = runtime._process
        monkeypatch.setattr(
            runtime,
            "_process",
            lambda pid: (
                SimpleNamespace(pid=1001, create_time=lambda: source.callback[0])
                if pid == os.getpid()
                else original(pid)
            ),
        )
    elif change == "pid":
        origin = replace(origin, process=replace(origin.process, pid=origin.process.pid + 1))
        monkeypatch.setattr(source.parent, "parent", lambda: None, raising=False)
    elif change == "birth":
        monkeypatch.setattr(source.parent, "create_time", lambda: 6.0)
    elif change == "uid":
        monkeypatch.setattr(source.parent, "uids", lambda: SimpleNamespace(real=os.geteuid() + 1))
    elif change == "cwd":
        monkeypatch.setattr(source.parent, "cwd", lambda: str(source.home))
    elif change in {"home", "target"}:
        environment = source.parent.environ()
        environment["HOME" if change == "home" else "GIT_HARNESS_FILE"] = (
            str(source.work) if change == "home" else "different.json"
        )
        monkeypatch.setattr(source.parent, "environ", lambda: environment)
    elif change == "ancestry":
        original = runtime._process
        monkeypatch.setattr(
            runtime,
            "_process",
            lambda pid: (
                SimpleNamespace(pid=-1, parent=lambda: None)
                if pid == os.getppid()
                else original(pid)
            ),
        )
    elif change in {"executable", "entry"}:
        other = source.executable.with_name("unrelated-existing-file")
        other.write_bytes(b"unrelated regular executable")
        if change == "executable":
            monkeypatch.setattr(source.parent, "exe", lambda: str(other))
        else:
            monkeypatch.setattr(source.parent, "cmdline", lambda: [str(other)])
    elif change == "foreign":
        origin = object()
    monkeypatch.setattr(
        checkpoint, "synchronize", lambda *a: pytest.fail("changed origin cannot sync")
    )
    with pytest.raises(HistoryConflict):
        checkpoint.after_status(observed.session, 1, origin=origin)
    assert store.index_path.read_bytes() == before
    assert "pending_stop" in json.loads(Path(runtime.context(saved)["view"]).read_text())


@pytest.mark.parametrize("change", ["owner", "generation", "pending", "worker", "disabled"])
def test_same_invocation_context_preserves_original_pending_and_history_guards(
    paired, monkeypatch, change
):
    source, target, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    source.callback[0] += 1
    observed, origin = runtime._observe(source.payload, 1)
    before = store.index_path.read_bytes()
    view_path = Path(runtime.context(saved)["view"])
    if change == "owner":
        data = sessions.read_registration(target)
        data["agent_id"] = "another-owner"
        sessions.atomic_json(target.path, data)
    elif change in {"generation", "pending"}:
        view = json.loads(view_path.read_text())
        if change == "generation":
            view["generation"] = OTHER.replace("-", "")
        else:
            view["pending_stop"]["payload"]["conversationId"] = OTHER
        sessions.atomic_json(view_path, view)
    elif change == "worker":
        monkeypatch.setattr(checkpoint, "read_workers", lambda *a: [{"status": "running"}])
    elif change == "disabled":
        store.index_path.unlink()
    if change in {"owner", "generation", "pending"}:
        with pytest.raises(HistoryConflict):
            checkpoint.after_status(observed.session, 1, origin=origin)
    else:
        assert checkpoint.after_status(observed.session, 1, origin=origin) is None
    if change == "disabled":
        assert not store.index_path.exists()
    else:
        assert store.index_path.read_bytes() == before
    assert "pending_stop" in json.loads(view_path.read_text())


def test_real_status_entry_keeps_verified_origin_through_registration_and_checkpoint(
    paired, monkeypatch, capsys
):
    source, _, saved, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    source.callback[0] += 1
    raw = json.dumps(source.payload).encode()
    delegated = []
    monkeypatch.setattr(registration.sys, "stdin", type("Input", (), {"buffer": io.BytesIO(raw)})())
    monkeypatch.setattr(
        registration, "delegate", lambda command, data: delegated.append((command, data)) or 7
    )
    # Real observe/register/capture/after_status/on_stop/current/synchronize:
    # no boundary mock can hide a context dictionary overwriting local origin.
    assert registration.main(["--delegate", "original"]) == 7
    assert delegated == [("original", raw)]
    output = capsys.readouterr()
    assert "is unverified" not in output.err
    assert "checkpoint synchronized: added=2" in output.err
    assert len(store.snapshot().events) == 2
    assert "pending_stop" not in json.loads(Path(runtime.context(saved)["view"]).read_text())


def test_same_callback_allows_compatible_in_place_build_change(paired):
    source, _, _, payload, store = paired
    native_turns(source, 2)
    store.enable()
    publish(source, "working")
    assert checkpoint.on_stop(payload, 1) is None
    source.callback[0] += 1
    observed, origin = runtime._observe(source.payload, 1)
    source.executable.write_bytes(b"compatible replacement bytes and a different size")
    result = checkpoint.after_status(observed.session, 1, origin=origin)
    assert result.added_count == 2 and len(store.snapshot().events) == 2


def test_original_capture_cannot_adopt_identical_descriptor_successor(paired):
    _, target, original, _, _ = paired
    data = sessions.read_registration(target)
    sessions.register(
        target,
        replace(original, owner=replace(original.owner, generation="")),
        Adapter(),
        1,
        retired_owner=original.owner,
    )
    assert sessions.read_registration(target) == data
    assert sessions.registered_owner(target, data)[0] != original.owner
    with pytest.raises(HistoryConflict, match="original checkpoint binding differs"):
        checkpoint.capture(original, data, 1)
