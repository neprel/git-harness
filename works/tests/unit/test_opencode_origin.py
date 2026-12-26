"""Private noncredential managed locators against a modeled native process."""

import json
import os
import sys
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.defaults import DEFAULTS
from git_harness.harnesses.opencode import origin
from git_harness.harnesses.opencode.api import APIError
from git_harness.processes import ProcessIdentity
from git_harness.session import atomic_json
from git_harness.validation import duration


@pytest.fixture
def managed(workspace, monkeypatch):
    environment = dict(workspace.environment)
    state = Path(environment["XDG_STATE_HOME"]) / "opencode"
    state.mkdir(mode=0o700)
    data = Path(environment["XDG_DATA_HOME"]) / "opencode"
    data.mkdir(mode=0o700)
    database = data / "opencode.db"
    database.write_bytes(b"isolated metadata-only fixture; never queried as native database")
    backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    info = {
        "pid": backend.pid,
        "url": "http://127.0.0.1:12345",
        "version": "2.0.23",
        "password": "fixture-password",
    }
    atomic_json(state / "service.json", info)
    opened = [database]
    arguments = ["opencode", "serve", "--service"]
    process = SimpleNamespace(
        pid=backend.pid,
        create_time=lambda: backend.created_at,
        uids=lambda: SimpleNamespace(real=os.getuid()),
        exe=lambda: "/native/opencode",
        cmdline=lambda: arguments,
        environ=lambda: environment,
        open_files=lambda: [SimpleNamespace(path=str(path)) for path in opened],
    )
    monkeypatch.setattr(origin, "psutil", SimpleNamespace(Process=lambda pid: process))
    return backend, environment, state, data, opened, arguments, info


def test_origin_captures_actual_database_and_fresh_native_connection(managed, monkeypatch):
    backend, environment, state, data, opened, _, info = managed
    saved = origin.capture(backend, info["url"])
    assert saved == {
        "version": 1,
        "mode": "managed",
        "service_file": str(state / "service.json"),
        "database": str(data / "opencode.db"),
    }
    assert "fixture-password" not in json.dumps(saved)
    monkeypatch.setenv("HOME", "/unrelated-caller")
    monkeypatch.setenv("XDG_STATE_HOME", "/unrelated-state")
    client, actual = origin.connect(saved)
    assert actual == backend and client.endpoint.password == "fixture-password"
    origin.recheck(saved, backend, client)
    assert opened[0].read_bytes().startswith(b"isolated metadata")


def test_fresh_destination_uses_requested_service_and_actual_native_origin(managed):
    backend, environment, _, _, _, _, info = managed
    selected, client, actual = origin.destination(environment)
    assert actual == backend and selected == origin.capture(backend, info["url"])
    assert client.endpoint.password == "fixture-password"


@pytest.mark.parametrize("change", ["absent", "relative", "different-profile", "stdio"])
def test_fresh_destination_never_starts_service_or_falls_back_to_another_profile(managed, change):
    _, environment, state, _, _, arguments, info = managed
    requested = dict(environment)
    if change == "absent":
        requested["XDG_STATE_HOME"] = str(state.parent / "absent")
    elif change == "relative":
        requested["XDG_STATE_HOME"] = "relative"
    elif change == "different-profile":
        other = state.parent / "other" / "opencode"
        other.mkdir(parents=True)
        atomic_json(other / "service.json", info)
        requested["XDG_STATE_HOME"] = str(other.parent)
    else:
        arguments[:] = ["opencode", "serve", "--stdio"]
    before = (state / "service.json").read_bytes()
    with pytest.raises((APIError, ValueError, OSError)):
        origin.destination(requested)
    assert (state / "service.json").read_bytes() == before


@pytest.mark.parametrize(
    "mode", ["channel", "absolute-override", "relative-override", "disabled-channel"]
)
def test_effective_database_uses_native_override_or_actual_open_channel_file(managed, mode):
    backend, environment, _, data, opened, _, info = managed
    if mode == "channel":
        selected = data / "opencode-feature.branch.db"
    elif mode == "absolute-override":
        selected = data.parent / "other.sqlite"
        environment["OPENCODE_DB"] = str(selected)
    elif mode == "relative-override":
        selected = data / "custom.sqlite"
        environment["OPENCODE_DB"] = selected.name
    else:
        selected = opened[0]
        environment["OPENCODE_DISABLE_CHANNEL_DB"] = "true"
    selected.touch()
    opened[:] = [selected]
    assert origin.capture(backend, info["url"])["database"] == str(selected)


def test_in_memory_origin_requires_same_live_instance(managed):
    backend, environment, _, _, _, _, info = managed
    environment["OPENCODE_DB"] = ":memory:"
    saved = origin.capture(backend, info["url"])
    assert saved["database"] == ":memory:"
    with pytest.raises(APIError, match="no cold origin"):
        origin.connect(saved)
    assert origin.connect(saved, instance=backend)[1] == backend
    with pytest.raises(APIError, match="instance changed"):
        origin.connect(saved, instance=replace(backend, created_at=backend.created_at + 1))


def test_in_memory_opaque_context_reuses_exact_backend_boot_and_namespace(managed):
    from git_harness.harnesses.opencode import read_context

    backend, environment, _, data, _, _, info = managed
    environment["OPENCODE_DB"] = ":memory:"
    selected = origin.capture(backend, info["url"])
    context = read_context.encode(selected, data, backend=backend)
    parsed = read_context.parse(context, "ses_fixture")
    assert parsed.instance == backend
    assert origin.connect(parsed.origin, instance=parsed.instance)[1] == backend
    value = json.loads(context)
    value["instance"]["boot"] = "different"
    with pytest.raises(ValueError):
        read_context.parse(json.dumps(value), "ses_fixture")


@pytest.mark.parametrize("saved", ["same", "birth", "pid"])
@pytest.mark.parametrize("operation", ["read", "probe"])
def test_enrolled_memory_read_and_activity_require_saved_exact_instance(
    managed, monkeypatch, saved, operation
):
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.base import ProbeRequest
    from git_harness.harnesses.opencode import read, read_context, witness
    from tests.unit.test_opencode_api import history_request, server

    backend, environment, state, _, _, _, info = managed
    environment["OPENCODE_DB"] = ":memory:"
    with server() as (api_state, client):
        info["url"] = client.endpoint.url
        atomic_json(state / "service.json", info)
        selected = origin.capture(backend, client.endpoint.url)
        request = history_request()
        metadata = json.loads(request.session.runtime_context)
        metadata.update(
            version=2, origin=selected, backend=asdict(backend), url=client.endpoint.url
        )
        captured = json.dumps(metadata)
        instance = backend
        if saved == "birth":
            instance = replace(backend, created_at=backend.created_at + 1)
        elif saved == "pid":
            instance = replace(backend, pid=backend.pid + 1)
        context = read_context.encode(selected, request.session.launch_directory, backend=instance)
        request = replace(
            request,
            session=replace(request.session, runtime_context=captured, history_context=context),
        )
        monkeypatch.setattr(read, "native_client", lambda captured: (client, backend))
        monkeypatch.setattr(read_context, "bound_client", lambda captured: (client, backend))
        if saved == "same":
            if operation == "read":
                result = read.read(request)
                assert result.events and result.session.history_context == context
            else:
                assert (
                    witness.WitnessAdapter()
                    .probe(ProbeRequest(request.session, duration(DEFAULTS.timeout)))
                    .available
                    is False
                )
            assert api_state["requests"]
        else:
            if operation == "read":
                with pytest.raises(GitHarnessError) as error:
                    read.read(request)
                assert error.value.exit_code == 5
            else:
                assert (
                    witness.WitnessAdapter().probe(ProbeRequest(request.session, 1)).available
                    is None
                )
            assert not api_state["requests"]


@pytest.mark.parametrize(
    "change", ["database", "mode", "password", "pid", "url", "missing", "ambiguous"]
)
def test_changed_origin_or_unverified_native_connection_is_not_redirected(managed, change):
    backend, environment, state, data, opened, arguments, info = managed
    saved = origin.capture(backend, info["url"])
    if change == "database":
        other = data / "opencode-other.db"
        other.touch()
        opened[:] = [other]
    elif change == "mode":
        arguments[:] = ["opencode", "serve", "--stdio"]
    elif change in {"password", "pid", "url"}:
        info[change] = {"password": "", "pid": 1, "url": "not-an-endpoint"}[change]
        atomic_json(state / "service.json", info)
    elif change == "missing":
        (state / "service.json").unlink()
    else:
        other = data / "opencode-other.db"
        other.touch()
        opened.append(other)
    with pytest.raises((APIError, ValueError, OSError)):
        origin.connect(saved)


@pytest.mark.parametrize(
    "change", ["version", "mode", "relative-service", "relative-database", "extra"]
)
def test_provided_origin_has_exact_versioned_canonical_shape(managed, change):
    backend, _, _, _, _, _, info = managed
    saved = origin.capture(backend, info["url"])
    if change == "extra":
        saved["future"] = True
    elif change.startswith("relative"):
        saved["service_file" if change.endswith("service") else "database"] = "relative"
    else:
        saved[change] = 2 if change == "version" else "stdio"
    with pytest.raises(ValueError):
        origin.validate(saved)


def test_stdio_capture_keeps_existing_live_only_format(managed):
    backend, _, _, _, _, arguments, info = managed
    arguments[:] = ["opencode", "serve", "--stdio"]
    assert origin.capture(backend, info["url"]) is None


@pytest.mark.parametrize("change", ["uid", "exe", "birth", "unknown", "dead"])
def test_capture_requires_exact_live_native_process_before_profile_access(
    managed, monkeypatch, change
):
    backend, _, _, _, _, _, info = managed
    process = origin.psutil.Process(backend.pid)
    if change == "uid":
        process.uids = lambda: SimpleNamespace(real=os.getuid() + 1)
    elif change == "exe":
        process.exe = lambda: "/unrelated/python"
    elif change == "birth":
        process.create_time = lambda: backend.created_at + 1
    else:
        monkeypatch.setattr(
            origin, "process_alive", lambda identity: None if change == "unknown" else False
        )
    process.environ = lambda: pytest.fail("unverified process must not supply a profile")
    with pytest.raises(APIError):
        origin.capture(backend, info["url"])


def bound_origin(workspace, old, selected):
    from git_harness.session import NativeSession, RuntimeOwner

    return NativeSession(
        "opencode",
        "ses_origin",
        workspace.work,
        owner=RuntimeOwner("old-owner", old),
        runtime_context=json.dumps(
            {
                "version": 1,
                "target": str(workspace.work / "agent.json"),
                "view": str(workspace.work / "old.sock"),
                "backend": asdict(old),
                "url": "http://127.0.0.1:12345",
                "origin": selected,
            }
        ),
    )


def dead_child(processes):
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    child.terminate()
    child.wait()
    return identity


def test_history_reconnect_never_rebinds_send_client_to_replacement(managed, workspace, processes):
    from git_harness.harnesses.opencode import read_context, witness

    backend, _, _, _, _, _, info = managed
    saved = origin.capture(backend, info["url"])
    enrolled = bound_origin(workspace, dead_child(processes), saved)
    client, replacement = read_context.bound_client(enrolled)
    assert replacement == backend and client.expected_pid == backend.pid
    with pytest.raises(APIError, match="bound native backend is unverified"):
        witness.native_client(enrolled)


@pytest.mark.parametrize("busy", [False, True])
@pytest.mark.parametrize("imported", [False, True])
def test_activity_uses_verified_replacement_or_import_context_without_token_authority(
    managed, workspace, processes, monkeypatch, busy, imported
):
    from git_harness.harnesses.base import Activity, ProbeRequest
    from git_harness.harnesses.opencode import read_context, witness
    from git_harness.session import NativeSession

    backend, _, _, _, _, _, info = managed
    saved = origin.capture(backend, info["url"])
    calls = []

    class Client:
        def __init__(self, endpoint, pid):
            self.endpoint = endpoint
            assert pid == backend.pid

        def busy(self, sid, cwd, timeout):
            assert sid == "ses_origin" and cwd == workspace.work and timeout > 0
            calls.append(sid)
            return busy

    monkeypatch.setattr(origin, "Client", Client)
    if imported:
        native = NativeSession(
            "opencode",
            "ses_origin",
            workspace.root,
            history_context=read_context.encode(saved, workspace.work),
        )
    else:
        enrolled = bound_origin(workspace, dead_child(processes), saved)
        native = enrolled
    result = witness.WitnessAdapter().probe(ProbeRequest(native, 1))
    assert result.available is busy and result.status == (
        Activity.BUSY if busy else Activity.OFFLINE
    )
    assert calls == ["ses_origin"]


@pytest.mark.parametrize("bad", ["format", "extra", "origin", "partial-prefix"])
def test_provided_unknown_read_context_never_redirects_to_default_profile(
    managed, workspace, monkeypatch, bad
):
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest
    from git_harness.harnesses.opencode import read, read_context, witness
    from git_harness.session import NativeSession

    backend, _, _, _, _, _, info = managed
    selected = origin.capture(backend, info["url"])
    value = json.loads(read_context.encode(selected, workspace.work))
    if bad == "format":
        value["version"] = 2
    elif bad == "extra":
        value["future"] = True
    elif bad == "origin":
        value["origin"]["database"] = "relative"
    else:
        value["projection"] = {}
    calls = []
    monkeypatch.setattr(origin, "connect", lambda *args, **kwargs: calls.append(args))
    native = NativeSession(
        "opencode", "ses_origin", workspace.work, history_context=json.dumps(value)
    )
    assert witness.WitnessAdapter().probe(ProbeRequest(native, 1)).available is None
    with pytest.raises(GitHarnessError):
        read.read(ReadHistoryRequest(native, 1))
    assert not calls


@pytest.mark.parametrize("release", ["99.0.0", None])
def test_future_release_service_keeps_actual_backend_origin(managed, release):
    backend, _, state, _, _, _, info = managed
    expected = origin.capture(backend, info["url"])
    info["version"] = release
    atomic_json(state / "service.json", info)
    assert origin.capture(backend, info["url"]) == expected
    client, observed = origin.connect(expected)
    assert observed == backend and client.endpoint.url == info["url"]


@pytest.mark.parametrize("memory", [False, True])
def test_other_boot_binding_never_inspects_or_revives_historical_backend_pid(
    workspace, monkeypatch, memory
):
    from git_harness.harnesses.opencode import read_context

    selected = {
        "version": 1,
        "mode": "managed",
        "service_file": str(workspace.work / "service.json"),
        "database": ":memory:" if memory else str(workspace.work / "native.db"),
    }
    native = replace(bound_origin(workspace, ProcessIdentity(1, 100), selected), owner=None)
    monkeypatch.setattr(
        read_context, "process_alive", lambda *args: pytest.fail("historical PID inspected")
    )
    sentinel = object()
    calls = []

    def connect(value):
        calls.append(value)
        return sentinel, ProcessIdentity(42, 200)

    monkeypatch.setattr(origin, "connect", connect)
    if memory:
        with pytest.raises(APIError, match="instance is unverified"):
            read_context.bound_client(native)
        assert calls == []
    else:
        assert read_context.bound_client(native)[0] is sentinel
        assert calls == [selected]


def test_managed_poll_cache_skips_export_only_for_unchanged_actual_origin(managed, monkeypatch):
    from git_harness.harnesses.opencode import read, read_context
    from tests.unit.test_opencode_api import history_request, server

    backend, _, state, _, _, _, info = managed
    with server() as (wire, client):
        info["url"] = client.endpoint.url
        atomic_json(state / "service.json", info)
        selected = origin.capture(backend, client.endpoint.url)
        request = history_request()
        metadata = json.loads(request.session.runtime_context)
        metadata.update(origin=selected, backend=asdict(backend), url=client.endpoint.url)
        request = replace(
            request, poll=True, cache={}, session=replace(
                request.session, runtime_context=json.dumps(metadata),
                history_context=read_context.encode(selected, request.session.launch_directory),
            ),
        )
        monkeypatch.setattr(read, "native_client", lambda _: (client, backend))
        first = read.read(request)
        count = len(wire["requests"])
        assert read.read(request) is first and len(wire["requests"]) == count
        Path(selected["database"] + "-wal").write_bytes(b"new Native database state")
        assert read.read(request).events == first.events and len(wire["requests"]) > count
