"""Direct End composition: fake Native boundary, real Core history and workers."""

import json
import os
import select
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import processes as workers
from git_harness import session as sessions
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.claude import channel_binding as binding
from git_harness.harnesses.claude import hooks, launch, metadata, read_context, storage, supervisor
from git_harness.history import HistoryStore, SyncRequest, synchronize
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    read_registration,
    register,
    registered_owner,
)
from tests.unit.test_claude_channel_history import SID, CodecHarness, raw, records

pytestmark = pytest.mark.unit
PROGRAM = Path(__file__).resolve().parents[1] / "support/worker_program.py"


@pytest.fixture
def direct(workspace, monkeypatch, request):
    native_process = psutil.Process()
    identity = workers.ProcessIdentity(native_process.pid, native_process.create_time())
    environment = {
        **workspace.environment,
        "GIT_HARNESS_DIR": "selected",
        "GIT_HARNESS_FILE": "custom.json",
        "GIT_HARNESS_HISTORY": "kept-history",
    }
    target = Target(workspace.work / "selected/custom.json", workspace.work)
    home = storage.native_home(environment)
    parent = SimpleNamespace(
        pid=identity.pid,
        create_time=lambda: identity.created_at,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cwd=lambda: str(workspace.work),
        environ=lambda: environment.copy(),
        cmdline=lambda: [
            "claude",
            binding.DEVELOPMENT_FLAG,
            "server:git-harness",
            "--session-id",
            SID,
        ],
    )
    monkeypatch.setattr(binding.os, "getppid", lambda: parent.pid)
    monkeypatch.setattr(binding, "_process", lambda pid: parent)
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    calls = []

    def native_boundary(pid, deadline):
        calls.append(pid)
        return "native-proc-start", "linux::fixture", "fixture-pin", workspace.work

    monkeypatch.setattr(metadata, "_process", native_boundary)
    monkeypatch.setattr(
        metadata, "observe", lambda *args: pytest.fail("MCP publication may be gone")
    )
    native = NativeSession(
        "claude",
        SID,
        workspace.work,
        owner=RuntimeOwner(
            "", identity, binding._runtime(target, workspace.work, home, SID, identity)
        ),
    )
    native = replace(native, history_context=read_context.encode(native, home))
    adapter = CodecHarness(environment)
    register(target, native, adapter, 2)
    monkeypatch.setitem(HARNESSES, "claude", adapter)
    owner = registered_owner(target, read_registration(target))[0]
    store = HistoryStore(target, Environment.from_environ(environment))
    path = home / storage._relative(environment, workspace.work, SID)
    path.parent.mkdir(parents=True)
    row = records(workspace.work)
    path.write_bytes(raw(row[:1]))
    if getattr(request, "param", True):
        assert synchronize(store, {"claude": adapter}, environment, SyncRequest(2)).added_count == 1
    path.write_bytes(raw(row))
    payload = {
        "hook_event_name": "SessionEnd",
        "session_id": SID,
        "cwd": str(workspace.work),
        "reason": "prompt_input_exit",
    }
    return SimpleNamespace(
        target=target,
        parent=parent,
        identity=identity,
        environment=environment,
        owner=owner,
        adapter=adapter,
        store=store,
        path=path,
        payload=payload,
        calls=calls,
    )


def spawn_worker(direct, processes):
    child = processes.spawn([sys.executable, str(PROGRAM), "--target", str(direct.target.path)])
    assert select.select([child.stdout], [], [])[0], "disposable worker did not start"
    report = json.loads(child.stdout.readline())
    assert workers.read_workers(direct.target, "watchers")[0]["id"] == report["id"]
    return child


def test_direct_end_after_mcp_death_stops_worker_without_bulk_history(
    direct, processes, monkeypatch, capsys
):
    child = spawn_worker(direct, processes)
    before = direct.path.read_bytes()
    history_before = direct.store.snapshot()
    monkeypatch.setattr(
        supervisor, "synchronize", lambda *a, **k: pytest.fail("End must not read bulk history")
    )
    # Caller-side defaults/JSON fields are not target/profile/owner authority.
    monkeypatch.setenv("GIT_HARNESS_HISTORY", "wrong-caller-history")
    payload = {
        **direct.payload,
        "target": "/wrong",
        "agent_id": "wrong",
        "receipt": {"owner": "wrong"},
    }
    assert hooks.handle(json.dumps(payload).encode()) is True
    child.wait()
    assert workers.read_workers(direct.target, "watchers") == []
    assert direct.store.snapshot() == history_before
    assert direct.path.read_bytes() == before and psutil.Process(direct.identity.pid).is_running()
    assert capsys.readouterr().out == ""
    previous = direct.store.snapshot()
    assert hooks.handle(json.dumps(payload).encode()) is True
    assert direct.store.snapshot() == previous


def test_direct_end_never_calls_sync_and_stops_only_captured_worker(direct, processes, monkeypatch):
    child = spawn_worker(direct, processes)
    previous = direct.store.snapshot()

    def fail(*args):
        raise GitHarnessError("fixture", "synthetic final sync failure")

    monkeypatch.setattr(supervisor, "synchronize", fail)
    assert hooks.handle(json.dumps(direct.payload).encode()) is True
    child.wait()
    assert workers.read_workers(direct.target, "watchers") == []
    assert direct.store.snapshot() == previous


@pytest.mark.parametrize("change", ["sid", "cwd", "birth", "uid", "profile", "owned", "executable"])
def test_unpaired_end_cannot_borrow_selected_descriptor_authority(direct, monkeypatch, change):
    payload = direct.payload.copy()
    if change == "sid":
        payload["session_id"] = "27000000-0000-4000-8000-000000000002"
    elif change == "cwd":
        payload["cwd"] = str(direct.target.launch_directory.parent)
    elif change == "birth":
        direct.parent.create_time = lambda: direct.identity.created_at + 1
    elif change == "uid":
        direct.parent.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
    elif change == "profile":
        direct.environment["CLAUDE_CONFIG_DIR"] += "-other"
    elif change == "owned":
        direct.environment[launch.REGISTRATION] = str(direct.target.path)
    else:

        def unverified(*args):
            raise metadata.MetadataUnknown("not the pinned executable")

        monkeypatch.setattr(metadata, "_process", unverified)
    before = direct.store.snapshot(), direct.target.path.read_bytes(), direct.path.read_bytes()
    monkeypatch.setattr(
        supervisor, "finalize", lambda *args, **kwargs: pytest.fail("unpaired finalize")
    )
    assert hooks.handle(json.dumps(payload).encode()) is None
    assert (
        direct.store.snapshot(),
        direct.target.path.read_bytes(),
        direct.path.read_bytes(),
    ) == before


@pytest.mark.parametrize("change", ["birth", "uid", "environment", "cwd"])
def test_parent_change_during_receipt_pairing_never_finalizes(direct, monkeypatch, change):
    read = binding.read_registration

    def replaced(target):
        data = read(target)
        if change == "birth":
            direct.parent.create_time = lambda: direct.identity.created_at + 1
        elif change == "uid":
            direct.parent.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
        elif change == "environment":
            direct.environment["UNRELATED_PARENT_VALUE"] = "changed"
        elif change == "cwd":
            direct.parent.cwd = lambda: str(direct.target.launch_directory.parent)
        else:
            direct.parent.cmdline = lambda: ["claude", "different-arguments"]
        return data

    monkeypatch.setattr(binding, "read_registration", replaced)
    monkeypatch.setattr(
        supervisor, "finalize", lambda *args, **kwargs: pytest.fail("changed parent")
    )
    assert hooks.handle(json.dumps(direct.payload).encode()) is None


def test_end_without_channels_still_stops_only_its_bound_original_worker(direct, processes):
    child = spawn_worker(direct, processes)
    before = direct.store.snapshot(), direct.path.read_bytes()
    direct.parent.cmdline = lambda: ["claude", "--model", "receiving-model"]
    assert hooks.handle(json.dumps(direct.payload).encode()) is True
    child.wait(timeout=3)
    assert workers.read_workers(direct.target, "watchers") == []
    assert (direct.store.snapshot(), direct.path.read_bytes()) == before


def test_matching_record_is_not_adopted_when_original_source_or_context_differs(
    direct, monkeypatch
):
    resolve = binding.native_session
    for field in ("session_id", "history_context"):
        monkeypatch.setattr(
            binding,
            "native_session",
            lambda *args, field=field, **kwargs: replace(
                resolve(*args, **kwargs), **{field: "unrelated"}
            ),
        )
        assert hooks.handle(json.dumps(direct.payload).encode()) is None


def test_direct_hook_reserves_stop_budget_without_changing_owned_defaults(direct, monkeypatch):
    calls = []
    monkeypatch.setattr(
        supervisor, "finalize", lambda *args, **kwargs: calls.append((args, kwargs)) or True
    )
    assert hooks.handle(json.dumps(direct.payload).encode()) is True
    receipt, _, environment = calls[0][0]
    options = calls[0][1]
    assert receipt == supervisor.Receipt(direct.target, SID, direct.owner)
    assert environment == direct.environment and environment is not direct.environment
    assert "timeout" not in options and options["checkpoint"] is False
    assert 0 < options["stop_timeout"] <= 2


@pytest.mark.parametrize("sid", [SID, "27000000-0000-4000-8000-000000000002"])
def test_delayed_end_and_captured_receipt_preserve_newer_owner_worker(
    direct, processes, monkeypatch, sid
):
    receipt, environment = binding.ending(SID, direct.target.launch_directory, 1)
    replacement = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    process = psutil.Process(replacement.pid)
    identity = workers.ProcessIdentity(process.pid, process.create_time())
    live = sessions.process_alive
    # Explicit OS-boundary transition: prior Native instance is now dead; the
    # replacement has a different real PID/birth and a fresh Core owner label.
    monkeypatch.setattr(
        sessions, "process_alive", lambda value: False if value == direct.identity else live(value)
    )
    home = storage.native_home(environment)
    native = NativeSession(
        "claude",
        sid,
        direct.target.launch_directory,
        owner=RuntimeOwner(
            "",
            identity,
            binding._runtime(direct.target, direct.target.launch_directory, home, sid, identity),
        ),
    )
    native = replace(native, history_context=read_context.encode(native, home))
    register(direct.target, native, direct.adapter, 2)
    current = registered_owner(direct.target, read_registration(direct.target))[0]
    assert current.agent_id == receipt.owner.agent_id
    assert current.generation != receipt.owner.generation
    child = spawn_worker(direct, processes)
    before = direct.store.snapshot(), direct.target.path.read_bytes(), direct.path.read_bytes()
    assert hooks.handle(json.dumps(direct.payload).encode()) is None
    assert (
        supervisor.finalize(
            receipt, {"claude": direct.adapter}, environment, timeout=0.3, stop_timeout=0.3
        )
        is False
    )
    assert workers.read_workers(direct.target, "watchers")[0]["status"] == "running"
    assert (
        direct.store.snapshot(),
        direct.target.path.read_bytes(),
        direct.path.read_bytes(),
    ) == before
    workers.stop_workers(
        direct.target, 2, expected_owner=current, adapters={"claude": direct.adapter}
    )
    child.wait()


@pytest.mark.parametrize("direct", [False], indirect=True)
def test_direct_end_preserves_disabled_history_while_stopping_worker(direct, processes):
    assert direct.store.snapshot() is None
    child = spawn_worker(direct, processes)
    before = direct.path.read_bytes()
    assert hooks.handle(json.dumps(direct.payload).encode()) is True
    child.wait()
    assert direct.store.snapshot() is None and direct.store.status() == {"status": "disabled"}
    assert direct.path.read_bytes() == before
    assert workers.read_workers(direct.target, "watchers") == []


def test_owned_finalizer_keeps_existing_default_budgets(direct, monkeypatch):
    calls = []
    monkeypatch.setattr(
        supervisor,
        "synchronize",
        lambda store, adapters, environment, request: calls.append(("sync", request.timeout)),
    )
    monkeypatch.setattr(
        supervisor,
        "stop_workers",
        lambda target, timeout, **kwargs: calls.append(("stop", timeout)),
    )
    assert supervisor.finalize(
        supervisor.Receipt(direct.target, SID, direct.owner),
        {"claude": direct.adapter},
        direct.environment,
    )
    assert calls == [("sync", 15.0), ("stop", 5.0)]


@pytest.mark.parametrize("change", ["missing", "empty", "malformed"])
def test_missing_or_malformed_source_locator_never_grants_end_authority(direct, processes, change):
    child = spawn_worker(direct, processes)
    path = direct.target.runtime_directory / "owners.json"
    data = json.loads(path.read_bytes())
    if change == "missing":
        data.pop("bindings")
    elif change == "empty":
        data["bindings"] = []
    else:
        data["bindings"] = [{"harness": "claude"}]
    path.write_text(json.dumps(data))
    before = direct.target.path.read_bytes(), path.read_bytes()
    assert hooks.handle(json.dumps(direct.payload).encode()) is None
    assert child.poll() is None
    assert (direct.target.path.read_bytes(), path.read_bytes()) == before
