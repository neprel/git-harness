"""Explicit SQLite export and selective retirement of Native bulk callbacks."""

import json
from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness import session
from git_harness.defaults import Environment
from git_harness.harnesses.antigravity import (
    configuration,
    history,
    registration,
    runtime,
)
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.base import ConfigureRequest
from git_harness.history import (
    EventKind,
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


def export(case):
    """Explicit common operation; Native callbacks never invoke it."""
    from git_harness.history import SyncRequest, synchronize

    native, _ = observed(case)
    return synchronize(
        case.store,
        {"antigravity": Adapter()},
        {"HOME": str(case.state.home)},
        SyncRequest(
            1,
            enable=False,
            require_owner=True,
            expected_owner=native.owner,
            expected_source=SourceIdentity("antigravity", native.session_id),
        ),
    )


def test_disabled_history_never_creates_or_enables_store(current):
    assert export(current).history_status == "disabled"
    assert not current.store.index_path.exists() and not current.store.journal.exists()


def test_sqlite_prefix_incremental_suffix_and_repeated_export_are_readonly(current):
    file = native_turns(current, 2)
    current.store.enable()
    assert export(current).added_count == 2
    initial = current.store.snapshot()
    assert initial.source == SourceIdentity("antigravity", current.state.sid)
    retained = file.read_bytes()
    assert export(current).added_count == 0
    assert current.store.snapshot().events == initial.events and file.read_bytes() == retained
    native_turns(current, 4)
    retained = file.read_bytes()
    assert export(current).added_count == 2
    future = current.store.snapshot()
    assert future.events[: len(initial.events)] == initial.events and len(future.events) == 4
    before = current.store.index_path.read_bytes()
    assert export(current).added_count == 0
    assert current.store.index_path.read_bytes() == before and file.read_bytes() == retained
    assert not list(current.state.target.runtime_directory.glob("antigravity-*.json"))


def test_config_removes_only_owned_bulk_hook_and_preserves_user_events(tmp_path):
    import shlex

    home, work = tmp_path / "home", tmp_path / "work"
    home.mkdir(exist_ok=True)
    work.mkdir(exist_ok=True)
    path = work / configuration.LOCAL_HOOKS
    path.parent.mkdir()
    executable = installed_invocation(module="git_harness")
    owned = {
        "type": "command",
        "command": "exec "
        + shlex.join((*configuration.invocation(executable), "--completed-turn")),
        "timeout": 3,
    }
    user = {
        "user": {"Stop": [{"type": "command", "command": "printf user"}]},
        "git-harness": {
            "SessionStart": [{"type": "command", "command": "printf start"}],
            "Stop": [{"type": "command", "command": "printf mine"}, owned],
        },
    }
    path.write_text(json.dumps(user))
    before = path.read_bytes()
    request = ConfigureRequest(work, work, {"HOME": str(home)}, executable)
    configuration.configure(replace(request, dry_run=True))
    assert path.read_bytes() == before
    configuration.configure(request)
    value = json.loads(path.read_bytes())
    assert value == {
        **user,
        "git-harness": {
            **user["git-harness"],
            "Stop": user["git-harness"]["Stop"][:1],
        },
    }
    before = path.read_bytes()
    assert all(change.action == "unchanged" for change in configuration.configure(request).changes)
    assert path.read_bytes() == before


def test_new_configuration_does_not_create_empty_hook_file(tmp_path):
    request = ConfigureRequest(
        tmp_path, tmp_path, {"HOME": str(tmp_path)}, installed_invocation(module="git_harness")
    )
    configuration.configure(request)
    assert not (tmp_path / configuration.LOCAL_HOOKS).exists()


def test_old_installed_stop_is_noop_without_reading_history_workers_or_payload(monkeypatch, capsys):
    from git_harness import history, processes

    monkeypatch.setattr(history, "synchronize", lambda *a: pytest.fail("bulk callback export"))
    monkeypatch.setattr(processes, "read_workers", lambda *a: pytest.fail("borrowed workers"))
    monkeypatch.setattr(registration, "delegate", lambda *a: pytest.fail("status delegate"))

    class Input:
        def read(self, *args):
            pytest.fail("retired Stop must not consume/interpret payload")

    monkeypatch.setattr(registration.sys, "stdin", SimpleNamespace(buffer=Input()))
    assert registration.main(["--completed-turn"]) == 0
    output = capsys.readouterr()
    assert output.out == "{}\n" and output.err == ""
