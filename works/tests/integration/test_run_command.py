"""Interactive lifecycle with real owned children and file-backed fake native history."""

import io
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.cli import main
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import Capability, DiscoverResult, LaunchPlan, Unsupported
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SyncRequest,
    synchronize,
)
from git_harness.history_origins import import_metadata
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
)
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration
PROGRAM = Path(__file__).parents[1] / "support" / "run_program.py"


class RunHarness(HistoryHarness):
    def __init__(self, name, root, target):
        super().__init__(name, root)
        self.target = target
        self.requests = []
        self.settings = {"init": True, "duration": 0.01, "exit": 0}
        self.capture = root / f"capture-{name}.json"
        self.observed = None
        self.first_discovery_refusal = self.last_discovery_refusal = None

    def __repr__(self):
        return (
            f"RunHarness(first_refusal={self.first_discovery_refusal!r}, "
            f"last_refusal={self.last_discovery_refusal!r})"
        )

    def discover(self, request):
        identity = request.launch_process or (
            self.observed.owner.process if self.observed else None
        )
        if identity is None or not self.settings["init"]:
            return Unsupported(Capability.DISCOVER, "synthetic Native integration is absent")
        deadline = time.monotonic() + (request.timeout or 1)
        predicate = "entry"

        def differs(label, rejected):
            nonlocal predicate
            if rejected:
                predicate = label
            return rejected

        while time.monotonic() < deadline:
            try:
                process = psutil.Process(identity.pid)
                argv = process.cmdline()
                runtime_image = process.exe()
                if process.create_time() != identity.created_at:
                    predicate = "birth"
                    break
                if len(argv) == 4 and Path(argv[1]) == PROGRAM:
                    plan = json.loads(Path(argv[2]).read_bytes())
                    if (
                        differs("uid", process.uids().real != os.getuid())
                        or differs("argv0", argv[0] not in {sys.executable, runtime_image})
                        or differs("cwd", process.cwd() != str(request.launch_directory))
                        or differs(
                            "request_path", Path(argv[2]) != self.root / "launch-request.json"
                        )
                        or differs(
                            "home", process.environ().get("HOME") != request.environment.get("HOME")
                        )
                        or differs("target", plan["target"] != str(self.target.path))
                        or differs("harness", plan["harness"] != self.name)
                        or differs("registration", request.registration_path != self.target.path)
                        or differs("sid", request.session_id not in (None, argv[3]))
                    ):
                        break
                    self.observed = NativeSession(
                        self.name,
                        argv[3],
                        request.launch_directory,
                        owner=RuntimeOwner("", identity),
                    )
                    return DiscoverResult(self.observed, ("actual synthetic Native argv/process",))
            except (OSError, ValueError, KeyError, psutil.Error) as error:
                category = type(error).__name__
                if category not in {
                    "NoSuchProcess",
                    "AccessDenied",
                    "ZombieProcess",
                    "FileNotFoundError",
                    "PermissionError",
                }:
                    category = next(
                        kind.__name__
                        for kind in (OSError, ValueError, KeyError, psutil.Error)
                        if isinstance(error, kind)
                    )
                predicate = "observation_" + category
                break
            time.sleep(0.001)
        if self.first_discovery_refusal is None:
            self.first_discovery_refusal = predicate
        self.last_discovery_refusal = predicate
        return Unsupported(
            Capability.DISCOVER, "synthetic Native process is not current [" + predicate + "]"
        )

    def launch(self, request):
        self.requests.append(request)
        config = self.root / "launch-request.json"
        config.write_text(
            json.dumps(
                {
                    **self.settings,
                    "harness": self.name,
                    "target": str(self.target.path),
                    "native": str(self.root.parent),
                    "capture": str(self.capture),
                    "keys": self.settings.get(
                        "keys", ["ALPHA_SESSION", "BETA_SESSION", "USER_SETTING", "AUTH_TOKEN"]
                    ),
                }
            )
        )
        return LaunchPlan(
            (sys.executable, str(PROGRAM), str(config), request.session_id or f"{self.name}-new"),
            request.launch_directory,
            dict(request.environment),
        )


@pytest.fixture
def context(workspace, monkeypatch, processes):
    target = Target(workspace.work / "agent.json", workspace.work)
    a, b = [RunHarness(name, workspace.root / "native", target) for name in ("alpha", "beta")]
    for adapter in (a, b):
        monkeypatch.setitem(HARNESSES, adapter.name, adapter)
        adapter.processes = processes
    return target, a, b


def saved(context):
    target, a, _ = context
    event = PortableEvent(
        "event",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("synthetic portable context"),
        Role.USER,
    )
    a.create("A", (event,))
    child = a.processes.spawn([sys.executable, "-c", "import time; time.sleep(0.1)"])
    process = psutil.Process(child.pid)
    owner = RuntimeOwner("", ProcessIdentity(child.pid, process.create_time()))
    register(target, NativeSession("alpha", "A", target.launch_directory, owner=owner), a, 1)
    child.wait()
    return HistoryStore(target)


def files(root):
    return {
        p: (p.is_dir(), p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
        for p in root.rglob("*")
    }


def invoke(target, *args):
    return main(["run", "--target", str(target.path), *args])


def native_spawn(monkeypatch, launch, spawn):
    # Keep installed Git Harness preflight subprocesses outside Native spawn guards.
    monkeypatch.setattr(
        launch,
        "subprocess",
        SimpleNamespace(
            Popen=spawn,
            SubprocessError=subprocess.SubprocessError,
            TimeoutExpired=subprocess.TimeoutExpired,
        ),
    )


def wait_for(path):
    deadline = time.monotonic() + 5
    while not path.exists() and time.monotonic() < deadline:
        time.sleep(0.01)
    assert path.exists()


def test_discovery_diagnostic_preserves_first_refusal_queries_and_private_values(
    context, workspace, processes, monkeypatch
):
    import fcntl

    from git_harness.harnesses.base import DiscoverRequest, LaunchRequest

    target, adapter, _ = context
    release = workspace.work / "release"
    release.touch()
    adapter.settings.update(release=str(release), duration=0)
    plan = adapter.launch(
        LaunchRequest(target.launch_directory, target.path, workspace.environment)
    )
    actual_psutil = psutil
    calls = []

    class Trace:
        def __init__(self, pid):
            self.process = actual_psutil.Process(pid)
            self.label = "caller" if pid is None else "native"

        def __getattr__(self, name):
            value = getattr(self.process, name)
            if name in {"cmdline", "exe", "create_time", "uids", "cwd", "environ"}:

                def observe(*args, **kwargs):
                    calls.append((self.label, name))
                    return value(*args, **kwargs)

                return observe
            return value

    observed = SimpleNamespace(**vars(actual_psutil))
    observed.Process = lambda pid=None: Trace(pid)
    with release.open("rb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        child = processes.spawn(plan.argv)
        try:
            wait_for(adapter.capture)  # Existing Native startup output, not association proof.
            identity = ProcessIdentity(child.pid, actual_psutil.Process(child.pid).create_time())
            request = DiscoverRequest(
                target.launch_directory,
                workspace.environment,
                registration_path=target.path,
                launch_process=identity,
            )
            monkeypatch.setattr(sys.modules[RunHarness.__module__], "psutil", observed)
            failed = adapter.discover(replace(request, environment={"HOME": "PRIVATE_HOME"}))
            assert isinstance(failed, Unsupported) and failed.reason.endswith("[home]")
            expected_queries = [
                ("native", "cmdline"),
                ("native", "exe"),
                ("native", "create_time"),
                ("native", "uids"),
                ("native", "cwd"),
                ("native", "environ"),
            ]
            assert calls == expected_queries
            calls.clear()
            failed = adapter.discover(replace(request, session_id="PRIVATE_SID"))
            assert isinstance(failed, Unsupported) and failed.reason.endswith("[sid]")
            assert calls == expected_queries
            assert (adapter.first_discovery_refusal, adapter.last_discovery_refusal) == (
                "home",
                "sid",
            )
            calls.clear()
            positive = adapter.discover(request)
            assert (
                isinstance(positive, DiscoverResult) and positive.session.owner.process == identity
            )
            assert calls == expected_queries
            (adapter.root / "launch-request.json").write_text('{"PRIVATE_BODY":')
            failed = adapter.discover(request)
            assert isinstance(failed, Unsupported) and failed.reason.endswith(
                "[observation_ValueError]"
            )
            assert adapter.first_discovery_refusal == "home"
            rendered = repr(adapter) + repr(failed)
            assert "PRIVATE" not in rendered and str(target.path) not in rendered
            assert str(child.pid) not in rendered
        finally:
            fcntl.flock(gate, fcntl.LOCK_UN)
            child.wait(timeout=5)


def test_partial_subprocess_standin_preserves_uncaptured_child_result(context, monkeypatch):
    from git_harness import launch

    target, adapter, _ = context
    adapter.discover = lambda request: Unsupported(
        Capability.DISCOVER, "controlled absent observation"
    )
    children = []
    actual = subprocess.Popen

    def spawn(*args, **kwargs):
        child = actual(*args, **kwargs)
        children.append(child)
        return child

    native_spawn(monkeypatch, launch, spawn)
    assert invoke(target, "--harness", "alpha") == 1  # Unconfirmed capture remains failure.
    assert len(children) == 1 and children[0].returncode == 0
    assert adapter.observed is None


def test_new_target_requires_explicit_harness_and_launches_in_target_cwd(context, capsys):
    target, a, _ = context
    assert invoke(target) == 2
    assert not target.path.exists()
    assert invoke(target, "--harness", "alpha") == 0
    assert read_registration(target)["alpha"]["session_id"] == "alpha-new"
    snapshot = HistoryStore(target).snapshot()
    assert snapshot is not None and not snapshot.events  # No invented conversation.
    assert json.loads(a.capture.read_text())["cwd"] == str(target.launch_directory)
    assert "integration" not in capsys.readouterr().err


def test_normal_exit_checkpoints_completed_native_suffix_without_a_history_hook(context):
    target, adapter, _ = context
    adapter.settings["duration"] = 0.3
    with ThreadPoolExecutor(1) as executor:
        running = executor.submit(invoke, target, "--harness", "alpha")
        wait_for(adapter.capture)
        sid = read_registration(target)["alpha"]["session_id"]
        adapter.append(sid, new_turn("user turn without callback"))
        adapter.append(sid, replace(new_turn("reply without callback"), role=Role.ASSISTANT))
        assert running.result() == 0
    snapshot = HistoryStore(target).snapshot()
    assert [event.content.text for event in snapshot.events] == [
        "user turn without callback",
        "reply without callback",
    ]
    before = HistoryStore(target).index_path.read_bytes()
    assert main(["sync", "--target", str(target.path), "--quiet"]) == 0
    assert HistoryStore(target).index_path.read_bytes() == before


@pytest.mark.parametrize("selected,layout", [("alpha", ".harness"), ("beta", "custom-state")])
def test_local_git_handoff_runs_in_new_home_model_and_appends_one_suffix(
    context, workspace, monkeypatch, selected, layout
):
    _, a, b = context
    filename = "agent.json" if layout == ".harness" else "record.json"
    monkeypatch.setenv("GIT_HARNESS_DIR", layout)
    monkeypatch.setenv("GIT_HARNESS_FILE", filename)
    target = Target(workspace.work / layout / filename, workspace.work)
    a.target = b.target = target
    a.settings["duration"] = 0.3
    content = "preserve literal user path " + str(workspace.work)
    with ThreadPoolExecutor(1) as executor:
        running = executor.submit(
            main, ["run", "--target", str(workspace.work), "--harness", "alpha"]
        )
        wait_for(a.capture)
        sid = read_registration(target)["alpha"]["session_id"]
        a.append(sid, new_turn(content))
        assert running.result() == 0
    source_store = HistoryStore(target)
    source_events = source_store.snapshot().events
    git_executable = shutil.which("git", path=os.defpath)
    assert git_executable is not None

    def git(*arguments, cwd=workspace.work):
        return subprocess.run(
            [
                git_executable,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                *arguments,
            ],
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    remote = workspace.root / "synthetic-remote.git"
    receiving = workspace.root / "receiving-checkout"
    git("init", "--bare", "--quiet", str(remote))
    git("init", "--quiet")
    git("add", "-f", str(target.path.relative_to(workspace.work)))
    # History is ignored by default; deliberately include portable files only.
    git(
        "add",
        "-f",
        "--",
        str((source_store.root / "index.json").relative_to(workspace.work)),
        *(str(path.relative_to(workspace.work)) for path in source_store.root.glob("*.jsonl")),
    )
    git("commit", "--quiet", "-m", "synthetic portable conversation")
    git("push", "--quiet", str(remote), "HEAD:refs/heads/main")
    git("clone", "--quiet", "--branch", "main", str(remote), str(receiving))
    received = Target(receiving / layout / filename, receiving)
    received_store = HistoryStore(received)
    assert not received.runtime_directory.exists() and not received_store.runtime.exists()
    assert received_store.snapshot().events == source_events
    home = workspace.root / "receiving-native-home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("FIXTURE_MODEL", "receiving-selected-model")
    native_root = workspace.root / "receiving-native-files"
    receiving_adapters = {
        name: RunHarness(name, native_root, received) for name in ("alpha", "beta")
    }
    for name, adapter in receiving_adapters.items():
        monkeypatch.setitem(HARNESSES, name, adapter)
    adapter = receiving_adapters[selected]
    adapter.settings.update(duration=0.3, keys=["HOME", "FIXTURE_MODEL"])
    with ThreadPoolExecutor(1) as executor:
        running = executor.submit(main, ["run", "--target", str(receiving), "--harness", selected])
        wait_for(adapter.capture)
        capture = json.loads(adapter.capture.read_text())
        imported = adapter.data(capture["session_id"])
        assert capture["environment"] == {
            "HOME": str(home),
            "FIXTURE_MODEL": "receiving-selected-model",
        }
        assert len(imported["records"]) == len(source_events)
        adapter.append(capture["session_id"], new_turn("receiving new turn"))
        adapter.append(
            capture["session_id"], replace(new_turn("receiving answer"), role=Role.ASSISTANT)
        )
        assert running.result() == 0
    after = received_store.snapshot()
    assert {event.event_id: event for event in source_events}.items() <= {
        event.event_id: event for event in after.events
    }.items()
    original_ids = {event.event_id for event in source_events}
    assert [event.content.text for event in after.events if event.event_id not in original_ids] == [
        "receiving new turn",
        "receiving answer",
    ]
    before = received_store.index_path.read_bytes()
    assert main(["sync", "--target", str(received.path), "--quiet"]) == 0
    assert received_store.index_path.read_bytes() == before
    shared = received_store.index_path.read_text()
    for local in (
        str(workspace.work),
        workspace.environment["HOME"],
        str(receiving),
        str(home),
        "receiving-selected-model",
    ):
        assert local not in shared
    assert source_store.snapshot().events == source_events


def test_saved_session_resumes_with_clean_identity_and_preserved_user_config(context, monkeypatch):
    target, a, _ = context
    store = saved(context)
    monkeypatch.setenv("ALPHA_SESSION", "unrelated-a")
    monkeypatch.setenv("BETA_SESSION", "unrelated-b")
    monkeypatch.setenv("USER_SETTING", "keep-this")
    monkeypatch.setenv("AUTH_TOKEN", "synthetic-preserved-secret")
    a.settings["exit"] = 17
    before = read_registration(target)["agent_id"]
    assert invoke(target) == 17
    assert a.requests[-1].session_id == "A"
    capture = json.loads(a.capture.read_text())
    assert capture["session_id"] == "A"
    assert capture["environment"] == {
        "ALPHA_SESSION": None,
        "BETA_SESSION": None,
        "USER_SETTING": "keep-this",
        "AUTH_TOKEN": "synthetic-preserved-secret",
    }
    assert os.environ["ALPHA_SESSION"] == "unrelated-a"
    assert read_registration(target)["agent_id"] == before
    assert store.index_path.exists() and len(store.snapshot().events) == 1
    before_history = store.index_path.read_bytes()
    synchronize(store, HARNESSES, {}, SyncRequest(1))
    assert store.index_path.read_bytes() == before_history


def test_print_preserves_new_and_saved_target(context, workspace, monkeypatch, capsys):
    target, a, _ = context
    # Native planning itself is adapter-owned; this fake must also obey read-only planning.
    monkeypatch.setattr(
        a,
        "launch",
        lambda req: LaunchPlan(
            ("native", "--resume", req.session_id) if req.session_id else ("native",),
            req.launch_directory,
            req.environment,
        ),
    )
    before = files(workspace.root)
    assert invoke(target, "--harness", "alpha", "--print") == 0
    assert files(workspace.root) == before and not target.path.exists()
    saved(context)
    before = files(workspace.root)
    assert invoke(target, "--print") == 0
    assert files(workspace.root) == before
    assert "native --resume A" in capsys.readouterr().out


def test_enabled_switch_uses_shared_sync_and_verified_returned_id(context, capsys):
    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    assert invoke(target, "--harness", "beta") == 0
    imported = b.writes[0]
    assert b.requests[-1].session_id == imported
    data = read_registration(target)
    assert data["harness"] == "beta" and data["alpha"]["session_id"] == "A"
    assert data["beta"]["session_id"] == imported
    assert a.data("A")["records"][0]["content"]["text"] == "synthetic portable context"
    assert "prior contents to its provider" in (target.path.parent / "diagnostics.log").read_text()
    assert "prior contents to its provider" not in capsys.readouterr().err


@pytest.mark.parametrize("selected", ["alpha", "beta"])
def test_normal_run_receives_independent_snapshot_and_reuses_registered_local_session(
    context, tmp_path, monkeypatch, selected
):
    source_target, source_a, source_b = context
    source = saved(context)
    synchronize(source, {"alpha": source_a, "beta": source_b}, {}, SyncRequest(1))
    original = source.snapshot()
    receiving_cwd = tmp_path / "independent-receiving"
    receiving_cwd.mkdir()
    target = Target(receiving_cwd / "record.json", receiving_cwd)
    target.path.write_bytes(source_target.path.read_bytes())
    store = HistoryStore(target)
    store.root.mkdir()
    for path in (source.index_path, *(source.root / item.name for item in original.segments)):
        (store.root / path.name).write_bytes(path.read_bytes())
    adapters = {
        name: RunHarness(name, tmp_path / "receiving-native", target) for name in ("alpha", "beta")
    }
    for adapter in adapters.values():
        monkeypatch.setitem(HARNESSES, adapter.name, adapter)
        original_read = adapter.read_history

        def read_local(request, read=original_read):
            assert request.session.session_id != "A", "source-machine history must not be read"
            return read(request)

        adapter.read_history = read_local
    monkeypatch.setenv("USER_SETTING", "receiving-setting")
    monkeypatch.setenv("AUTH_TOKEN", "receiving-dummy")
    assert not target.runtime_directory.exists() and not store.runtime.exists()
    assert invoke(target, "--harness", selected) == 0
    data = read_registration(target)
    local_id = data[selected]["session_id"]
    assert data["harness"] == selected and local_id != "A"
    owner = adapters[selected].observed.owner
    assert owner is not None and not psutil.pid_exists(owner.process.pid)
    assert not (target.runtime_directory / "owners.json").exists()
    adapter = adapters[selected]
    assert len(adapter.writes) == 1 and adapter.requests[-1].session_id == local_id
    capture = json.loads(adapter.capture.read_text())
    assert capture["cwd"] == str(receiving_cwd)
    assert capture["environment"]["USER_SETTING"] == "receiving-setting"
    assert store.snapshot().events == original.events
    assert adapter.data(local_id)["records"][0]["content"]["text"] == "synthetic portable context"
    before = store.index_path.read_bytes()
    assert invoke(target) == 0
    assert adapter.requests[-1].session_id == local_id and len(adapter.writes) == 1
    assert store.index_path.read_bytes() == before and store.snapshot().events == original.events


def test_print_migration_and_failed_migration_do_not_launch_fresh(context, workspace, capsys):
    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    before = files(workspace.root)
    assert invoke(target, "--harness", "beta", "--print") == 0
    assert files(workspace.root) == before and not b.writes and not b.requests
    assert "materialize revision 1" in capsys.readouterr().out
    b.write_error = OSError("synthetic private error")
    assert invoke(target, "--harness", "beta") == 5
    assert not b.requests and read_registration(target)["harness"] == "alpha"
    assert import_metadata(read_registration(target)["beta"])["unresolved"]
    assert "synthetic private error" not in capsys.readouterr().err


def test_existing_configured_target_automatically_shares_saved_history(context):
    target, a, b = context
    saved(context)
    b.create("B")
    # Preserve a known-dead local proof for the synthetic previously used beta runtime.
    child = b.processes.spawn([sys.executable, "-c", "import time; time.sleep(0.1)"])
    process = psutil.Process(child.pid)
    owner = RuntimeOwner("", ProcessIdentity(child.pid, process.create_time()))
    register(target, NativeSession("beta", "B", target.launch_directory, owner=owner), b, 1)
    child.wait()
    assert invoke(target, "--harness", "alpha") == 0
    assert a.requests[-1].session_id == "A" and not a.writes and not b.writes
    assert HistoryStore(target).index_path.exists()
    assert len(HistoryStore(target).snapshot().events) == 1


def test_missing_enabled_history_requires_explicit_saved_context_choice(context, monkeypatch):
    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    a.path("A").unlink()
    assert invoke(target) == 3
    assert not a.requests and not a.writes
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda prompt: "yes")
    assert invoke(target) == 0
    assert a.requests[-1].session_id == a.writes[0]
    assert a.requests[-1].session_id != "A"


def test_empty_missing_saved_context_never_becomes_a_new_session(context):
    target, a, b = context
    saved(context).enable()
    a.path("A").unlink()
    assert invoke(target, "--harness", "beta") == 3
    assert not a.requests and not b.requests and not b.writes


def test_confirmed_live_session_blocks_concurrent_launch_and_allows_child_init(context):
    target, a, _ = context
    import fcntl

    release = a.root / "release-alpha"
    release.parent.mkdir(parents=True, exist_ok=True)
    with release.open("wb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        a.settings.update(duration=0, release=str(release))
        with ThreadPoolExecutor(1) as executor:
            running = executor.submit(invoke, target, "--harness", "alpha")
            try:
                wait_for(a.capture)
                assert target.path.exists()  # Child init acquired its own target mutation lease.
                assert not (target.runtime_directory / "launch.json").exists()
                # Only the original child waits. Lost current-session evidence
                # must expose a second launch rather than deadlock it on this gate.
                a.settings.pop("release")
                assert not running.done()
                assert invoke(target, "--harness", "alpha", "--timeout", "10ms") == 6
                assert len(a.requests) == 1
            finally:
                fcntl.flock(gate, fcntl.LOCK_UN)
            assert running.result() == 0
    assert len(a.requests) == 1


def test_native_exit_keeps_replacement_selection_and_status(context):
    target, a, _ = context
    a.settings.update(duration=0.4, exit=17)
    with ThreadPoolExecutor(1) as executor:
        running = executor.submit(invoke, target, "--harness", "alpha")
        wait_for(a.capture)
        data = read_registration(target)
        data["alpha"]["session_id"] = "explicit-successor"
        atomic_json(target.path, data)
        before = target.path.read_bytes()
        assert running.result() == 17
    assert target.path.read_bytes() == before
    assert not target.runtime_directory.exists()


def test_missing_integration_warns_once_without_bounding_child_lifetime(context, capsys):
    target, a, _ = context
    a.settings.update(init=False, duration=0.25, exit=19)
    assert invoke(target, "--harness", "alpha", "--timeout", "10ms") == 19
    assert (target.path.parent / "diagnostics.log").read_text().count(
        "Native integration did not confirm the launched selection"
    ) == 1
    assert (
        "Native integration did not confirm the launched selection" not in capsys.readouterr().err
    )
    assert not target.path.exists()
    assert not (target.runtime_directory / "launch.json").exists()


@pytest.mark.parametrize("replacement", [False, True])
def test_native_signal_exit_status_is_returned(context, monkeypatch, replacement):
    import fcntl
    import signal
    from threading import Event

    from git_harness import launch

    target, a, _ = context
    release = a.root / "release-publication"
    release.parent.mkdir(parents=True, exist_ok=True)
    a.settings.update(signal=True, release=str(release), publication_gate=True)
    captured, registered, children = [], Event(), []
    discover = a.discover
    waiting = launch.wait_registration
    popen = launch.subprocess.Popen

    def discover_after_child_prepared(request):
        wait_for(a.capture)
        return discover(request)

    def capture(*args, **kwargs):
        native = waiting(*args, **kwargs)
        captured.append(native)
        registered.set()
        return native

    def spawn(*args, **kwargs):
        child = popen(*args, **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(a, "discover", discover_after_child_prepared)
    monkeypatch.setattr(launch, "wait_registration", capture)
    native_spawn(monkeypatch, launch, spawn)
    with release.open("wb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        with ThreadPoolExecutor(1) as executor:
            running = executor.submit(invoke, target, "--harness", "alpha")
            try:
                assert registered.wait(5), "parent did not capture the gated actual Native child"
                assert len(captured) == len(children) == 1 and captured[0] is not None
                assert captured[0].owner.process.pid == children[0].pid
                assert json.loads(a.capture.read_text()) == {"publication_pending": True}
                data = read_registration(target)
                assert data["alpha"]["session_id"] == captured[0].session_id
                if replacement:
                    data["agent_id"] = "explicit-foreign-selection"
                    data["alpha"]["session_id"] = "explicit-successor"
                    atomic_json(target.path, data)
                before = target.path.read_bytes()
            finally:
                fcntl.flock(gate, fcntl.LOCK_UN)
            assert running.result() == 143
    assert children[0].returncode == -signal.SIGTERM
    observed = json.loads(a.capture.read_text())
    assert observed["session_id"] == captured[0].session_id
    assert observed["publication_refused"] is True
    assert target.path.read_bytes() == before


def test_other_native_callback_registration_errors_still_propagate(context, workspace):
    from git_harness.harnesses.base import LaunchRequest

    target, adapter, _ = context
    adapter.settings["signal"] = True
    plan = adapter.launch(
        LaunchRequest(target.launch_directory, target.path, workspace.environment)
    )
    original = b"invalid selected descriptor"
    target.path.write_bytes(original)
    result = subprocess.run(plan.argv, cwd=plan.cwd, env=plan.environment, capture_output=True)
    assert result.returncode == 1 and b"GitHarnessError" in result.stderr
    assert b"synthetic Native callback publication refused" not in result.stderr
    assert not adapter.capture.exists() and target.path.read_bytes() == original


def test_restored_descriptor_launch_uses_live_handoff_and_old_adapter_recheck(context):
    target, a, b = context
    a.create("A")
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    assert invoke(target, "--harness", "beta") == 0
    assert read_registration(target)["harness"] == "beta"
    assert read_registration(target)["alpha"]["session_id"] == "A"
    assert b.requests[-1].session_id is None


@pytest.mark.parametrize("preview", [False, True])
def test_absent_descriptor_preserves_source_without_old_activity_admission(
    context, workspace, monkeypatch, preview
):
    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    target.path.unlink()
    before = files(workspace.root)
    events = store.snapshot().events
    a.probe = lambda request: pytest.fail("old source activity became a launch veto")
    if preview:
        assert invoke(target, "--harness", "beta", "--print") == 0
    else:
        import fcntl
        from threading import Event

        from git_harness import launch

        release = workspace.work / "receiving-release"
        release.touch()
        b.settings["release"] = str(release)
        returned, captured = Event(), []
        waiting = launch.wait_registration

        def capture(*args, **kwargs):
            native = waiting(*args, **kwargs)
            captured.append((native, args[3], args[4]))
            returned.set()
            return native

        monkeypatch.setattr(launch, "wait_registration", capture)
        with release.open("rb") as gate, ThreadPoolExecutor(1) as executor:
            fcntl.flock(gate, fcntl.LOCK_EX)
            running = executor.submit(invoke, target, "--harness", "beta")
            try:
                assert returned.wait(5), "parent capture did not return"
                assert len(captured) == 1
                native, child, identity = captured[0]
                assert native is not None and native.owner.process == identity
                assert native.session_id == b.writes[0] and child.poll() is None
            finally:
                fcntl.flock(gate, fcntl.LOCK_UN)
            assert running.result(timeout=5) == 0
    assert a.path("A").read_bytes() == before[a.path("A")][2]
    assert store.snapshot().events == events
    if preview:
        assert files(workspace.root) == before and not b.writes and not b.requests
    else:
        assert len(b.writes) == len(b.requests) == 1
        assert read_registration(target)["beta"]["session_id"] == b.writes[0]


@pytest.mark.parametrize("ended_before_discovery", [True, False])
def test_absent_descriptor_capture_uses_actual_child_lifetime(
    context, workspace, monkeypatch, ended_before_discovery
):
    """Actual helper/Core: ended observation versus a gate held through capture."""
    import fcntl

    from git_harness import launch

    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    target.path.unlink()
    source, events = a.path("A").read_bytes(), store.snapshot().events
    a.probe = lambda request: pytest.fail("old source activity became a launch veto")
    release = workspace.work / "capture-release"
    release.touch()
    b.settings.update(duration=0, release=str(release))
    children, captured, outcomes = [], [], {}
    discover, waiting, popen = b.discover, launch.wait_registration, launch.subprocess.Popen
    actual_psutil = psutil

    def spawn(*args, **kwargs):
        child = popen(*args, **kwargs)
        children.append(child)
        return child

    with release.open("rb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)

        def observe(request):
            if request.launch_process is None or outcomes:
                return discover(request)
            wait_for(b.capture)
            child = children[0]
            process = actual_psutil.Process(child.pid)
            assert process.create_time() == request.launch_process.created_at
            assert process.status() not in (actual_psutil.STATUS_ZOMBIE, actual_psutil.STATUS_DEAD)
            if ended_before_discovery:
                fcntl.flock(gate, fcntl.LOCK_UN)
                assert child.wait(timeout=5) == 0
                assert not actual_psutil.pid_exists(child.pid)
            for name in ("cmdline", "exe", "create_time", "uids", "cwd", "environ", "status"):
                try:
                    getattr(process, name)()
                    outcomes[name] = "returned"
                except actual_psutil.Error as error:
                    outcomes[name] = type(error).__name__
            if not ended_before_discovery:
                assert set(outcomes.values()) == {"returned"}
                foreign = discover(replace(request, session_id="foreign-session"))
                assert isinstance(foreign, Unsupported) and foreign.reason.endswith("[sid]")

                class Denied:
                    def __getattr__(self, name):
                        if name == "environ":
                            raise actual_psutil.AccessDenied(child.pid)
                        return getattr(process, name)

                observed = SimpleNamespace(**vars(actual_psutil))
                observed.Process = lambda pid: Denied()
                with monkeypatch.context() as scoped:
                    scoped.setattr(sys.modules[RunHarness.__module__], "psutil", observed)
                    failed = discover(request)
                assert isinstance(failed, Unsupported)
                assert failed.reason.endswith("[observation_AccessDenied]")
                assert process.is_running() and child.poll() is None
            result = discover(request)
            assert isinstance(result, Unsupported if ended_before_discovery else DiscoverResult)
            return result

        def capture(*args, **kwargs):
            native = waiting(*args, **kwargs)
            captured.append(native)
            if not ended_before_discovery:
                assert native is not None
                assert native.owner.process.pid == children[0].pid
                assert (
                    native.owner.process.created_at
                    == actual_psutil.Process(children[0].pid).create_time()
                )
                assert children[0].poll() is None
            fcntl.flock(gate, fcntl.LOCK_UN)
            return native

        monkeypatch.setattr(b, "discover", observe)
        monkeypatch.setattr(launch, "wait_registration", capture)
        native_spawn(monkeypatch, launch, spawn)
        try:
            code = invoke(target, "--harness", "beta")
        finally:
            fcntl.flock(gate, fcntl.LOCK_UN)
            for child in children:
                child.wait(timeout=5)
    assert len(children) == len(captured) == len(b.requests) == len(b.writes) == 1
    assert children[0].returncode == 0
    assert (captured[0] is None) == ended_before_discovery
    assert code == (1 if ended_before_discovery else 0)
    assert a.path("A").read_bytes() == source and store.snapshot().events == events
    assert read_registration(target)["beta"]["session_id"] == b.writes[0]
    print({"ended_before_discovery": ended_before_discovery, "getter_outcomes": outcomes})


def test_absent_descriptor_inactive_source_can_restore_and_launch(context):
    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    target.path.unlink()
    assert invoke(target, "--harness", "beta") == 0
    assert b.requests[-1].session_id == b.writes[0]
    assert read_registration(target)["beta"]["session_id"] == b.writes[0]
    assert len(store.snapshot().events) == 1 and a.path("A").exists()


def test_source_activity_during_read_does_not_rewrite_source_on_materialization(context):
    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    target.path.unlink()
    original = a.read_history

    def reactivated(request):
        result = original(request)
        a.active.add("A")
        return result

    a.read_history = reactivated
    canonical_before = store.snapshot().events
    native_before = a.path("A").read_bytes()
    assert invoke(target, "--harness", "beta") == 0
    assert len(b.writes) == len(b.requests) == 1
    assert a.path("A").read_bytes() == native_before
    assert store.snapshot().events == canonical_before


def test_absent_descriptor_receives_new_context_without_adopting_old_import(context):
    target, a, b = context
    store = saved(context)
    result = synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="beta"))
    target.path.unlink()
    b.active.add(result.target_session_id)
    before = b.path(result.target_session_id).read_bytes()
    assert invoke(target, "--harness", "beta") == 0
    assert len(b.writes) == 2 and len(b.requests) == 1
    assert b.requests[0].session_id != result.target_session_id
    assert b.path(result.target_session_id).read_bytes() == before
    assert store.snapshot().events[0].content.text == "synthetic portable context"


def new_turn(text):
    return PortableEvent(
        "incoming",
        Provenance("fixture", "source", 1),
        EventKind.MESSAGE,
        MessageContent(text),
        Role.USER,
    )


def test_canonical_extension_during_launch_planning_refuses_stale_context(context, monkeypatch):
    import git_harness.launch as launch

    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    original = b.launch

    def advancing(request):
        a.append("A", new_turn("arrived during native argument planning"))
        synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="alpha"))
        return original(request)

    b.launch = advancing
    native_spawn(monkeypatch, launch, lambda *a, **k: pytest.fail("stale plan spawned"))
    assert invoke(target, "--harness", "beta") == 6
    assert read_registration(target)["alpha"]["session_id"] == "A" and len(b.writes) == 1
    assert import_metadata(read_registration(target)["beta"])["imports"][b.writes[0]]["native"]
    assert store.snapshot().revision == 2 and len(store.snapshot().events) == 2
    assert len(b.data(b.writes[0])["records"]) == 1


@pytest.mark.parametrize(
    "change", ["extension", "mapping", "pending-import", "segment", "missing-native"]
)
def test_history_change_between_prepare_and_spawn_refuses_and_preserves_it(
    context, monkeypatch, change
):
    import git_harness.launch as launch

    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    original = launch.prepare

    def interleaved(*args, **kwargs):
        data, prepared = original(*args, **kwargs)
        if change == "extension":
            a.append("A", new_turn("arrived after prepare"))
            synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="alpha"))
        elif change == "mapping":
            value = b.data(prepared.session_id)
            value["records"].append({"omitted": "private_reasoning"})
            b.save(prepared.session_id, value)
            synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="beta"))
            assert store.snapshot().revision == prepared.revision
            assert any(loss.reason == "private_reasoning" for loss in store.snapshot().losses)
        elif change == "pending-import":
            record = read_registration(target)
            metadata = import_metadata(record["beta"])
            metadata["unresolved"] = {
                "canonical": [event.event_id for event in store.snapshot().events],
                "candidate": None,
                "location": None,
            }
            record["beta"]["history_import"] = json.dumps(metadata)
            atomic_json(target.path, record)
        elif change == "segment":
            path = store.root / store.snapshot().segments[-1].name
            path.write_bytes(path.read_bytes() + b"unindexed canonical tail\n")
        else:
            b.path(prepared.session_id).unlink()
        return data, prepared

    monkeypatch.setattr(launch, "prepare", interleaved)
    native_spawn(monkeypatch, launch, lambda *a, **k: pytest.fail("stale plan spawned"))
    assert invoke(target, "--harness", "beta") == (2 if change == "segment" else 6)
    assert len(b.writes) == 1
    assert read_registration(target)["alpha"]["session_id"] == "A"
    if change == "extension":
        assert store.snapshot().revision == 2
    if change == "pending-import":
        assert import_metadata(read_registration(target)["beta"])["unresolved"]


@pytest.mark.parametrize("phase", ["planning", "after-prepare"])
def test_history_mutation_during_or_after_planning_refuses_spawn(context, monkeypatch, phase):
    import git_harness.launch as launch

    target, a, _ = context
    store = saved(context)
    before = target.path.read_bytes()
    if phase == "planning":
        original = a.launch

        def enable(request):
            store.enable(timeout=0.01)
            return original(request)

        a.launch = enable
    else:
        original = launch.prepare

        def enable(*args, **kwargs):
            result = original(*args, **kwargs)
            a.append("A", new_turn("history changed after prepared launch"))
            synchronize(store, HARNESSES, {}, SyncRequest(1))
            return result

        monkeypatch.setattr(launch, "prepare", enable)
    native_spawn(monkeypatch, launch, lambda *a, **k: pytest.fail("disabled plan spawned"))
    assert invoke(target) == 6
    if phase == "planning":
        assert store.index_path.exists()  # Concurrent metadata remains; changed pin refuses launch.
        assert not store.snapshot().events and store.snapshot().source is None
    else:
        assert store.snapshot().revision == 2
    assert target.path.read_bytes() == before and not a.writes


def test_print_detects_changed_history_after_existing_destination_plan(context, monkeypatch):
    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="beta"))

    def advancing(request):
        a.append("A", new_turn("external source change during print"))
        synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="alpha"))
        return LaunchPlan(("native", "--resume", request.session_id), request.launch_directory, {})

    monkeypatch.setattr(b, "launch", advancing)
    assert invoke(target, "--harness", "beta", "--print") == 6
    assert len(b.writes) == 1 and store.snapshot().revision == 2
    assert read_registration(target)["harness"] == "alpha"


def test_spawn_serializes_history_writers_then_releases_before_waiting(context, monkeypatch):
    import git_harness.launch as launch
    from git_harness.errors import GitHarnessError

    target, a, _ = context
    store = HistoryStore(target)
    original = launch.subprocess.Popen

    def attempt_writer():
        try:
            store.enable(timeout=0.02)
        except GitHarnessError as error:
            return error.code
        return "unexpected-success"

    def spawn(*args, **kwargs):
        with ThreadPoolExecutor(1) as executor:
            assert executor.submit(attempt_writer).result() == "lock_timeout"
        return original(*args, **kwargs)

    native_spawn(monkeypatch, launch, spawn)
    a.settings["duration"] = 0.5
    with ThreadPoolExecutor(1) as executor:
        running = executor.submit(invoke, target, "--harness", "alpha")
        wait_for(a.capture)
        # Native init acquired its mutation lock; history lease also ended after spawn.
        assert target.path.exists()
        assert store.enable(timeout=0.05).revision == 0
        assert running.result() == 0


def test_native_extension_after_prepare_is_verified_without_reimport(context, monkeypatch):
    import git_harness.launch as launch

    target, a, b = context
    store = saved(context)
    synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1))
    original = launch.prepare

    def interleaved(*args, **kwargs):
        result = original(*args, **kwargs)
        a.append("A", new_turn("native turn not yet checkpointed"))
        return result

    monkeypatch.setattr(launch, "prepare", interleaved)
    native_spawn(monkeypatch, launch, lambda *a, **k: pytest.fail("stale native context"))
    assert invoke(target, "--harness", "beta") == 6
    assert store.snapshot().revision == 1  # Final verification is memory-only.
    assert len(b.writes) == 1 and len(b.data(b.writes[0])["records"]) == 1
    assert len(a.data("A")["records"]) == 2 and read_registration(target)["harness"] == "alpha"


def test_orphaned_import_is_not_disabled_history_and_never_spawns(context, monkeypatch):
    import git_harness.launch as launch

    target, a, b = context
    store = saved(context)
    b.fail_readback = True
    with pytest.raises(launch.GitHarnessError):
        synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="beta"))
    private = target.path.read_bytes()
    original_events = store.snapshot().events
    store.index_path.unlink()
    for path in store.root.glob("*.jsonl"):
        path.unlink()
    a.requests.clear()
    native_spawn(monkeypatch, launch, lambda *a, **k: pytest.fail("orphaned import spawn"))
    assert invoke(target) == 5
    assert not a.capture.exists() and not b.requests
    assert target.path.read_bytes() == private
    assert store.snapshot().events == original_events and len(b.writes) == 1
    # Earlier ordinary source collection may recover missing common records;
    # candidate failure still forbids spawn or a second Native creation.
    assert import_metadata(read_registration(target)["beta"])["unresolved"]


def test_unresolved_import_cannot_automatically_create_or_spawn_destination(context, monkeypatch):
    import git_harness.launch as launch

    target, a, b = context
    store = saved(context)
    b.fail_readback = True
    with pytest.raises(launch.GitHarnessError):
        synchronize(store, {a.name: a, b.name: b}, {}, SyncRequest(1, harness="beta"))
    before = target.path.read_bytes()
    assert import_metadata(read_registration(target)["beta"])["unresolved"]
    native_spawn(monkeypatch, launch, lambda *a, **k: pytest.fail("unresolved destination spawn"))
    assert invoke(target, "--harness", "beta") == 5
    assert target.path.read_bytes() == before and len(b.writes) == 1


def test_history_writer_timeout_is_not_reported_as_duplicate_launch(context):
    target, a, b = context
    store = saved(context)
    store.enable()
    before = store.index_path.read_bytes()
    with store.writer(timeout=1):
        assert invoke(target, "--timeout", "10ms") == 5
    assert len(a.requests) == 1 and a.requests[0].session_id == "A"
    assert not b.requests and not a.writes and not b.writes
    assert store.index_path.read_bytes() == before


def test_actual_final_verification_allows_cold_read_but_public_print_does_not(
    context, monkeypatch, capsys
):
    from git_harness.errors import GitHarnessError

    target, a, _ = context
    store = saved(context)
    synchronize(store, HARNESSES, {}, SyncRequest(2))
    original = a.read_history
    intents = []

    def cold_read(request):
        intents.append(request.dry_run)
        if request.dry_run:
            raise GitHarnessError("cold_preview", "native initialization refused", 5)
        return original(request)

    monkeypatch.setattr(a, "read_history", cold_read)
    before = store.index_path.read_bytes()
    assert invoke(target, "--print") == 5
    capsys.readouterr()
    assert intents == [True] and store.index_path.read_bytes() == before
    intents.clear()
    assert invoke(target) == 0
    assert len(intents) >= 2 and not any(intents)
    assert store.index_path.read_bytes() == before and not a.writes


@pytest.mark.parametrize("existing", [False, True])
def test_normal_run_enables_lifecycle_checkpoint_and_unchanged_resume_has_no_duplicates(
    context, monkeypatch, existing
):
    target, adapter, _ = context
    if existing:
        saved(context)
    store = HistoryStore(target)
    assert not store.index_path.exists()
    adapter.settings["duration"] = 1
    with ThreadPoolExecutor(1) as executor:
        running = executor.submit(invoke, target, "--harness", "alpha")
        wait_for(adapter.capture)
        data = read_registration(target)
        sid = data["alpha"]["session_id"]
        assert adapter.observed is not None, repr(adapter)
        owner = replace(adapter.observed.owner, agent_id=data["agent_id"])
        assert psutil.Process(owner.process.pid).create_time() == owner.process.created_at
        assert store.index_path.exists()
        adapter.append(sid, new_turn("completed lifecycle user turn"))
        adapter.append(sid, replace(new_turn("completed lifecycle reply"), role=Role.ASSISTANT))
        original_discover = adapter.discover
        adapter.discover = lambda request: DiscoverResult(
            NativeSession("alpha", sid, target.launch_directory, owner=owner),
            ("synthetic lifecycle owner proof",),
        )
        monkeypatch.setattr("sys.stdin", io.StringIO("{}"))
        # Exercise the existing verified lifecycle callback, never manual opt-in.
        assert main(["sync", "--target", str(target.path), "--hook", "alpha", "--quiet"]) == 0
        assert running.result() == 0
        adapter.discover = original_discover
    snapshot = store.snapshot()
    assert [event.content.text for event in snapshot.events][-2:] == [
        "completed lifecycle user turn",
        "completed lifecycle reply",
    ]
    assert len(snapshot.events) == (3 if existing else 2)
    before = store.index_path.read_bytes()
    adapter.settings["duration"] = 0.01
    assert invoke(target) == 0
    assert adapter.requests[-1].session_id == sid
    assert store.index_path.read_bytes() == before


def test_no_index_print_describes_default_transfer_without_creating_history_or_native(
    context, workspace, monkeypatch, capsys
):
    target, source, destination = context
    store = saved(context)
    assert not store.index_path.exists()
    monkeypatch.setattr(
        destination,
        "launch",
        lambda _: pytest.fail("preview must not invent a destination session/plan"),
    )
    before = files(workspace.root)
    assert invoke(target, "--harness", "beta", "--print") == 0
    output = capsys.readouterr()
    assert "materialize revision 1 into a new beta session" in output.out
    assert "verified returned native ID" in output.out and not output.err
    assert files(workspace.root) == before
    assert not source.writes and not destination.writes and not destination.requests
    assert not store.index_path.exists()
    assert not (target.path.parent / "diagnostics.log").exists()


@pytest.fixture
def restored_worker_entry(tmp_path, monkeypatch, context):
    from git_harness import invocation
    from tests.support.worker_program import native_arguments

    script = tmp_path / "restored-worker.py"
    support = Path(__file__).parents[1] / "support"
    script.write_text(
        "import sys,json\nfrom pathlib import Path\n"
        f"sys.path.insert(0, {str(support)!r})\n"
        "from git_harness.processes import ProcessIdentity\n"
        "from git_harness.session import NativeSession,RuntimeOwner\n"
        "capture=json.loads(sys.argv.pop(1))\n"
        "native=NativeSession(capture['harness'],capture['session_id'],"
        "Path(capture['launch_directory']),capture['endpoints'],"
        "owner=RuntimeOwner(capture['agent_id'],ProcessIdentity(**capture['process'])))\n"
        "from fake_harness import FakeHarness\n"
        "from git_harness.harnesses import HARNESSES\n"
        "from git_harness.harnesses.base import DiscoverResult,ProbeResult,Activity\n"
        "from git_harness.cli import main\n"
        "for name in ('alpha', 'beta'):\n"
        "    adapter = FakeHarness()\n"
        "    adapter.name = name\n"
        "    adapter.discover = lambda request: DiscoverResult(native,('captured Native',))\n"
        "    adapter.probe = lambda request: ProbeResult(None, Activity.UNKNOWN, 'pending')\n"
        "    HARNESSES[name] = adapter\n"
        "raise SystemExit(main())\n"
    )

    def command():
        assert context[1].observed is not None
        return sys.executable, str(script), native_arguments(context[1].observed)[1]

    monkeypatch.setattr(invocation, "installed_invocation", command)


def saved_triggers(context, *, broken_log=False):
    target, _, _ = context
    saved(context)
    from git_harness.defaults import DEFAULTS
    from git_harness.validation import duration

    common = {
        "check_interval": 30,
        "unavailable_timeout": 600,
        "timeout": 5,
        "message": "status",
        "log_file": None,
    }
    (target.launch_directory / "watched").mkdir()
    definitions = {
        "watchers": {
            "files": {
                **common,
                "path": ["watched"],
                "ignore": [],
                "events": ["modified"],
                "debounce": duration(DEFAULTS.debounce),
                "max_wait": duration(DEFAULTS.max_wait),
                "inactive_for": 3600,
                "log_file": "missing/log" if broken_log else "watcher.log",
            }
        },
        "timers": {
            "hourly": {
                **common,
                "cron": None,
                "every": 3600,
                "timezone": None,
                "log_file": "timer.log",
            }
        },
    }
    atomic_json(target.path, {**read_registration(target), "triggers": definitions})
    return definitions


@pytest.mark.parametrize("broken_log", [False, True])
def test_managed_run_restores_once_after_registration_without_endpoint_then_waits_normally(
    context, restored_worker_entry, monkeypatch, broken_log
):
    import fcntl
    import threading

    from git_harness import launch
    from git_harness.processes import read_workers, stop_workers
    from git_harness.session import check_registration, current_session

    target, adapter, _ = context
    definitions = saved_triggers(context, broken_log=broken_log)
    release = target.launch_directory / "native-release"
    release.touch()
    adapter.settings.update(release=str(release), duration=0)
    ordinary_wait = threading.Event()
    real_spawn = subprocess.Popen
    observations = []

    def spawn(*args, **kwargs):
        child = real_spawn(*args, **kwargs)
        original = child.wait

        def wait(timeout=None):
            if timeout == 5:
                observations.append("bounded5")
                ordinary_wait.set()
            return original(timeout=timeout)

        child.wait = wait
        return child

    native_spawn(monkeypatch, launch, spawn)
    launch.subprocess.TimeoutExpired = subprocess.TimeoutExpired
    with release.open("rb") as gate, ThreadPoolExecutor(1) as executor:
        fcntl.flock(gate, fcntl.LOCK_EX)
        running = executor.submit(invoke, target, "--harness", "alpha")
        try:
            assert ordinary_wait.wait(10), "Core did not return to ordinary child waiting"
            assert not running.done()
            current = current_session(target, HARNESSES, 1)
            owner, alive = current.owner, True
            assert owner is not None and alive is True
            assert len(read_workers(target, "watchers")) == (0 if broken_log else 1)
            assert len(read_workers(target, "timers")) == 1
            report = check_registration(target, HARNESSES, 1)
            assert report["saved_triggers"]["timers"][0]["status"] == "running"
            assert report["saved_triggers"]["watchers"][0]["status"] == (
                "not-running" if broken_log else "running"
            )
            stop_workers(target, 2, expected_owner=owner)
            assert read_workers(target, "timers") == read_workers(target, "watchers") == []
            assert observations and set(observations) == {"bounded5"}
            # Five-second history opportunities never repeat saved-worker restore.
            assert read_registration(target)["triggers"] == definitions
        finally:
            fcntl.flock(gate, fcntl.LOCK_UN)
        assert running.result(timeout=10) == 0
    assert read_workers(target, "timers") == read_workers(target, "watchers") == []
    assert read_registration(target)["triggers"] == definitions
    if broken_log:
        assert (
            "saved watchers 'files' restore failed"
            in (target.path.parent / "diagnostics.log").read_text()
        )


def test_managed_run_with_no_registration_never_restores_saved_definitions(
    context, restored_worker_entry, monkeypatch
):
    from git_harness import processes

    target, adapter, _ = context
    definitions = saved_triggers(context)
    adapter.settings.update(init=False, duration=0)
    monkeypatch.setattr(
        processes, "start_background", lambda *a, **kw: pytest.fail("unconfirmed launch restored")
    )
    assert invoke(target, "--harness", "alpha") == 1
    assert read_registration(target)["triggers"] == definitions


def test_invalid_saved_setup_refuses_before_native_spawn(context, monkeypatch):
    from git_harness import launch

    target, _, _ = context
    saved_triggers(context)
    data = read_registration(target)
    data["triggers"]["timers"]["hourly"]["every"] = -1
    atomic_json(target.path, data)
    native_spawn(monkeypatch, launch, lambda *a, **kw: pytest.fail("invalid config spawned"))
    assert invoke(target, "--harness", "alpha") == 2


def test_self_finalizing_child_exit_during_restore_cleans_only_original_workers(
    context, restored_worker_entry, monkeypatch
):
    import fcntl

    from git_harness import launch, processes

    target, adapter, _ = context
    saved_triggers(context)
    release = target.launch_directory / "native-release"
    release.touch()
    original_plan = adapter.launch
    monkeypatch.setattr(
        adapter, "launch", lambda request: replace(original_plan(request), finalizes_history=True)
    )
    adapter.settings.update(release=str(release), duration=0)
    children = []
    original_spawn = subprocess.Popen

    def spawn(*args, **kwargs):
        child = original_spawn(*args, **kwargs)
        children.append(child)
        return child

    native_spawn(monkeypatch, launch, spawn)
    launch.subprocess.TimeoutExpired = subprocess.TimeoutExpired
    original_start = processes.start_background
    started = []
    with release.open("rb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)

        def start(*args, **kwargs):
            report = original_start(*args, **kwargs)
            started.append(report["id"])
            fcntl.flock(gate, fcntl.LOCK_UN)
            assert children[0].wait(timeout=5) == 0
            return report

        monkeypatch.setattr(processes, "start_background", start)
        try:
            assert invoke(target, "--harness", "alpha") == 0
        finally:
            fcntl.flock(gate, fcntl.LOCK_UN)
    assert len(started) == 1  # Exit prevents the second definition from starting.
    assert (
        processes.read_workers(target, "watchers") == processes.read_workers(target, "timers") == []
    )


def test_killed_parent_leaves_no_observer_and_next_run_catches_persisted_suffix(
    context,
    processes,
):
    import fcntl

    from git_harness import launch
    from git_harness.session import process_alive

    target, adapter, other = context
    release = target.launch_directory / "owned-native-gate"
    release.touch()
    script = """
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
from git_harness import launch
from git_harness.history import HistoryStore
from git_harness.session import Target
from tests.integration.test_run_command import RunHarness
target = Target(Path(sys.argv[1]), Path.cwd())
adapters = {name: RunHarness(name, Path(sys.argv[2]), target) for name in ("alpha", "beta")}
adapters["alpha"].settings.update(release=sys.argv[4], duration=0)
raise SystemExit(launch.interactive(target, HistoryStore(target), adapters, dict(os.environ),
                                   "alpha", 2, warning=lambda message: None))
"""
    with release.open("rb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        core = processes.spawn(
            [
                sys.executable,
                "-c",
                script,
                str(target.path),
                str(adapter.root.parent),
                str(Path(__file__).parents[2]),
                str(release),
            ]
        )
        wait_for(adapter.capture)
        children = [
            p
            for p in psutil.Process(core.pid).children(recursive=True)
            if len(p.cmdline()) == 4 and Path(p.cmdline()[1]) == PROGRAM
        ]
        assert len(children) == 1
        native = children[0]
        identity = ProcessIdentity(native.pid, native.create_time())
        sid = read_registration(target)["alpha"]["session_id"]
        store = HistoryStore(target)
        before = store.pin()
        core.kill()
        assert core.wait(timeout=3) < 0 and process_alive(identity) is True
        adapter.append(sid, new_turn("persisted after parent death; no hook"))
        assert store.pin() == before
        fcntl.flock(gate, fcntl.LOCK_UN)
    native.wait(timeout=3)
    assert process_alive(identity) is False
    # The receiving invocation has neither a live SDK observation nor an old
    # owner record. It reads the exact Native file through the existing origin.
    assert adapter.observed is None
    _, prepared = launch.prepare(
        target,
        store,
        {adapter.name: adapter, other.name: other},
        dict(os.environ),
        "alpha",
        2,
        preview=False,
        warning=lambda _: None,
    )
    assert prepared.session_id == sid and not adapter.writes
    snapshot = store.snapshot()
    assert [event.content.text for event in snapshot.events] == [
        "persisted after parent death; no hook"
    ]
    pin = store.pin()
    launch.prepare(
        target,
        store,
        {adapter.name: adapter, other.name: other},
        dict(os.environ),
        "alpha",
        2,
        preview=False,
        warning=lambda _: None,
    )
    assert store.pin() == pin
