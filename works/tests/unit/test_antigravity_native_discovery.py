"""Fresh Native listener association; last status cannot supply process liveness."""

import json
import os
from dataclasses import replace
from types import SimpleNamespace
from uuid import uuid4

import psutil
import pytest

from git_harness import session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.antigravity import native, read_context, runtime
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.base import Activity, DiscoverRequest, Unsupported
from git_harness.history import HistoryConflict


@pytest.fixture
def selected(tmp_path, monkeypatch):
    work, home = tmp_path / "work", tmp_path / "home"
    work.mkdir(exist_ok=True)
    home.mkdir(exist_ok=True)
    executable = tmp_path / "agy"
    executable.write_bytes(b"synthetic Native stand-in; never execute")
    executable.chmod(0o700)
    target = session.Target(work / "agent.json", work)
    config = home / ".gemini/antigravity-cli/settings.json"
    config.parent.mkdir(parents=True)
    config.write_text(
        json.dumps(
            {
                "statusLine": {
                    "command": "exec /synthetic/python -I -B -m "
                    "git_harness.harnesses.antigravity.registration --delegate ''",
                    "enabled": True,
                }
            }
        )
    )
    sid = str(uuid4())
    record = {
        "session_id": sid,
        "api_address": "localhost:12345",
        "model_id": "selected-model",
        "agent_state": "idle",
    }
    data = {"agent_id": "keep-logical", "harness": "antigravity", "antigravity": record}
    session.atomic_json(target.path, data)
    status = {"port": 12345, "birth": 5.0, "home": home, "cwd": work, "alive": True}
    process = SimpleNamespace(
        pid=1234,
        info={"name": "agy", "exe": str(executable), "uids": SimpleNamespace(real=os.getuid())},
        exe=lambda: str(executable),
        cmdline=lambda: [str(executable)],
        cwd=lambda: str(status["cwd"]),
        create_time=lambda: status["birth"],
        uids=lambda: SimpleNamespace(real=os.getuid()),
        environ=lambda: {"HOME": str(status["home"]), runtime.REGISTRATION: str(target.path)},
        net_connections=lambda **kw: [
            SimpleNamespace(
                status=psutil.CONN_LISTEN,
                laddr=SimpleNamespace(port=status["port"], ip="127.0.0.1"),
            )
        ],
    )
    processes = [process]
    monkeypatch.setattr(runtime.psutil, "process_iter", lambda *a: processes)
    monkeypatch.setattr(runtime, "_process", lambda pid: process)
    monkeypatch.setattr(native, "_process", lambda pid: process)
    monkeypatch.setattr(runtime, "process_alive", lambda identity: status["alive"])
    # An unreadable old owner record is irrelevant to this action lookup.
    target.runtime_directory.mkdir()
    old = target.runtime_directory / "owners.json"
    old.write_text("unusable legacy process evidence")
    context = read_context.encode(session.NativeSession("antigravity", sid, work), home)
    request = DiscoverRequest(
        work, {}, sid, record, history_context=context, registration_path=target.path, timeout=1
    )
    return SimpleNamespace(**locals())


def test_selected_listener_and_profile_supply_ephemeral_current_association(selected):
    before = selected.old.read_bytes()
    result = runtime.discover_current(selected.request)
    found = result.session
    assert found.owner.agent_id == "keep-logical"
    assert found.owner.process.pid == selected.process.pid
    assert json.loads(found.runtime_context) == {"target": str(selected.target.path)}
    assert found.history_context == selected.context
    assert runtime.current_selected(found, 1).status is Activity.IDLE
    assert runtime.selected_model(found, 1) == "selected-model"
    assert selected.old.read_bytes() == before
    assert {p.name for p in selected.target.runtime_directory.iterdir()} == {"owners.json"}


@pytest.mark.parametrize("change", ["no-process", "wrong-port", "wrong-home", "wrong-cwd", "dead"])
def test_descriptor_and_last_idle_status_never_revive_unassociated_process(selected, change):
    if change == "no-process":
        selected.processes.clear()
    elif change == "wrong-port":
        selected.status["port"] += 1
    elif change == "wrong-home":
        selected.status["home"] = selected.work
    elif change == "wrong-cwd":
        selected.status["cwd"] = selected.home
    else:
        selected.status["alive"] = False
    assert isinstance(Adapter().discover(selected.request), Unsupported)


def test_current_action_refuses_new_selection_and_reused_pid(selected):
    found = runtime.discover_current(selected.request).session
    selected.status["birth"] += 1
    with pytest.raises(HistoryConflict, match="process changed"):
        runtime.current_selected(found, 1)
    selected.status["birth"] -= 1
    changed = {**selected.data, "antigravity": {**selected.record, "session_id": str(uuid4())}}
    session.atomic_json(selected.target.path, changed)
    with pytest.raises(HistoryConflict, match="conversation changed"):
        runtime.selected_model(found, 1)


def test_changed_model_and_activity_do_not_reuse_old_action_snapshot(selected):
    found = runtime.discover_current(selected.request).session
    session.atomic_json(
        selected.target.path,
        {
            **selected.data,
            "antigravity": {**selected.record, "model_id": "new-model"},
        },
    )
    with pytest.raises(HistoryConflict, match="conversation changed"):
        runtime.current_selected(found, 1)
    # A bad read hint cannot veto an independently validated actual Native target.
    session.atomic_json(selected.target.path, selected.data)
    bad_origin = replace(selected.request, history_context="not an origin")
    found = Adapter().discover(bad_origin).session
    assert found.owner.process.pid == selected.process.pid
    assert read_context.home(found) == selected.home


def test_disabled_current_native_integration_does_not_reuse_old_idle(selected):
    found = runtime.discover_current(selected.request).session
    selected.config.write_text(json.dumps({"statusLine": {"enabled": False}}))
    with pytest.raises(HistoryConflict, match="disabled or changed"):
        runtime.current_selected(found, 1)


def test_copied_descriptor_is_not_the_native_callback_target(selected):
    copied = selected.work / "copied.json"
    copied.write_bytes(selected.target.path.read_bytes())
    request = replace(selected.request, registration_path=copied)
    assert isinstance(Adapter().discover(request), Unsupported)
    assert session.read_registration(selected.target) == selected.data


def test_no_read_hint_uses_actual_native_profile_not_the_callers_home(selected):
    request = replace(
        selected.request,
        history_context=None,
        environment={"HOME": str(selected.work)},
    )
    found = runtime.discover_current(request).session
    assert read_context.home(found) == selected.home
    assert found.owner.process.pid == selected.process.pid


@pytest.mark.parametrize("mismatch", [False, True])
def test_parent_tick_reaches_owning_discovery_with_observed_sid(selected, monkeypatch, mismatch):
    from git_harness import launch
    from git_harness.harnesses.base import MissingHistory
    from git_harness.history import HistoryStore

    native = runtime.discover_current(selected.request).session
    adapter = Adapter()
    store = HistoryStore(selected.target)
    store.enable()
    monkeypatch.setattr(session, "process_alive", lambda identity: selected.status["alive"])
    actual_discover = adapter.discover
    requests, reads = [], []

    def discover(request):
        requests.append(request)
        if request.launch_process is not None:
            assert request.session_id == selected.sid
            assert request.endpoints == native.endpoints
            if mismatch:
                selected.status["port"] = 23456
        return actual_discover(request)

    monkeypatch.setattr(adapter, "discover", discover)

    def read(request):
        reads.append(request)
        return MissingHistory(request.session, "empty")

    monkeypatch.setattr(adapter, "read_history", read)
    before = store.pin()
    if mismatch:
        with pytest.raises(GitHarnessError):
            launch.checkpoint_running(
                selected.target,
                store,
                {"antigravity": adapter},
                {},
                native,
                native.owner.process,
                1,
                fresh=True,
            )
        assert not reads
    else:
        result = launch.checkpoint_running(
            selected.target,
            store,
            {"antigravity": adapter},
            {},
            native,
            native.owner.process,
            1,
            fresh=True,
        )
        assert result.added_count == 0 and len(reads) == 1
    assert len(requests) == 2 and store.pin() == before
