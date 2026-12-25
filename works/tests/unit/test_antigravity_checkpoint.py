"""Current Native callback checkpoints preserve actual SQLite history; no client runs."""

import io
import json
from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness import runtime as common_runtime
from git_harness import session
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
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
from tests.unit.test_antigravity_callback_selection import callback as callback_fixture
from tests.unit.test_antigravity_callback_selection import selected as selected_fixture

callback = callback_fixture
selected = selected_fixture


@pytest.fixture
def current(callback, monkeypatch):
    state = callback.selected
    # Reuse the existing Native log/listener/process fixture as an ordinary
    # direct callback, without the managed-parent environment override.
    state.process.environ = lambda: {"HOME": str(state.home)}
    monkeypatch.setattr(checkpoint, "after_status", callback.after_status)
    payload = {
        "conversationId": state.sid,
        "workspacePaths": [str(state.work)],
        "fullyIdle": True,
        "continuationActive": False,
    }
    result, origin = runtime._observe(callback.payload)
    session.register(state.target, result.session, Adapter(), 1, select=False)
    store = HistoryStore(state.target, Environment.from_environ({}))
    return SimpleNamespace(**locals())


def native_turns(case, count):
    events = []
    for index in range(count):
        provenance = Provenance("fixture", "native-checkpoint", index)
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
        tuple(events),
        case.state.sid,
        "22222222-2222-4222-8222-222222222222",
        case.state.work,
        "2026-12-01T00:00:00Z",
    )
    path = case.state.home / ".gemini/antigravity-cli/conversations" / (case.state.sid + ".db")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path


def observed(case):
    result, origin = runtime._observe(case.callback.payload)
    data = session.register(case.state.target, result.session, Adapter(), 1, select=False)
    native = replace(result.session, owner=replace(result.session.owner, agent_id=data["agent_id"]))
    return native, origin


def test_disabled_history_never_creates_or_enables_store(current):
    assert checkpoint.on_stop(current.payload, 1) is None
    assert not current.store.index_path.exists() and not current.store.journal.exists()


def test_sqlite_prefix_incremental_suffix_and_repeated_callbacks_are_readonly(current):
    file = native_turns(current, 2)
    current.store.enable()
    first = checkpoint.on_stop(current.payload, 1)
    assert first.added_count == 2
    initial = current.store.snapshot()
    assert initial.source == SourceIdentity("antigravity", current.state.sid)
    retained = file.read_bytes()
    native, origin = observed(current)
    assert checkpoint.after_status(native, 1, origin=origin).added_count == 0
    assert current.store.snapshot().events == initial.events and file.read_bytes() == retained
    native_turns(current, 4)
    retained = file.read_bytes()
    native, origin = observed(current)
    assert checkpoint.after_status(native, 1, origin=origin).added_count == 2
    future = current.store.snapshot()
    assert future.events[: len(initial.events)] == initial.events and len(future.events) == 4
    before = current.store.index_path.read_bytes()
    assert checkpoint.on_stop(current.payload, 1).added_count == 0
    assert current.store.index_path.read_bytes() == before and file.read_bytes() == retained
    assert not list(current.state.target.runtime_directory.glob("antigravity-*.json"))


def test_callback_sync_uses_actual_native_environment_and_selected_source(current, monkeypatch):
    current.store.enable()
    calls = []
    monkeypatch.setenv("HOME", str(current.state.work / "foreign-caller"))
    monkeypatch.setattr(checkpoint, "synchronize", lambda *args: calls.append(args))
    assert checkpoint.on_stop(current.payload, 1) is None
    _, registry, environment, request = calls[0]
    assert registry["antigravity"].name == "antigravity"
    assert environment["HOME"] == str(current.state.home)
    assert request.enable is False and request.require_owner is True
    assert request.expected_owner.agent_id == current.state.data["agent_id"]
    assert request.expected_owner.process.pid == current.state.process.pid
    assert request.expected_source == SourceIdentity("antigravity", current.state.sid)


@pytest.mark.parametrize("change", ["selection", "endpoint", "birth", "profile"])
def test_changed_native_origin_or_selection_cannot_checkpoint(current, monkeypatch, change):
    current.store.enable()
    native, origin = observed(current)
    before = current.store.index_path.read_bytes()
    monkeypatch.setattr(
        checkpoint, "synchronize", lambda *args: pytest.fail("changed source write")
    )
    if change == "selection":
        data = session.read_registration(current.state.target)
        session.atomic_json(current.state.target.path, {**data, "agent_id": "another"})
    elif change == "endpoint":
        current.state.status["port"] = 23456
    elif change == "birth":
        current.state.status["birth"] += 1
    else:
        current.state.process.environ = lambda: {"HOME": str(current.state.work)}
    with pytest.raises((HistoryConflict, ValueError)):
        checkpoint.after_status(native, 1, origin=origin)
    assert current.store.index_path.read_bytes() == before


@pytest.mark.parametrize("elapsed", [0.8, 3.2])
def test_actual_current_observation_uses_one_remaining_checkpoint_budget(
    current, monkeypatch, elapsed
):
    current.store.enable()
    native, origin = observed(current)
    actual = runtime.current_selected
    clock = [100.0]
    monkeypatch.setattr(common_runtime, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    calls = []

    def checked(*args):
        result = actual(*args)
        clock[0] += elapsed
        return result

    monkeypatch.setattr(runtime, "current_selected", checked)
    monkeypatch.setattr(checkpoint, "synchronize", lambda *args: calls.append(args[-1]))
    if elapsed > 3:
        with pytest.raises(GitHarnessError, match="time budget"):
            checkpoint.after_status(native, 3, origin=origin)
        assert not calls
    else:
        checkpoint.after_status(native, 3, origin=origin)
        assert len(calls) == 1 and calls[0].timeout == pytest.approx(3 - elapsed)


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
