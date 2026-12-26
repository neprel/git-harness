"""Scoped native command adaptation with a literal isolated fake executable."""

import json
import os
import sqlite3
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.defaults import DEFAULTS
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import (
    Capability,
    ProbeRequest,
    ReadHistoryRequest,
    Unsupported,
    WriteHistoryRequest,
)
from git_harness.harnesses.opencode import (
    adapter,
    cold,
    origin,
    profile,
    read,
    read_context,
    witness,
)
from git_harness.harnesses.opencode.api import APIError
from git_harness.history import (
    EventKind,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
)
from git_harness.processes import ProcessIdentity
from git_harness.runtime import Budget
from git_harness.session import NativeSession, RuntimeOwner, atomic_json, process_alive
from git_harness.validation import duration
from tests.unit.test_opencode_origin import bound_origin, dead_child


@pytest.fixture(params=["linux", "darwin"])
def native(request, workspace, monkeypatch, fake_clock):
    controlled_time = SimpleNamespace(monotonic=fake_clock.monotonic, sleep=time.sleep)
    monkeypatch.setattr(activation, "time", controlled_time)
    original_popen, original_metadata = subprocess.Popen, cold.metadata

    def popen(*args, **kwargs):
        child = original_popen(*args, **kwargs)
        wait = child.wait
        child.wait = lambda timeout=None: wait()
        return child

    def metadata(*args, **kwargs):
        with monkeypatch.context() as scoped:
            scoped.setattr(cold, "time", controlled_time)
            return original_metadata(*args, **kwargs)

    monkeypatch.setattr(cold, "subprocess", SimpleNamespace(**dict(vars(subprocess), Popen=popen)))
    monkeypatch.setattr(cold, "metadata", metadata)
    selected, environment = profile.selected(workspace.environment)
    database = Path(selected["database"])
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE session_v2(id TEXT PRIMARY KEY,directory TEXT,version TEXT)")
    db.close()
    control = workspace.root / "control.json"
    atomic_json(control, {})
    log = workspace.root / "native-calls.jsonl"
    workspace.executable(
        "opencode",
        f"""
import json,os,sys,sqlite3,time
from pathlib import Path
control=json.loads(Path({str(control)!r}).read_text())
args=sys.argv[1:]
with Path({str(log)!r}).open('a') as output:output.write(json.dumps(args)+'\\n')
if control.get('hang'):
    import subprocess
    child_code='import threading;threading.Event().wait()'
    child=subprocess.Popen([sys.executable,'-c',child_code])
    Path({str(workspace.root / "child-pid")!r}).write_text(str(child.pid))
    import threading;threading.Event().wait()
database=Path(os.environ['OPENCODE_DB'])
if args==['--version']:
    print(control.get('version','2.0.23'));raise SystemExit(0)
if args[:2]==['session','import']:
    assert args[-1]=='--standalone' and '--directory' in args
    if control.get('conflict'):print('conflict');raise SystemExit(0)
    value=json.loads(Path(args[2]).read_text());sid=value['info']['id']
    with sqlite3.connect(database) as db:
        db.execute('INSERT INTO session_v2 VALUES(?,?,?)',(sid,os.getcwd(),'2.0.23'))
    database.with_name(sid+'.json').write_text(json.dumps(value))
    print('Imported session: '+sid)
elif args[:2]==['session','export']:
    assert args[-1]=='--standalone'
    value=json.loads(database.with_name(args[2]+'.json').read_text())
    if control.get('replace'):value['messages'][0]['text']+=' replaced'
    if control.get('badexport'):print('not json');raise SystemExit(0)
    print(json.dumps(value))
else:raise SystemExit(7)
""",
    )
    event = PortableEvent(
        "old",
        Provenance("fixture", "A", 0),
        EventKind.MESSAGE,
        MessageContent("owned cold context 世界"),
        Role.USER,
    )
    tested_platform = request.param
    request = WriteHistoryRequest(
        workspace.work, environment, (event,), ProjectionBoundary(1, 1, "old"), 3
    )
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform=tested_platform))
    return selected, request, control, log


def calls(log):
    return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []


def test_real_writer_returns_copied_ids_and_full_cold_reader_supports_ram_delta(native):
    selected, request, _, log = native
    written = adapter.Adapter().write_history(request)
    assert written.verified and written.session.owner is None
    context = read_context.parse(written.session.history_context, written.session.session_id)
    assert (
        context.origin == selected
        and context.projection is None
        and context.imported_cursor is None
    )
    loaded = read.read(ReadHistoryRequest(written.session, 3))
    assert loaded.events[0].content.text == request.events[0].content.text
    assert loaded.projection is None
    repeated = read.read(ReadHistoryRequest(written.session, 3, loaded.cursor))
    assert not repeated.events
    assert sum(row[:2] == ["session", "import"] for row in calls(log)) == 1
    assert not Path(selected["service_file"]).exists()
    assert witness.WitnessAdapter().probe(ProbeRequest(written.session, 1)).available is False


def test_ended_bound_view_reads_cold_prefix_without_reviving_backend(native, workspace, processes):
    selected, request, _, log = native
    written = adapter.Adapter().write_history(request)
    ended = dead_child(processes)
    bound = bound_origin(workspace, ended, selected)
    session = replace(written.session, owner=bound.owner, runtime_context=bound.runtime_context)
    before = calls(log)
    loaded = read.read(ReadHistoryRequest(session, 3))
    assert loaded.events[0].content.text == request.events[0].content.text
    assert loaded.projection is None
    assert loaded.session.owner == bound.owner
    assert loaded.session.runtime_context == bound.runtime_context
    repeated = read.read(ReadHistoryRequest(loaded.session, 3, loaded.cursor))
    assert repeated.events == () and repeated.cursor == loaded.cursor
    assert (
        calls(log)[len(before) :]
        == [
            ["--version"],
            ["session", "export", session.session_id, "--standalone"],
        ]
        * 2
    )
    assert process_alive(ended) is False and not Path(selected["service_file"]).exists()


@pytest.mark.parametrize("change", ["preview", "live-view", "unknown-view", "profile"])
def test_cold_read_preserves_preview_and_captured_profile_without_writer_admission(
    native, workspace, processes, monkeypatch, change
):
    selected, request, _, log = native
    written = adapter.Adapter().write_history(request)
    ended = dead_child(processes)
    bound = bound_origin(workspace, ended, selected)
    owner = bound.owner
    if change in {"live-view", "unknown-view"}:
        live = ProcessIdentity(os.getpid(), psutil.Process().create_time())
        owner = replace(owner, process=live)
        monkeypatch.setattr(
            witness,
            "current",
            lambda *args, **kwargs: {
                "state": "root" if change == "live-view" else "unknown",
                "session_id": written.session.session_id,
            },
        )
    elif change == "profile":
        config = origin._root(workspace.environment, "XDG_CONFIG_HOME", ".config")
        config.mkdir(parents=True, exist_ok=True)
        atomic_json(config / "service.json", {"env": {"OPENCODE_DB": "/other.sqlite"}})
    session = replace(written.session, owner=owner, runtime_context=bound.runtime_context)
    before = calls(log)
    if change == "preview":
        with pytest.raises(GitHarnessError) as error:
            read.read(ReadHistoryRequest(session, 3, dry_run=True))
        assert error.value.exit_code == 5 and calls(log) == before
    else:
        loaded = read.read(ReadHistoryRequest(session, 3))
        assert loaded.events == written.imported_events and loaded.projection is None
        assert loaded.session.launch_directory == request.launch_directory
        assert calls(log)[len(before) :] == [
            ["--version"],
            ["session", "export", session.session_id, "--standalone"],
        ]


def test_cold_preview_refuses_before_any_native_command_or_metadata_write(native):
    selected, request, _, log = native
    context = read_context.encode(selected, request.launch_directory)
    native_session = NativeSession(
        "opencode", "ses_preview", request.launch_directory, history_context=context
    )
    before = Path(selected["database"]).read_bytes()
    with pytest.raises(GitHarnessError) as error:
        read.read(ReadHistoryRequest(native_session, 1, dry_run=True))
    assert error.value.exit_code == 5 and not log.exists()
    assert Path(selected["database"]).read_bytes() == before


@pytest.mark.parametrize("mode", ["conflict", "badexport"])
def test_unknown_import_is_not_returned_as_verified_or_retried(native, mode):
    _, request, control, log = native
    atomic_json(control, {mode: True})
    with pytest.raises(GitHarnessError) as error:
        adapter.Adapter().write_history(request)
    assert error.value.exit_code == 5
    assert sum(row[:2] == ["session", "import"] for row in calls(log)) == 1


def test_full_read_accepts_changed_source_but_ram_cursor_refuses_changed_prefix(native):
    _, request, control, _ = native
    written = adapter.Adapter().write_history(request)
    original = read.read(ReadHistoryRequest(written.session, 3))
    atomic_json(control, {"replace": True})
    changed = read.read(ReadHistoryRequest(written.session, 3))
    assert changed.events != original.events and changed.projection is None
    with pytest.raises(GitHarnessError) as error:
        read.read(ReadHistoryRequest(written.session, 3, original.cursor))
    assert error.value.exit_code == 6


@pytest.mark.parametrize("change", ["disabled", "database", "state", "config"])
def test_native_overlay_conflicts_are_checked_without_spawning(native, workspace, change):
    selected, _, _, log = native
    config = origin._root(workspace.environment, "XDG_CONFIG_HOME", ".config")
    config.mkdir(parents=True, exist_ok=True)
    settings = (
        {"disabled": True}
        if change == "disabled"
        else {
            "env": {
                {
                    "database": "OPENCODE_DB",
                    "state": "XDG_STATE_HOME",
                    "config": "OPENCODE_CONFIG_DIR",
                }[change]: str(workspace.root / "other")
            }
        }
    )
    atomic_json(config / "service.json", settings)
    with pytest.raises(APIError):
        profile.selected(workspace.environment, selected)
    assert not log.exists()


def test_native_database_overlay_is_used_for_fresh_destination(native, workspace):
    _, _, _, _ = native
    config = origin._root(workspace.environment, "XDG_CONFIG_HOME", ".config")
    config.mkdir(parents=True, exist_ok=True)
    chosen = workspace.root / "explicit.sqlite"
    atomic_json(config / "service.json", {"env": {"OPENCODE_DB": str(chosen)}})
    selected, environment = profile.selected(workspace.environment)
    assert selected["database"] == environment["OPENCODE_DB"] == str(chosen)


@pytest.mark.parametrize("mode", ["missing", "malformed", "live", "dead", "unknown"])
def test_named_discovery_does_not_turn_unverified_state_into_inactivity(native, monkeypatch, mode):
    selected, _, _, _ = native
    if mode == "missing":
        assert origin.offline(selected)
        return
    path = Path(selected["service_file"])
    path.parent.mkdir(parents=True, exist_ok=True)
    info = {
        "pid": os.getpid(),
        "version": "2.0.23",
        "url": "http://127.0.0.1:12345",
        "password": "synthetic",
    }
    if mode == "malformed":
        info["password"] = ""
    atomic_json(path, info)
    if mode == "dead":

        def gone(pid):
            raise psutil.NoSuchProcess(pid)

        monkeypatch.setattr(
            origin, "psutil", SimpleNamespace(Process=gone, NoSuchProcess=psutil.NoSuchProcess)
        )
        assert origin.offline(selected)
    elif mode in ("malformed", "unknown"):
        if mode == "unknown":
            monkeypatch.setattr(origin, "process_alive", lambda process: None)
        with pytest.raises(APIError):
            origin.offline(selected)
    else:
        assert origin.offline(selected) is False


@pytest.mark.parametrize("view", ["ended", "revoked", "current", "unknown"])
def test_known_backend_end_and_named_absence_keep_view_rules(
    native, workspace, processes, monkeypatch, view
):
    selected, request, _, log = native
    ended = dead_child(processes)
    live = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    session = bound_origin(workspace, ended if view == "ended" else live, selected)
    value = json.loads(session.runtime_context)
    value["backend"] = {"pid": ended.pid, "created_at": ended.created_at}
    session = replace(session, runtime_context=json.dumps(value))
    monkeypatch.setattr(
        witness,
        "current",
        lambda *args, **kwargs: {
            "state": "root" if view == "current" else "ended" if view == "revoked" else "unknown",
            "session_id": "ses_origin",
        },
    )
    result = witness.WitnessAdapter().probe(ProbeRequest(session, 1))
    assert result.available is (False if view in ("ended", "revoked") else None)
    assert not log.exists()


def assert_owned_fake_child_dead(identity):
    while process_alive(identity) is not False:
        time.sleep(0.01)


@pytest.mark.parametrize("state", ["dead", "delayed", "alive", "unknown"])
def test_child_cleanup_observation_waits_for_known_death_without_fixture_expiry(monkeypatch, state):
    clock, seen = [0.0], []
    identity = ProcessIdentity(123, 4.0)

    def alive(value):
        seen.append(value)
        if state in {"alive", "unknown"} and len(seen) == 3:
            raise RuntimeError("controlled observation ended before known death")
        if state == "dead" or state == "delayed" and clock[0] >= 0.03:
            return False
        return None if state == "unknown" else True

    def sleep(seconds):
        clock[0] += seconds

    monkeypatch.setitem(globals(), "process_alive", alive)
    monkeypatch.setitem(globals(), "time", SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep))
    if state in {"dead", "delayed"}:
        if state == "delayed":
            assert alive(identity) is True  # The previous immediate assertion would fail.
        assert_owned_fake_child_dead(identity)
        assert clock[0] == (0.03 if state == "delayed" else 0)
    else:
        with pytest.raises(RuntimeError, match="before known death"):
            assert_owned_fake_child_dead(identity)
        assert len(seen) == 3
    assert seen and all(value is identity for value in seen)


def test_deadline_kills_owned_fake_command_group(native, workspace, monkeypatch):
    monkeypatch.setattr(cold, "subprocess", subprocess)
    import time

    _, request, control, _ = native
    atomic_json(control, {"hang": True})

    def remaining_after_ready():
        # Exercise timeout cleanup after the child group exists. Interpreter
        # startup time is not the behavior under test.
        while not (workspace.root / "child-pid").exists():
            time.sleep(0.01)
        return 0.05

    with pytest.raises(APIError):
        cold._call(
            workspace.bin / "opencode",
            ["--version"],
            dict(request.environment),
            request.launch_directory,
            workspace.root / "timeout-output",
            SimpleNamespace(remaining=remaining_after_ready),
        )
    pid = int((workspace.root / "child-pid").read_text())

    try:
        identity = ProcessIdentity(pid, psutil.Process(pid).create_time())
    except psutil.NoSuchProcess:
        return
    # The original group kill remains authoritative; observe its exact child's
    # exit within the existing stop budget instead of requiring zero-lag sampling.
    assert_owned_fake_child_dead(identity)


def test_public_cli_cold_candidate_preview_refuses_then_actual_recovers_once(
    native, workspace, monkeypatch, capsys, processes
):
    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES
    from git_harness.history import HistoryStore
    from git_harness.session import Target, register
    from tests.support.history_harness import HistoryHarness

    _, request, _, log = native
    source = HistoryHarness("alpha", workspace.root / "synthetic")
    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create("A", request.events)
    target = Target(workspace.work / "agent.json", workspace.work)
    original = processes.spawn(
        [sys.executable, "-I", "-c", "import threading; threading.Event().wait()"]
    )
    register(
        target,
        NativeSession(
            "alpha",
            "A",
            workspace.work,
            owner=RuntimeOwner(
                "", ProcessIdentity(original.pid, psutil.Process(original.pid).create_time())
            ),
        ),
        source,
        1,
    )
    original.terminate()
    original.wait()
    destination = adapter.Adapter()
    original = destination.read_history
    monkeypatch.setitem(HARNESSES, "alpha", source)
    monkeypatch.setitem(HARNESSES, "opencode", destination)
    monkeypatch.setattr(
        destination, "read_history", lambda request: (_ for _ in ()).throw(OSError("interruption"))
    )
    args = ["sync", "--target", str(target.path), "--harness", "opencode", "--json"]
    assert main(args) == 5
    capsys.readouterr()
    store = HistoryStore(target)
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    pending = import_metadata(read_registration(target)["opencode"])["unresolved"]
    before = calls(log)
    monkeypatch.setattr(destination, "read_history", original)
    assert main([*args, "--dry-run"]) == 5
    capsys.readouterr()
    assert (
        calls(log) == before
        and import_metadata(read_registration(target)["opencode"])["unresolved"] == pending
    )
    assert main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["direction"] == "reuse" and report["added_count"] == 0
    assert not store.import_path.exists()
    assert sum(row[:2] == ["session", "import"] for row in calls(log)) == 1
    assert len(store.snapshot().events) == 1
    # Pure launch validation reuses source coordinates and metadata, with no
    # standalone invocation or profile initialization.
    from git_harness.harnesses.base import LaunchRequest

    before = calls(log)
    plan = destination.launch(
        LaunchRequest(
            workspace.work, target.path, workspace.environment, report["target_session_id"]
        )
    )
    assert plan.argv == ("opencode", "--session", report["target_session_id"])
    assert plan.environment["OPENCODE_DB"] == str(Path(plan.environment["OPENCODE_DB"]).resolve())
    assert calls(log) == before
    assert main(["run", "--target", str(target.path), "--harness", "opencode", "--print"]) == 6
    assert "materialize revision" not in capsys.readouterr().out
    assert calls(log) == before and not (workspace.work / ".opencode").exists()


def test_metadata_reads_committed_wal_without_writing_database_or_wal(native):
    selected, request, _, _ = native
    path = Path(selected["database"])
    writer = sqlite3.connect(path)
    try:
        writer.execute(
            "INSERT INTO session_v2 VALUES(?,?,?)",
            ("ses_wal", str(request.launch_directory), "2.0.23"),
        )
        writer.commit()
        wal = Path(str(path) + "-wal")
        assert wal.exists() and wal.stat().st_size > 32
        before = (path.read_bytes(), wal.read_bytes())
        cold.metadata(
            selected, "ses_wal", request.launch_directory, budget=Budget(duration(DEFAULTS.timeout))
        )
        assert (path.read_bytes(), wal.read_bytes()) == before
    finally:
        writer.close()


def test_cold_read_passes_remaining_budget_to_real_exclusive_wal_lock(native, monkeypatch):
    import time

    from git_harness import runtime as activation
    from git_harness.defaults import DEFAULTS
    from git_harness.validation import duration

    selected, request, _, _ = native
    written = adapter.Adapter().write_history(request)
    # Let the immutable old-source control reach the lock wait despite its
    # separate connection-leak defect; the corrected reader closes explicitly.
    import gc

    gc.collect()
    lock = sqlite3.connect(selected["database"])
    timings = []
    original_call, original_metadata = cold._call, cold.metadata
    original_connect = cold.sqlite3.connect
    metadata_remaining, sqlite_timeouts, connections = [], [], []
    elapsed = [0.0]

    def staged_now():
        return time.monotonic() + elapsed[0]

    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=staged_now))
    monkeypatch.setattr(cold, "time", SimpleNamespace(monotonic=staged_now, sleep=time.sleep))

    def observed_connect(*args, **kwargs):
        sqlite_timeouts.append(kwargs["timeout"])
        connection = original_connect(*args, **kwargs)
        connections.append(connection)
        return connection

    def observed_call(cli, arguments, environment, cwd, path, budget):
        started = time.monotonic()
        try:
            return original_call(cli, arguments, environment, cwd, path, budget)
        finally:
            timings.append((arguments[:2], time.monotonic() - started))

    def observed_metadata(*args, **kwargs):
        started = time.monotonic()
        # Real setup uses the public allowance. Consume it at this boundary so
        # the real SQLite lock receives a small, known remaining budget.
        remaining = kwargs["budget"].remaining()
        assert remaining > 0.25
        elapsed[0] += remaining - 0.25
        metadata_remaining.append(kwargs["budget"].remaining())
        try:
            return original_metadata(*args, **kwargs)
        finally:
            timings.append(("metadata", time.monotonic() - started))

    monkeypatch.setattr(cold, "_call", observed_call)
    monkeypatch.setattr(cold, "metadata", observed_metadata)
    monkeypatch.setattr(cold.sqlite3, "connect", observed_connect)
    try:
        lock.execute("PRAGMA locking_mode=EXCLUSIVE")
        lock.execute("BEGIN EXCLUSIVE")
        started = time.monotonic()
        with pytest.raises(GitHarnessError) as error:
            read.read(ReadHistoryRequest(written.session, duration(DEFAULTS.timeout)))
        actual_elapsed = time.monotonic() - started
        # The SQLite busy handler is an opaque platform wait; do not invent a
        # subsecond wall-time guarantee. Verify the actual remaining allowance
        # at the driver boundary and retain the existing public operation bound.
        assert len(sqlite_timeouts) == len(metadata_remaining) == 1, {
            "stages": timings,
            "cause_type": type(error.value.__cause__).__name__,
        }
        assert 0 < sqlite_timeouts[0] <= metadata_remaining[0] <= 0.25
        assert len(connections) == 1
        with pytest.raises(sqlite3.ProgrammingError):
            connections[0].execute("SELECT 1")
        assert error.value.exit_code == 5, {
            "elapsed": actual_elapsed,
            "stages": timings,
            "cause_type": type(error.value.__cause__).__name__,
        }
    finally:
        lock.rollback()
        lock.close()


def test_internal_actual_read_override_keeps_canonical_preview_no_import(
    native, workspace, monkeypatch, capsys, processes
):
    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES
    from git_harness.history import HistoryStore, SyncRequest, synchronize
    from git_harness.session import Target, register
    from tests.support.history_harness import HistoryHarness

    _, request, _, log = native
    source = HistoryHarness("alpha", workspace.root / "source")
    source.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")
    source.create("A", request.events)
    target = Target(workspace.work / "agent.json", workspace.work)
    original = processes.spawn(
        [sys.executable, "-I", "-c", "import threading; threading.Event().wait()"]
    )
    register(
        target,
        NativeSession(
            "alpha",
            "A",
            workspace.work,
            owner=RuntimeOwner(
                "", ProcessIdentity(original.pid, psutil.Process(original.pid).create_time())
            ),
        ),
        source,
        1,
    )
    original.terminate()
    original.wait()
    monkeypatch.setitem(HARNESSES, "alpha", source)
    monkeypatch.setitem(HARNESSES, "opencode", adapter.Adapter())
    assert main(["sync", "--target", str(target.path), "--harness", "opencode", "--json"]) == 0
    sid = json.loads(capsys.readouterr().out)["target_session_id"]
    store = HistoryStore(target)
    before = store.index_path.read_bytes()
    before_commands = calls(log)
    request = SyncRequest(3, harness="opencode", session_id=sid, dry_run=True, enable=False)
    from git_harness.history import HistoryConflict

    with pytest.raises(HistoryConflict, match="copied context.*unavailable"):
        synchronize(store, HARNESSES, workspace.environment, request)
    assert calls(log) == before_commands and store.index_path.read_bytes() == before
    result = synchronize(store, HARNESSES, workspace.environment, request, _read_dry_run=False)
    assert result.changed is False and result.target_session_id == sid
    assert store.index_path.read_bytes() == before
    assert sum(row[:2] == ["session", "import"] for row in calls(log)) == 1
    assert len(calls(log)) > len(before_commands)


def test_explicit_disable_channel_does_not_silently_use_saved_channel_database(native, workspace):
    selected, _, _, log = native
    selected = {
        **selected,
        "database": str(Path(selected["database"]).with_name("opencode-feature.db")),
    }
    environment = {**workspace.environment, "OPENCODE_DISABLE_CHANNEL_DB": "true"}
    with pytest.raises(APIError):
        profile.selected(environment, selected)
    assert not log.exists()


@pytest.mark.parametrize("release", ["opencode v99.0.0", ""])
def test_cold_contract_and_exact_prefix_do_not_depend_on_release(native, release):
    _, request, control, log = native
    control.write_text(json.dumps({"version": release}))
    written = adapter.Adapter().write_history(request)
    assert written.verified
    loaded = read.read(ReadHistoryRequest(written.session, 3))
    assert loaded.events[0].content == request.events[0].content
    assert sum(row[:2] == ["session", "import"] for row in calls(log)) == 1


def test_full_cold_read_ignores_obsolete_activity_and_import_progress(native, monkeypatch):
    selected, request, _, log = native
    written = adapter.Adapter().write_history(request)
    context = json.loads(written.session.history_context)
    context.update(imported_cursor={"obsolete": "not a read checkpoint"}, projection="obsolete")
    session = replace(written.session, history_context=json.dumps(context))
    monkeypatch.setattr(origin, "offline", lambda *_: pytest.fail("READ used inactivity admission"))
    monkeypatch.setattr(
        witness.WitnessAdapter, "probe", lambda *_: pytest.fail("READ used action probe")
    )
    before = calls(log)
    loaded = read.read(ReadHistoryRequest(session, 3))
    assert loaded.events == written.imported_events
    assert loaded.projection is None
    assert calls(log)[len(before) :] == [
        ["--version"],
        ["session", "export", session.session_id, "--standalone"],
    ]
    assert not Path(selected["service_file"]).exists()


def test_managed_poll_never_starts_cold_cli(native):
    _, request, _, log = native
    written = adapter.Adapter().write_history(request)
    before = calls(log)
    with pytest.raises(GitHarnessError) as error:
        read.read(ReadHistoryRequest(written.session, 3, poll=True))
    assert error.value.code == "native_history_unavailable"
    assert calls(log) == before


def test_cold_import_keeps_positive_inactivity_guard(native, monkeypatch):
    selected, request, _, log = native
    monkeypatch.setattr(origin, "offline", lambda *_: False)
    with pytest.raises(APIError, match="before cold import"):
        cold.transfer(
            selected,
            request.launch_directory,
            request.environment,
            Budget(3),
            "ses_uncreated",
            payload=b"{}",
        )
    assert calls(log) == []


def test_plain_cold_source_preview_and_saved_read_survive_receiving_profile_change(
    native, workspace, monkeypatch, capsys
):
    import ast

    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import LaunchRequest
    from git_harness.history import HistoryStore, SourceIdentity
    from git_harness.history_origins import import_metadata
    from git_harness.session import Target, read_registration, register
    from tests.native.opencode.readiness import registration_bytes

    _, request, _, log = native
    destination = adapter.Adapter()
    written = destination.write_history(request)
    loaded = destination.read_history(ReadHistoryRequest(written.session, 3))
    target = Target(workspace.work / "agent.json", workspace.work)
    # Core collected this source's own Native IDs. No copied-ID map or unresolved
    # Core import grants reuse or holds a candidate in this plain-source case.
    register(target, written.session, destination, 1, descriptor_only=True)
    store = HistoryStore(target)
    store.enable()
    with store.writer(timeout=1) as writer:
        writer.collect(
            SourceIdentity("opencode", written.session.session_id),
            loaded.events,
            losses=loaded.losses,
        )
    identity = import_metadata(read_registration(target)["opencode"])
    assert not identity["imports"] and identity["unresolved"] is None
    basis = store.snapshot()
    # Match the already initialized Native case's configuration parent; this
    # fixture's standalone writer initializes only its data directory.
    (Path(workspace.environment["XDG_CONFIG_HOME"]) / "opencode").mkdir(parents=True, exist_ok=True)
    before_commands = calls(log)

    def files():
        return {
            p: ("file", p.stat().st_mtime_ns, p.read_bytes())
            if p.is_file()
            else ("dir", p.stat().st_mtime_ns)
            for p in workspace.root.rglob("*")
        }

    before = files()
    proof = (*registration_bytes(target), store.index_path.read_bytes())
    monkeypatch.setitem(HARNESSES, "opencode", destination)

    def forbidden(*args, **kwargs):
        pytest.fail("preview attempted Native command, creation or prompt")

    original_call = cold._call
    monkeypatch.setattr(cold, "_call", forbidden)
    monkeypatch.setattr(destination, "write_history", forbidden)
    monkeypatch.setattr("builtins.input", forbidden)
    calls_to_main = []

    def cli(arguments, environment, cwd):
        assert arguments in (
            ["run", "--target", str(target.path), "--print"],
            ["sync", "--target", str(target.path), "--json"],
        )
        assert cwd == workspace.work and environment == workspace.environment
        calls_to_main.append(arguments)
        code = main(arguments)
        output = capsys.readouterr()
        return SimpleNamespace(returncode=code, stdout=output.out, stderr=output.err)

    source = Path(__file__).parents[1] / "native/opencode/cold_controller.py"
    lifecycle = next(n for n in ast.parse(source.read_text()).body if isinstance(n, ast.Try))
    first = next(
        i
        for i, n in enumerate(lifecycle.body)
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "preview"
    )
    last = next(
        i
        for i, n in enumerate(lifecycle.body)
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and ast.unparse(n.value.func) == "progress"
        and n.value.args
        and isinstance(n.value.args[0], ast.Constant)
        and n.value.args[0].value == "history-read"
    )
    scope = dict(
        cli=cli,
        target=target,
        base=workspace.environment,
        launch=workspace.work,
        preview_basis=basis,
        files=files,
        before_files=before,
        commands=lambda: calls(log),
        before_commands=before_commands,
        native_processes=lambda: [],
        proof=proof,
        registration_bytes=registration_bytes,
        store=store,
    )
    exec(
        compile(ast.Module(body=lifecycle.body[first:last], type_ignores=[]), str(source), "exec"),
        scope,
    )
    assert len(calls_to_main) == 1 and calls(log) == before_commands

    exports = []

    def attested_call(cli, arguments, environment, cwd, output, budget):
        assert environment["OPENCODE_DB"] == str(Path(native[0]["database"]).resolve())
        if arguments[:2] == ["session", "export"]:
            exports.append(arguments)
        return original_call(cli, arguments, environment, cwd, output, budget)

    monkeypatch.setattr(cold, "_call", attested_call)
    service = Path(native[0]["service_file"])

    def service_bytes():
        return service.read_bytes() if service.exists() else None

    start = next(
        i
        for i, n in enumerate(lifecycle.body)
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and ast.unparse(n.value.func) == "progress"
        and n.value.args
        and isinstance(n.value.args[0], ast.Constant)
        and n.value.args[0].value == "history-read"
    )
    end = next(
        i
        for i, n in enumerate(lifecycle.body)
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "import_launch"
    )
    scope.update(
        opencode_read_context=read_context,
        old=written.session,
        sid=written.session.session_id,
        wrapper=workspace.bin / "opencode",
        Path=Path,
        os=SimpleNamespace(environ={"TASK013_WORKSPACE": str(workspace.root)}),
        json=json,
        atomic_json=atomic_json,
        HARNESSES=HARNESSES,
        LaunchRequest=LaunchRequest,
        APIError=APIError,
        service_bytes=service_bytes,
        absent_service=service_bytes(),
        progress=lambda stage: None,
        report={},
    )
    wrapper_before = (workspace.bin / "opencode").read_bytes()
    exec(
        compile(ast.Module(body=lifecycle.body[start:end], type_ignores=[]), str(source), "exec"),
        scope,
    )
    assert (workspace.bin / "opencode").read_bytes() == wrapper_before
    assert len(calls_to_main) == 3 and len(exports) == 2
    assert scope["report"]["captured_source_read_under_receiving_profile_change"] is True
    assert proof == (*registration_bytes(target), store.index_path.read_bytes())
