"""Fresh Native lookup uses kernel peer plus existing RPC/current-root checks."""

import os
import socket
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness import session
from git_harness.harnesses.base import DiscoverRequest
from git_harness.harnesses.codex import api, owned, read_context, runtime, storage

pytestmark = pytest.mark.unit


@pytest.fixture
def recipient(tmp_path, monkeypatch):
    sid = "10000000-0000-4000-8000-000000000001"
    home = tmp_path.resolve()
    native = session.NativeSession("codex", sid, home)
    calls = []
    row = api.Thread(sid, home, None, "idle", (), True, True, None, False, "0.180.0")

    def native_home(environment):
        assert isinstance(environment.get("HOME"), str)  # actual peer, not empty caller environment
        return home

    monkeypatch.setattr(storage, "native_home", native_home)
    with tempfile.TemporaryDirectory(prefix="gh-codex-") as directory:
        path = Path(directory) / "native.sock"
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(path))
            server.listen()
            request = DiscoverRequest(
                home,
                {},
                sid,
                {"socket": str(path)},
                history_context=read_context.encode(native, home, "0.180.0"),
                timeout=1,
            )
            monkeypatch.setattr(
                owned, "endpoint_identity", lambda endpoint: owned.Endpoint((1, 1), path, (2, 2))
            )

            def verify(identity, endpoint, cwd, profile, budget, *, selected=None):
                assert identity.pid == os.getpid()
                assert (endpoint, cwd, profile) == (path, home, home)
                assert 0 < budget.remaining() <= 1
                assert selected == request.registration_path
                calls.append("server")

            monkeypatch.setattr(owned, "server", verify)

            class Client:
                def __init__(self, endpoint, identity, profile, timeout):
                    assert identity.pid == os.getpid() and endpoint == path and profile == home
                    assert 0 < timeout <= 1
                    calls.append("client")

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    pass

                def loaded(self):
                    calls.append("loaded")
                    return [sid]

                def thread(self, selected, cwd):
                    assert (selected, cwd) == (sid, home)
                    calls.append("thread")
                    return row

            monkeypatch.setattr(api, "Client", Client)
            for name in ("registered_owner", "_proofs", "owner_from_entry"):
                monkeypatch.setattr(
                    session, name, lambda *a: pytest.fail("legacy owner lookup"), raising=False
                )
            yield SimpleNamespace(request=request, calls=calls, server=server)


@pytest.mark.parametrize("saved_origin", [True, False])
def test_fresh_daemon_and_direct_root_discovery_has_no_owner_ledger_or_model_call(
    recipient,
    saved_origin,
):
    from dataclasses import replace

    request = (
        recipient.request if saved_origin else replace(recipient.request, history_context=None)
    )
    result = runtime.discover(request)
    assert result.session.owner.process.pid == os.getpid()
    assert result.session.session_id == recipient.request.session_id
    assert result.session.runtime_context is None
    assert recipient.calls == ["server", "client", "loaded", "thread"]
    with recipient.server.accept()[0] as connection:
        assert connection.recv(1) == b""  # The preliminary peer lookup writes no request.


@pytest.mark.parametrize("change", ["uid", "server", "root", "endpoint"])
def test_changed_or_unverified_native_root_never_becomes_current(recipient, monkeypatch, change):
    if change == "uid":
        monkeypatch.setattr(runtime, "peer_identity", lambda _: (os.getpid(), os.getuid() + 1))
    elif change == "server":

        def unknown(*args, **kwargs):
            raise api.APIError("Native process association cannot be established")

        monkeypatch.setattr(owned, "server", unknown)
    elif change == "root":
        monkeypatch.setattr(owned, "root", lambda *args: None)
    else:
        calls = []

        def replaced(endpoint):
            calls.append(endpoint)
            return owned.Endpoint((1, len(calls)), endpoint, (2, 2))

        monkeypatch.setattr(owned, "endpoint_identity", replaced)
    with pytest.raises(api.APIError):
        runtime.discover(recipient.request)


def test_discovery_forwards_requested_target_before_any_native_rpc(recipient, monkeypatch):
    from dataclasses import replace

    target = recipient.request.launch_directory / "foreign.json"
    calls = []

    def selected(identity, endpoint, cwd, home, budget, *, selected=None):
        calls.append("target-check")
        assert selected == target
        raise api.APIError("managed native target differs")

    monkeypatch.setattr(owned, "server", selected)
    monkeypatch.setattr(api, "Client", lambda *args: pytest.fail("foreign target RPC"))
    with pytest.raises(api.APIError, match="managed native target differs"):
        runtime.discover(replace(recipient.request, registration_path=target))
    assert calls == ["target-check"]


@pytest.fixture
def private_launch(workspace, processes, monkeypatch):
    import sys
    from dataclasses import replace

    import psutil

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.codex import registration
    from git_harness.processes import ProcessIdentity
    from tests.support.history_harness import HistoryHarness

    sid = "10000000-0000-4000-8000-000000000001"
    helper = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    backend = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    tui = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    owner = ProcessIdentity(backend.pid, psutil.Process(backend.pid).create_time())
    frontend = ProcessIdentity(tui.pid, psutil.Process(tui.pid).create_time())
    target = session.Target(workspace.work / "selected.json", workspace.work)
    endpoint = workspace.root / "control.sock"
    binary = workspace.bin / "codex"
    case = SimpleNamespace(
        target=target,
        helper=helper,
        frontend=frontend,
        backend=owner,
        endpoint=endpoint,
        shared=False,
        duplicates=[],
        roots=[],
        native=session.NativeSession(
            "codex",
            sid,
            workspace.work,
            {"socket": str(endpoint)},
            owner=session.RuntimeOwner("", owner),
        ),
    )
    case.native = replace(
        case.native,
        history_context=read_context.encode(
            case.native, Path(workspace.environment["CODEX_HOME"]), "0.180.0"
        ),
    )
    original_snapshot = registration._snapshot

    def snapshot(process):
        if process.pid == case.native.owner.process.pid:
            listen = "unix://" if case.shared else "unix://" + str(endpoint)
            args = (str(binary), "app-server", "--listen", listen)
        elif process.pid in {frontend.pid, *case.duplicates}:
            args = (str(binary), "--remote", "unix://" + str(endpoint))
        else:
            return original_snapshot(process)
        return (
            ProcessIdentity(process.pid, process.create_time()),
            os.getuid(),
            binary,
            args,
            workspace.work,
            {**workspace.environment, registration.REGISTRATION: str(target.path)},
        )

    monkeypatch.setattr(registration, "_snapshot", snapshot)
    monkeypatch.setattr(registration, "entry_matches", lambda exe, *args: exe == binary)
    discover = runtime.discover

    def dispatcher(request):
        if request.launch_process is not None:
            return discover(request)  # Actual owning dispatch and frontend validation.
        # Existing peer/root validation is the controlled Native boundary here;
        # independent real Unix-peer/RPC tests above retain that contract.
        assert request.session_id == sid and request.registration_path == target.path
        case.roots.append(request)
        from git_harness.harnesses.base import DiscoverResult

        return DiscoverResult(case.native, ("controlled Native peer/root; real process tree",))

    monkeypatch.setattr(runtime, "discover", dispatcher)
    reader = HistoryHarness("codex", workspace.root / "native")
    import copy

    adapter = copy.copy(HARNESSES["codex"])
    adapter.read_history = reader.read_history
    data = session.register(target, case.native, adapter, 2)
    case.native = replace(case.native, owner=replace(case.native.owner, agent_id=data["agent_id"]))
    reader.create(sid)
    case.adapter, case.reader, case.environment = adapter, reader, workspace.environment
    case.request = DiscoverRequest(
        workspace.work,
        workspace.environment,
        sid,
        {"socket": str(endpoint)},
        registration_path=target.path,
        timeout=2,
        launch_process=helper,
    )
    return case


@pytest.mark.parametrize(
    "change",
    [
        None,
        "alias",
        "missing-sid",
        "missing-endpoint",
        "endpoint",
        "shared",
        "foreign-backend",
        "duplicate",
    ],
)
def test_fresh_private_discovery_requires_selected_recipient_and_actual_private_tree(
    private_launch, processes, change
):
    import sys
    from dataclasses import replace

    import psutil

    from git_harness.harnesses.base import DiscoverResult, Unsupported
    from git_harness.processes import ProcessIdentity

    case = private_launch
    request = case.request
    if change == "alias":
        alias = case.endpoint.with_name("alias.sock")
        alias.symlink_to(case.endpoint)
        request = replace(request, endpoints={"socket": str(alias)})
    elif change == "missing-sid":
        request = replace(request, session_id=None)
    elif change == "missing-endpoint":
        request = replace(request, endpoints=None)
    elif change == "endpoint":
        request = replace(
            request, endpoints={"socket": str(case.endpoint.with_name("foreign.sock"))}
        )
    elif change == "shared":
        case.shared = True
    elif change == "foreign-backend":
        parent = psutil.Process().parent()
        foreign = ProcessIdentity(parent.pid, parent.create_time())
        case.native = replace(case.native, owner=replace(case.native.owner, process=foreign))
    elif change == "duplicate":
        child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
        case.duplicates.append(child.pid)
    before = case.target.path.read_bytes()
    result = case.adapter.discover(request)
    if change in {None, "alias"}:
        assert isinstance(result, DiscoverResult)
        assert result.frontend == case.frontend and result.session.owner.process == case.backend
        assert result.frontend != result.session.owner.process
        assert len(case.roots) == 1 and case.roots[0].session_id == case.native.session_id
    else:
        assert isinstance(result, Unsupported)
        assert not case.reader.reads
        if change in {"missing-sid", "missing-endpoint", "endpoint", "duplicate"}:
            assert not case.roots
    assert case.target.path.read_bytes() == before
    assert not case.target.runtime_directory.exists()


@pytest.mark.parametrize("change", [None, "shared", "foreign-backend", "selection"])
def test_actual_core_tick_reaches_private_fresh_owning_discovery_and_read(private_launch, change):
    from git_harness import launch
    from git_harness.defaults import Environment
    from git_harness.history import (
        EventKind,
        HistoryStore,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
    )

    case = private_launch
    event = PortableEvent(
        "fixture",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("completed fresh Native event"),
        Role.USER,
    )
    case.reader.create(case.native.session_id, (event,))
    store = HistoryStore(case.target, Environment.from_environ(case.environment))
    store.enable()
    from dataclasses import replace

    import psutil

    from git_harness.errors import GitHarnessError
    from git_harness.processes import ProcessIdentity

    before = store.pin(), case.target.path.read_bytes()
    captured = case.native
    if change == "shared":
        case.shared = True
    elif change == "foreign-backend":
        parent = psutil.Process().parent()
        case.native = replace(
            case.native,
            owner=replace(
                case.native.owner, process=ProcessIdentity(parent.pid, parent.create_time())
            ),
        )
    elif change == "selection":
        original = case.adapter.discover

        def changed(request):
            result = original(request)
            if request.launch_process is not None:
                data = session.read_registration(case.target)
                data["codex"]["session_id"] = "10000000-0000-4000-8000-000000000002"
                session.atomic_json(case.target.path, data)
            return result

        case.adapter.discover = changed
    if change is not None:
        with pytest.raises(GitHarnessError):
            launch.checkpoint_running(
                case.target,
                store,
                {"codex": case.adapter},
                case.environment,
                captured,
                case.helper,
                2,
            )
        assert not case.reader.reads and store.pin() == before[0]
        if change != "selection":
            assert case.target.path.read_bytes() == before[1]
        else:
            assert session.read_registration(case.target)["codex"]["session_id"].endswith("2")
        return
    result = launch.checkpoint_running(
        case.target, store, {"codex": case.adapter}, case.environment, case.native, case.helper, 2
    )
    assert result.added_count == 1 and len(case.reader.reads) == 1
    assert case.reader.reads[0].session.owner == case.native.owner
    assert store.snapshot().events[0].content.text == "completed fresh Native event"
    before = store.pin(), case.target.path.read_bytes()
    repeated = launch.checkpoint_running(
        case.target, store, {"codex": case.adapter}, case.environment, case.native, case.helper, 2
    )
    assert repeated.added_count == 0 and (store.pin(), case.target.path.read_bytes()) == before
    assert not case.target.runtime_directory.exists() and not store.runtime.exists()
