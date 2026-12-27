"""Owned read-only Unix witness and backend/view separation; no native client."""

import json
import os
import socket
import sys
import tempfile
import threading
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.harnesses.base import Activity, ProbeRequest, SendRequest
from git_harness.harnesses.opencode import witness as service
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from tests.support.clock import FakeClock


@contextmanager
def native_witness(workspace, monkeypatch):
    clock = FakeClock()
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=clock.monotonic))
    original_socket = socket.socket

    class Socket(original_socket):
        def settimeout(self, timeout):
            super().settimeout(None)

    monkeypatch.setattr(service, "socket", SimpleNamespace(**dict(vars(socket), socket=Socket)))
    with tempfile.TemporaryDirectory(prefix="gh-oc-unit-") as directory:
        path = Path(directory) / "view.sock"
        listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        listener.bind(str(path))
        path.chmod(0o600)
        listener.listen(4)
        listener.settimeout(0.05)
        identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
        metadata = json.dumps(
            {
                "version": 1,
                "target": str(workspace.work / "agent.json"),
                "session_id": "ses_owned",
                "launch_directory": str(workspace.work),
                "endpoint": str(path),
                "backend": asdict(identity),
                "url": "http://127.0.0.1:12345",
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        native = NativeSession(
            "opencode",
            "ses_owned",
            workspace.work,
            owner=RuntimeOwner("owned-otter-a111", identity),
            runtime_context=metadata,
        )
        state = {"value": "current", "wrong_pid": False}
        stop = threading.Event()

        def serve():
            while not stop.is_set():
                try:
                    connection, _ = listener.accept()
                except TimeoutError:
                    continue
                except OSError:
                    break
                with connection:
                    raw = bytearray()
                    try:
                        while b"\n" not in raw:
                            chunk = connection.recv(4096)
                            if not chunk:
                                break
                            raw.extend(chunk)
                        if not raw:
                            continue
                        request = json.loads(raw)
                        assert request == {"operation": "current"}
                        response = {
                            "state": "root"
                            if state["value"] in {"current", "other-root"}
                            else "ended"
                            if state["value"] == "revoked"
                            else "unknown",
                            "session_id": "ses_other"
                            if state["value"] == "other-root"
                            else native.session_id,
                            "pid": identity.pid + 1 if state["wrong_pid"] else identity.pid,
                            "cwd": str(workspace.work),
                            "target": str(workspace.work / "agent.json"),
                        }
                        response.update(state.get("response", {}))
                        connection.sendall(
                            json.dumps(response, separators=(",", ":")).encode() + b"\n"
                        )
                    except (OSError, ValueError):
                        pass

        thread = threading.Thread(target=serve)
        thread.start()
        try:
            yield native, state
        finally:
            stop.set()
            listener.close()
            thread.join()


def test_direct_root_query_and_endpoint_loss(workspace, monkeypatch):
    with native_witness(workspace, monkeypatch) as (native, state):
        assert service.current(native, 1)["state"] == "root"
        state["value"] = "revoked"
        assert service.current(native, 1)["state"] == "ended"
        state["value"] = "unknown"
        assert service.current(native, 1)["state"] == "unknown"
        state["wrong_pid"] = True
        with pytest.raises(service.APIError):
            service.current(native, 1)
    with pytest.raises(OSError):
        service.current(native, 1)


def test_view_and_backend_activity_remain_separate(workspace, monkeypatch):
    with native_witness(workspace, monkeypatch) as (enrolled, state):
        calls = []
        active = [False]
        process = SimpleNamespace(
            create_time=lambda: enrolled.owner.process.created_at,
            uids=lambda: SimpleNamespace(real=os.getuid()),
            environ=lambda: {"OPENCODE_PASSWORD": "backend-only"},
            cmdline=lambda: [sys.executable, "serve", "--stdio"],
            exe=lambda: sys.executable,
            cwd=lambda: str(workspace.work),
        )
        monkeypatch.setattr(
            service, "psutil", SimpleNamespace(Process=lambda pid: process, Error=psutil.Error)
        )

        class Client:
            def __init__(self, endpoint, pid):
                assert endpoint.password == "backend-only" and "backend-only" not in repr(endpoint)

            def busy(self, sid, cwd, timeout):
                calls.append(sid)
                return active[0]

        monkeypatch.setattr(service, "Client", Client)
        monkeypatch.setenv("OPENCODE_PASSWORD", "unrelated-caller")
        native = enrolled
        request = ProbeRequest(native, 1)
        adapter = service.WitnessAdapter()
        assert adapter.probe(request).status == Activity.IDLE
        state["value"] = "revoked"
        assert adapter.probe(request).available is False and calls
        active[0] = True
        assert (
            adapter.probe(request).status == Activity.BUSY
            and adapter.probe(request).available is True
        )
        active[0] = False
        state["value"] = "unknown"
        assert adapter.probe(request).available is None
        assert (
            adapter.probe(replace(request, session=replace(native, runtime_context=None))).available
            is None
        )


def test_dead_or_unknown_backend_does_not_read_caller_auth(workspace, monkeypatch):
    with native_witness(workspace, monkeypatch) as (enrolled, state):
        request = ProbeRequest(enrolled, 1)
        monkeypatch.setattr(service, "process_alive", lambda identity: False)
        assert service.WitnessAdapter().probe(request).available is None
        monkeypatch.setattr(service, "process_alive", lambda identity: None)
        assert service.WitnessAdapter().probe(request).available is None


@pytest.mark.parametrize("busy", [False, True])
@pytest.mark.parametrize("view", ["dead", "reused", "unknown", "live"])
def test_activity_checks_exact_view_death_only_after_backend_inactivity(
    workspace, processes, monkeypatch, busy, view
):
    with native_witness(workspace, monkeypatch) as (enrolled, _):
        child = processes.spawn(
            [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
        )
        identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        if view == "dead":
            child.terminate()
            child.wait()
        elif view == "reused":
            identity = replace(identity, created_at=identity.created_at - 1)
        enrolled = replace(enrolled, owner=replace(enrolled.owner, process=identity))
        backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
        calls = []

        class Client:
            def busy(self, sid, cwd, timeout):
                assert sid == enrolled.session_id and cwd == workspace.work and timeout > 0
                calls.append("activity")
                return busy

        monkeypatch.setattr(service, "native_client", lambda reference: (Client(), backend))
        original_alive = service.process_alive
        if view == "unknown":
            monkeypatch.setattr(
                service,
                "process_alive",
                lambda process: None if process == identity else original_alive(process),
            )

        def unavailable(*args, **kwargs):
            calls.append("view")
            raise service.APIError("native root unavailable")

        monkeypatch.setattr(service, "current", unavailable)
        result = service.WitnessAdapter().probe(ProbeRequest(enrolled, 1))
        assert result.available is (True if busy else False if view in {"dead", "reused"} else None)
        assert calls[0] == "activity"


@pytest.mark.parametrize("change", ["backend-exited", "deadline", "ready"])
def test_dead_view_still_requires_live_backend_and_remaining_deadline(
    workspace, processes, monkeypatch, change
):
    from git_harness import runtime as activation

    clock = [0.0]
    with native_witness(workspace, monkeypatch) as (enrolled, _):
        children = [
            processes.spawn(
                [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
            )
            for _ in range(2)
        ]
        identities = [
            ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
            for child in children
        ]
        children[0].terminate()
        children[0].wait()
        metadata = json.loads(enrolled.runtime_context)
        metadata["backend"] = asdict(identities[1])
        enrolled = replace(
            enrolled,
            owner=replace(enrolled.owner, process=identities[0]),
            runtime_context=json.dumps(metadata),
        )

        monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=lambda: clock[0]))
        calls = []

        class Client:
            def busy(self, sid, cwd, timeout):
                calls.append((sid, cwd, timeout))
                if change == "backend-exited":
                    children[1].terminate()
                    children[1].wait()
                elif change == "deadline":
                    clock[0] += 0.03
                return False

        monkeypatch.setattr(service, "native_client", lambda reference: (Client(), identities[1]))
        request = ProbeRequest(enrolled, 0.01 if change == "deadline" else 1)
        result = service.WitnessAdapter().probe(request)
        assert len(calls) == 1 and calls[0][:2] == (enrolled.session_id, workspace.work)
        assert 0 < calls[0][2] <= request.timeout
        assert children[0].poll() is not None
        assert (children[1].poll() is not None) is (change == "backend-exited")
        assert clock[0] == (0.03 if change == "deadline" else 0)
        assert result.available is (False if change == "ready" else None)


@pytest.mark.parametrize(
    "after",
    [
        "current",
        "revoked",
        "unknown",
        "missing-endpoint",
        "ambiguous-receipt",
        "backend-ended",
        "request-error",
    ],
)
def test_completed_send_survives_late_view_or_backend_change(workspace, monkeypatch, after):
    from git_harness.delivery import DeliveryResult, DeliveryStatus
    from git_harness.harnesses.opencode import send as operation
    from git_harness.harnesses.opencode.adapter import Adapter

    with native_witness(workspace, monkeypatch) as (enrolled, state):
        attempts = []
        process = SimpleNamespace(
            create_time=lambda: enrolled.owner.process.created_at,
            uids=lambda: SimpleNamespace(real=os.getuid()),
            environ=lambda: {"OPENCODE_PASSWORD": "backend-only"},
            cmdline=lambda: [sys.executable, "serve", "--stdio"],
            exe=lambda: sys.executable,
            cwd=lambda: str(workspace.work),
        )
        monkeypatch.setattr(
            service, "psutil", SimpleNamespace(Process=lambda pid: process, Error=psutil.Error)
        )

        class Client:
            def __init__(self, endpoint, pid):
                assert endpoint.password == "backend-only"

            def queue(self, sid, cwd, text, timeout):
                attempts.append((sid, cwd, text))
                if after == "request-error":
                    raise service.APIError("native response unavailable")
                if after == "backend-ended":
                    monkeypatch.setattr(operation, "process_alive", lambda backend: False)
                if after in {"revoked", "unknown"}:
                    state["value"] = after
                if after == "missing-endpoint":
                    Path(json.loads(enrolled.runtime_context)["endpoint"]).unlink()
                return DeliveryResult(
                    DeliveryStatus.UNCERTAIN
                    if after == "ambiguous-receipt"
                    else DeliveryStatus.ACCEPTED,
                    "native result",
                    "native",
                )

        monkeypatch.setattr(service, "Client", Client)
        owner = enrolled.owner
        native = enrolled
        text = "Unicode 世界\nquotes ' and $(data)\n"
        result = Adapter().send(SendRequest(native, text, 1, owner))
        assert result.status == (
            DeliveryStatus.UNCERTAIN
            if after in {"request-error", "ambiguous-receipt"}
            else DeliveryStatus.ACCEPTED
        )
        assert attempts == [(native.session_id, workspace.work, text)]


@pytest.mark.parametrize(
    "change",
    ["owner", "matching-foreign-owner", "session", "launch", "binding", "unknown", "revoked"],
)
def test_send_refuses_unverified_context_before_api_attempt(workspace, monkeypatch, change):
    from git_harness.delivery import DeliveryStatus
    from git_harness.harnesses.opencode import send as operation
    from git_harness.harnesses.opencode.adapter import Adapter

    with native_witness(workspace, monkeypatch) as (enrolled, state):
        attempts = []
        client = SimpleNamespace(queue=lambda *args: attempts.append(args))
        monkeypatch.setattr(
            operation, "native_client", lambda captured: (client, captured.owner.process)
        )
        owner = enrolled.owner
        native = enrolled
        if change == "owner":
            native = replace(native, owner=replace(owner, agent_id="another"))
        elif change == "matching-foreign-owner":
            owner = replace(
                owner, process=replace(owner.process, created_at=owner.process.created_at + 1)
            )
            native = replace(native, owner=owner)
        elif change == "session":
            native = replace(native, session_id="ses_another")
        elif change == "launch":
            native = replace(native, launch_directory=workspace.work.parent)
        elif change == "binding":
            native = replace(native, runtime_context=None)
        else:
            state["value"] = change
        assert (
            Adapter().send(SendRequest(native, "not admitted", 1, owner)).status
            == DeliveryStatus.UNCERTAIN
        )
        assert not attempts


@pytest.mark.parametrize("profile", ["xdg", "home"])
@pytest.mark.parametrize("change", [None, "pid", "url", "version", "missing", "permissions"])
def test_managed_connection_uses_only_bound_backend_profile(
    workspace, monkeypatch, profile, change
):
    with native_witness(workspace, monkeypatch) as (enrolled, _):
        reference, backend = service.reference(enrolled)
        native_home = workspace.root / "backend-home"
        state = workspace.root / "backend-state"
        environment = {"HOME": str(native_home), "OPENCODE_PASSWORD": "ignored-in-managed-mode"}
        if profile == "xdg":
            environment["XDG_STATE_HOME"] = str(state)
        else:
            state = native_home / ".local/state"
        path = state / "opencode/service.json"
        path.parent.mkdir(parents=True)
        info = {
            "pid": backend.pid,
            "url": reference["url"],
            "version": "2.0.23",
            "password": "managed-backend-only",
        }
        if change in {"pid", "url", "version"}:
            info[change] = {
                "pid": backend.pid + 1,
                "url": "http://127.0.0.1:1",
                "version": "other",
            }[change]
        if change != "missing":
            path.write_text(json.dumps(info))
            path.chmod(0o644 if change == "permissions" else 0o600)
        process = SimpleNamespace(
            create_time=lambda: backend.created_at,
            uids=lambda: SimpleNamespace(real=os.getuid()),
            environ=lambda: environment,
            cmdline=lambda: ["opencode", "serve", "--service"],
        )
        monkeypatch.setattr(
            service, "psutil", SimpleNamespace(Process=lambda pid: process, Error=psutil.Error)
        )
        monkeypatch.setenv("XDG_STATE_HOME", str(workspace.root / "unrelated-caller"))
        monkeypatch.setenv("OPENCODE_PASSWORD", "unrelated-caller")
        if change and change != "version":
            with pytest.raises((ValueError, OSError, service.APIError)):
                service.native_client(enrolled)
        else:
            client, captured = service.native_client(enrolled)
            assert captured == backend
            assert client.endpoint.password == "managed-backend-only"
            assert "managed-backend-only" not in repr(client.endpoint)


def test_current_discovery_uses_live_peer_and_backend_not_saved_owner(workspace, monkeypatch):
    from git_harness.harnesses.base import DiscoverRequest
    from git_harness.harnesses.opencode import origin

    with native_witness(workspace, monkeypatch) as (native, state):
        metadata = json.loads(native.runtime_context)
        state["response"] = {"backend_pid": os.getpid(), "url": metadata["url"]}
        captured = []
        monkeypatch.setattr(origin, "capture", lambda process, url: captured.append((process, url)))
        request = DiscoverRequest(
            workspace.work,
            {},
            native.session_id,
            {"socket": metadata["endpoint"]},
            history_context="opaque read origin; no old runtime owner",
            registration_path=workspace.work / "agent.json",
            timeout=1,
        )
        result = service.discover(request)
        assert result.session.owner.process == native.owner.process
        assert result.session.history_context == request.history_context
        assert result.session.endpoints["url"] == metadata["url"]
        assert captured == [(native.owner.process, metadata["url"])]
        state["value"] = "other-root"
        with pytest.raises(service.APIError, match="selected root"):
            service.discover(request)
        assert len(captured) == 1


@pytest.mark.parametrize(
    "response",
    [
        {"backend_pid": True, "url": "http://127.0.0.1:12345"},
        {"backend_pid": -1, "url": "http://127.0.0.1:12345"},
        {"backend_pid": os.getpid()},
        {"url": "http://127.0.0.1:12345"},
    ],
)
def test_current_discovery_refuses_incomplete_backend_reply(workspace, monkeypatch, response):
    from git_harness.harnesses.base import DiscoverRequest, Unsupported
    from git_harness.harnesses.opencode.adapter import Adapter

    with native_witness(workspace, monkeypatch) as (native, state):
        state["response"] = response
        request = DiscoverRequest(
            workspace.work,
            {},
            native.session_id,
            {"socket": json.loads(native.runtime_context)["endpoint"]},
            history_context="opaque read origin",
            registration_path=workspace.work / "agent.json",
            timeout=1,
        )
        assert isinstance(Adapter().discover(request), Unsupported)


@pytest.mark.parametrize("requested", [None, "ses_owned"])
def test_parent_discovers_unpublished_native_root_without_fabricating_sid(
    workspace,
    monkeypatch,
    requested,
):
    from git_harness import runtime
    from git_harness.harnesses.base import DiscoverRequest
    from git_harness.harnesses.opencode import origin

    with native_witness(workspace, monkeypatch) as (native, state):
        metadata = json.loads(native.runtime_context)
        state["response"] = {"backend_pid": os.getpid(), "url": metadata["url"]}
        monkeypatch.setattr(origin, "capture", lambda *a: None)
        endpoint = Path(metadata["endpoint"])
        monkeypatch.setattr(
            runtime,
            "child_sockets",
            lambda child, budget, **kw: ((native.owner.process, endpoint),),
        )
        request = DiscoverRequest(
            workspace.work,
            {},
            requested,
            registration_path=workspace.work / "agent.json",
            launch_process=native.owner.process,
            timeout=1,
        )
        assert not request.registration_path.exists()
        result = service.discover(request)
        assert result.session.session_id == "ses_owned"
        assert result.session.owner.process == native.owner.process
        assert result.session.endpoints == {"socket": str(endpoint), "url": metadata["url"]}
        assert not request.registration_path.exists()
        state["value"] = "revoked"
        with pytest.raises(service.APIError, match="launched root"):
            service.discover(request)


@pytest.mark.parametrize("change", ["none", "multiple", "birth", "sid"])
def test_parent_refuses_missing_ambiguous_or_changed_frontend(workspace, monkeypatch, change):
    from git_harness import runtime
    from git_harness.harnesses.base import DiscoverRequest
    from git_harness.harnesses.opencode import origin

    with native_witness(workspace, monkeypatch) as (native, state):
        metadata = json.loads(native.runtime_context)
        state["response"] = {"backend_pid": os.getpid(), "url": metadata["url"]}
        monkeypatch.setattr(origin, "capture", lambda *a: pytest.fail("backend must not be used"))
        expected = native.owner.process
        if change == "birth":
            expected = replace(expected, created_at=expected.created_at + 1)
        candidates = ((expected, Path(metadata["endpoint"])),)
        if change == "none":
            candidates = ()
        elif change == "multiple":
            candidates *= 2
        monkeypatch.setattr(runtime, "child_sockets", lambda *a, **kw: candidates)
        request = DiscoverRequest(
            workspace.work,
            {},
            "ses_other" if change == "sid" else None,
            registration_path=workspace.work / "agent.json",
            launch_process=native.owner.process,
            timeout=1,
        )
        with pytest.raises(service.APIError):
            service.discover(request)


@pytest.mark.parametrize("selection", ["captured", "explicit", "alias", "foreign"])
def test_send_honors_provided_native_target_before_client_or_queue(
    workspace,
    monkeypatch,
    selection,
):
    from unittest.mock import Mock

    from git_harness.delivery import DeliveryResult, DeliveryStatus
    from git_harness.harnesses.opencode import send as operation

    with native_witness(workspace, monkeypatch) as (native, state):
        target = workspace.work / "agent.json"
        target.write_text("{}")
        if selection == "captured":
            supplied = None
        elif selection == "alias":
            supplied = workspace.work / "alias.json"
            supplied.symlink_to(target)
        elif selection == "foreign":
            supplied = workspace.work / "foreign.json"
            supplied.write_text("{}")
        else:
            supplied = target
        queue = Mock(return_value=DeliveryResult(DeliveryStatus.ACCEPTED, "complete", "native"))
        client = Mock(return_value=(SimpleNamespace(queue=queue), native.owner.process))
        monkeypatch.setattr(operation, "native_client", client)
        result = operation.send(SendRequest(native, "literal", 1, native.owner, supplied))
        if selection == "foreign":
            assert result.status is DeliveryStatus.UNCERTAIN
            client.assert_not_called()
            queue.assert_not_called()
        else:
            assert result.status is DeliveryStatus.ACCEPTED
            client.assert_called_once_with(native)
            queue.assert_called_once()


@pytest.mark.parametrize("failure", ["unknown", "api", "os", "selection-change", "deadline"])
def test_actual_check_entry_preserves_closed_reason_and_private_capture_without_log(
    workspace, monkeypatch, capsys, tmp_path, failure
):
    from git_harness import session
    from git_harness.cli import main
    from git_harness.commands import check
    from git_harness.harnesses.opencode import read_context
    from tests.unit.test_opencode_readiness_retention import observer

    with native_witness(workspace, monkeypatch) as (enrolled, state):
        state["value"] = "unknown"
        monkeypatch.setattr(session, "time", activation.time)
        calls = []

        class Client:
            def busy(self, sid, cwd, timeout):
                calls.append("busy")
                if failure == "deadline":
                    activation.time.monotonic.__self__.advance(16)
                return False

        monkeypatch.setattr(
            read_context, "bound_client", lambda native: (Client(), enrolled.owner.process)
        )
        actual = service.current
        primary = (
            service.APIError("PRIVATE_BODY_AUTH_PATH")
            if failure == "api"
            else OSError(13, "PRIVATE_BODY_AUTH_PATH")
        )

        def current(*args, **kwargs):
            calls.append("current")
            if failure in {"api", "os"}:
                raise primary
            if failure == "selection-change":
                session.atomic_json(
                    target.path,
                    {
                        "agent_id": enrolled.owner.agent_id,
                        "harness": "opencode",
                        "opencode": {"session_id": "ses_new"},
                    },
                )
            return actual(*args, **kwargs)

        monkeypatch.setattr(service, "current", current)
        monkeypatch.setattr(session, "current_session", lambda *args, **kwargs: enrolled)
        monkeypatch.setattr(check, "HARNESSES", {"opencode": service.WitnessAdapter()})
        monkeypatch.chdir(workspace.work)
        for key, value in workspace.environment.items():
            monkeypatch.setenv(key, value)
        target = session.Target(workspace.work / "agent.json", workspace.work)
        session.atomic_json(
            target.path,
            {
                "agent_id": enrolled.owner.agent_id,
                "harness": "opencode",
                "opencode": {"session_id": enrolled.session_id},
            },
        )
        before = {
            p.relative_to(workspace.root): p.read_bytes()
            for p in workspace.root.rglob("*")
            if p.is_file()
        }
        code = main(["check", "--json", "--target", str(target.path)])
        captured = capsys.readouterr()
        result = json.loads(captured.out)
        assert code == 5 and result["available"] is None and result["status"] == "unknown"
        if failure in {"selection-change", "deadline"}:
            assert result["reason"] is None
        else:
            expected = {
                "unknown": "view-state: unknown",
                "api": "view-current: api-error",
                "os": "view-current: permission",
            }[failure]
            assert expected in result["reason"]
        assert captured.err == "" and "PRIVATE" not in captured.out
        expected_calls = ["busy"] if failure == "deadline" else ["busy", "current"]
        assert calls == expected_calls
        after = {
            p.relative_to(workspace.root): p.read_bytes()
            for p in workspace.root.rglob("*")
            if p.is_file()
        }
        if failure == "selection-change":
            assert set(before) == set(after)
            key = target.path.relative_to(workspace.root)
            assert {k: v for k, v in before.items() if k != key} == {
                k: v for k, v in after.items() if k != key
            }
        else:
            assert before == after
        assert not (target.path.parent / "diagnostics.log").exists()
        retained = tmp_path / "retained"
        retained.mkdir()
        scope, _, _, _ = observer(retained)
        scope["capture_readiness"](
            SimpleNamespace(returncode=code, stdout=captured.out, stderr=captured.err),
            target,
            enrolled,
        )
        private = json.loads((retained / "controller.json").read_text())
        assert json.loads(private["readiness"]["stdout"])["reason"] == result["reason"]
        assert calls == expected_calls


@pytest.fixture
def owning_frontends(workspace, processes, monkeypatch):
    from git_harness.harnesses.opencode import origin
    from git_harness.harnesses.opencode.adapter import Adapter
    from git_harness.session import Target

    backend = processes.spawn(
        [sys.executable, "-I", "-c", "import time;print('READY',flush=True);time.sleep(60)"]
    )
    assert backend.stdout.readline() == b"READY\n"
    backend_identity = ProcessIdentity(backend.pid, psutil.Process(backend.pid).create_time())
    target = Target(workspace.work / "agent.json", workspace.work)
    adapter = Adapter()
    captures = []

    def actual_backend(process, url):
        assert process == backend_identity and url == "http://127.0.0.1:12345"
        peer = psutil.Process(process.pid)
        assert peer.create_time() == process.created_at and peer.uids().real == os.getuid()
        assert Path(peer.cwd()) == workspace.work
        assert peer.environ()["HOME"] == workspace.environment["HOME"]
        captures.append(process)
        return None  # Controlled no-history Native backend boundary, not a persistent origin.

    monkeypatch.setattr(origin, "capture", actual_backend)
    program = """
import json,os,socket,sys
from pathlib import Path
path=Path(sys.argv[1]);source=Path(sys.argv[2]);quit_file=Path(sys.argv[3])
with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as server:
 server.bind(str(path));path.chmod(0o600);server.listen(8);server.settimeout(.05)
 print('READY',flush=True)
 while not quit_file.exists():
  try:connection,_=server.accept()
  except TimeoutError:continue
  with connection:
   raw=b''
   while b'\\n' not in raw:raw+=connection.recv(4096)
   assert json.loads(raw)=={'operation':'current'}
   row=json.loads(source.read_text());row['pid']=os.getpid()
   connection.sendall(json.dumps(row).encode()+b'\\n')
"""
    with tempfile.TemporaryDirectory(prefix="gh-opencode-") as local:
        selected = Path(local)
        selected.chmod(0o700)

        def frontend(name, sid):
            # child_sockets requires the ordinary resource directory prefix.
            directory = selected / ("gh-opencode-" + name)
            directory.mkdir(mode=0o700)
            response = directory / "response.json"
            response.write_text(
                json.dumps(
                    {
                        "state": "root",
                        "session_id": sid,
                        "cwd": str(workspace.work),
                        "target": str(target.path),
                        "backend_pid": backend.pid,
                        "url": "http://127.0.0.1:12345",
                    }
                )
            )
            child = processes.spawn(
                [
                    sys.executable,
                    "-I",
                    "-c",
                    program,
                    str(directory / "view.sock"),
                    str(response),
                    str(directory / "quit"),
                ]
            )
            assert child.stdout.readline() == b"READY\n"
            identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
            return child, identity, directory / "view.sock", directory / "quit"

        yield SimpleNamespace(
            target=target,
            adapter=adapter,
            backend=backend,
            backend_identity=backend_identity,
            captures=captures,
            frontend=frontend,
        )


@pytest.mark.parametrize("publication", ["parent", "callback", "foreign"])
def test_managed_parent_captures_actual_frontend_across_callback_publication(
    workspace, owning_frontends, publication
):
    from git_harness import launch
    from git_harness.harnesses.base import DiscoverRequest
    from git_harness.session import read_registration, register

    case = owning_frontends
    target, adapter = case.target, case.adapter
    child, identity, endpoint, _ = case.frontend("owned", "ses_owned")
    if publication in {"callback", "foreign"}:
        chosen_identity, chosen_endpoint = identity, endpoint
        if publication == "foreign":
            _, chosen_identity, chosen_endpoint, _ = case.frontend("foreign", "ses_foreign")
        observed = service.discover(
            DiscoverRequest(
                workspace.work,
                workspace.environment,
                registration_path=target.path,
                launch_process=chosen_identity,
                timeout=3,
            )
        )
        assert observed.session.owner.process == chosen_identity
        assert observed.session.endpoints["socket"] == str(chosen_endpoint)
        register(target, observed.session, adapter, 3, select=False)
    previous = target.path.read_bytes() if target.path.exists() else None
    captured = launch.wait_registration(
        target,
        None,
        SimpleNamespace(harness="opencode", session_id=None),
        child,
        identity,
        adapters={"opencode": adapter},
        environment=workspace.environment,
        timeout=3,
    )
    if publication == "foreign":
        assert captured is None and target.path.read_bytes() == previous
    else:
        assert captured.owner.process == identity and captured.session_id == "ses_owned"
        assert captured.endpoints["socket"] == str(endpoint)
        assert captured.launch_directory == workspace.work
        assert service.reference(captured)[1] == case.backend_identity
        assert read_registration(target)["opencode"]["socket"] == str(endpoint)
        if publication == "callback":
            assert target.path.read_bytes() == previous
    assert case.captures and all(process == case.backend_identity for process in case.captures)


@pytest.mark.parametrize(
    "ordering", ["early-quit", "parent-history", "foreign", "cold-initial", "cold-resumed"]
)
def test_actual_controller_quit_waits_for_owning_parent_history(
    workspace, owning_frontends, monkeypatch, ordering
):
    import ast
    import subprocess
    import time

    from git_harness import launch
    from git_harness.harnesses.base import (
        Capability,
        DiscoverRequest,
        LaunchPlan,
        ReadHistoryResult,
        Unsupported,
    )
    from git_harness.history import (
        EventKind,
        HistoryConflict,
        HistoryStore,
        MessageContent,
        NativeCursor,
        PortableEvent,
        Provenance,
        Role,
        SourceIdentity,
        canonical_event_id,
    )
    from git_harness.session import action_endpoints, process_alive, read_registration, register

    case = owning_frontends
    target, adapter = case.target, case.adapter
    child, identity, _, quit_file = case.frontend("owned", "ses_owned")
    callback_identity = identity
    if ordering == "foreign":
        _, callback_identity, _, _ = case.frontend("foreign", "ses_foreign")
    callback = service.discover(
        DiscoverRequest(
            workspace.work,
            workspace.environment,
            registration_path=target.path,
            launch_process=callback_identity,
            timeout=3,
        )
    ).session
    cold = ordering.startswith("cold-")
    literals = (
        "LAUNCH_INPUT_control",
        "LAUNCH_CASE_FIXED_REPLY",
        "LAUNCH_CORE_MESSAGE_control",
        "LAUNCH_CASE_FIXED_REPLY",
    )
    if cold:
        literals = (
            "COLD_SCOPE_OLD_CONTEXT",
            "COLD_SCOPE_FIXED_REPLY",
            "COLD_SCOPE_NEW_TURN",
            "COLD_SCOPE_FIXED_REPLY",
        )
        if ordering == "cold-initial":
            literals = literals[:2]
    events = []
    for index, literal in enumerate(literals):
        provenance = Provenance("opencode", "ses_owned", index, "message-" + str(index))
        events.append(
            PortableEvent(
                canonical_event_id(provenance),
                provenance,
                EventKind.MESSAGE,
                MessageContent(literal),
                Role.USER if index % 2 == 0 else Role.ASSISTANT,
            )
        )
    events = tuple(events)
    store = HistoryStore(target)
    assert store.snapshot() is None
    baseline = events[:2] if ordering == "cold-resumed" else ()
    if baseline:
        store.enable()
        with store.writer(timeout=1) as writer:
            writer.collect(SourceIdentity("opencode", "ses_owned"), baseline)
    read_calls, warnings, verification_reads = [], [], []
    gate = {"ready": False, "tick": False}
    native_discovery = adapter.discover

    def delayed_discovery(request):
        if not gate["ready"]:
            return Unsupported(Capability.DISCOVER, "controlled parent observation pending")
        return native_discovery(request)

    def completed_receiving(request):
        assert request.session.session_id == "ses_owned" and case.backend.poll() is None
        if request.session.owner is None:
            # No persistent Native origin exists in this Unix-only control.
            # Prelaunch verification may reread only the already saved prefix.
            assert ordering == "cold-resumed" and not gate["ready"]
            verification_reads.append(request)
            return ReadHistoryResult(
                request.session,
                baseline,
                NativeCursor("opencode", "ses_owned", "controlled-api-v1", len(baseline), "0" * 64),
            )
        assert service.reference(request.session)[1] == case.backend_identity
        read_calls.append(request)
        return ReadHistoryResult(
            request.session,
            events,
            NativeCursor("opencode", "ses_owned", "controlled-api-v1", len(events), "0" * 64),
        )

    adapter.discover = delayed_discovery
    adapter.read_history = completed_receiving
    plan = LaunchPlan(
        tuple(child.args),
        workspace.work,
        workspace.environment,
        fresh_session=ordering != "cold-resumed",
    )

    def prepared(*args, **kwargs):
        store.enable()
        return None, launch.PreparedLaunch(
            "opencode",
            "ses_owned" if ordering == "cold-resumed" else None,
            plan,
            history_pin=store.pin(),
        )

    monkeypatch.setattr(launch, "prepare", prepared)
    finalizations = []

    def completed_exit(*args, **kwargs):
        # This fixture has no persistent Native origin. Cold finalization is outside this control.
        assert args[4].session_id == "ses_owned" and child.poll() == 0
        assert store.snapshot().events == events and read_calls
        finalizations.append(args[4])
        return True

    monkeypatch.setattr(launch, "checkpoint_exit", completed_exit)
    path = Path(__file__).parents[1] / "native/opencode/cases_controller.py"
    function = next(
        n
        for n in ast.parse(path.read_text()).body
        if isinstance(n, ast.FunctionDef) and n.name == "launch_case"
    )
    predicate = next(
        n for n in function.body if isinstance(n, ast.FunctionDef) and n.name == "managed_history"
    )
    calls = [
        n
        for n in function.body
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and isinstance(n.value.func, ast.Name)
        and (
            n.value.func.id == "exit_tui"
            or n.value.func.id == "wait_for"
            and n.value.args
            and isinstance(n.value.args[0], ast.Name)
            and n.value.args[0].id == "managed_history"
        )
    ]
    synchronized = []
    if cold:
        cold_path = Path(__file__).parents[1] / "native/opencode/cold_controller.py"
        cold_tree = ast.parse(cold_path.read_text())
        predicate = next(
            n
            for n in cold_tree.body
            if isinstance(n, ast.FunctionDef) and n.name == "managed_history"
        )
        lifecycle = next(n for n in cold_tree.body if isinstance(n, ast.Try))
        name = "checkpointed" if ordering == "cold-initial" else "current_sync"
        sync_index = next(
            i
            for i, n in enumerate(lifecycle.body)
            if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == name
        )
        barrier, sync = lifecycle.body[sync_index - 1 : sync_index + 1]
        assert "managed_history" in ast.unparse(barrier)
        calls = [barrier, sync, next(n for n in calls if n.value.func.id == "exit_tui")]
        path = cold_path
    if ordering == "early-quit":
        # Prior consumer: receiving/idle alone allowed immediate /exit.
        calls = [n for n in calls if n.value.func.id == "exit_tui"]
    namespace = dict(
        HistoryStore=HistoryStore,
        HistoryConflict=HistoryConflict,
        EventKind=EventKind,
        Role=Role,
        process_alive=process_alive,
        action_endpoints=action_endpoints,
        read_registration=read_registration,
        launcher=ProcessIdentity(os.getpid(), psutil.Process().create_time()),
        owner=RuntimeOwner("", identity),
        target=target,
        sid="ses_owned",
        text=literals[0],
        message=literals[2] if len(literals) > 2 else "unused",
    )
    pending = threading.Event()
    actor_errors = []
    pending_index, release_index, published_index = (threading.Event() for _ in range(3))
    inspecting_sync = [False]
    if ordering == "cold-resumed":
        from git_harness import history

        private_write, scan, writer_context = history._private_write, store._scan, store.writer

        def paused_index(path, *args, **kwargs):
            if path == store.index_path and read_calls and gate["tick"]:
                pending_index.set()
                assert release_index.wait(3), "mock sync did not reach publication boundary"
                result = private_write(path, *args, **kwargs)
                published_index.set()
                return result
            return private_write(path, *args, **kwargs)

        # An unguarded inspection deterministically spans the pending index write.
        def scan_during_publication(*args, **kwargs):
            if threading.current_thread() is actor and inspecting_sync[0]:
                assert pending_index.wait(3)
                release_index.set()
                assert published_index.wait(3)
            return scan(*args, **kwargs)

        # Let the parent finish before the mock acquires the real writer context.
        @contextmanager
        def serialized_sync(*args, **kwargs):
            if threading.current_thread() is actor and inspecting_sync[0]:
                assert pending_index.wait(3)
                release_index.set()
            with writer_context(*args, **kwargs) as writer:
                yield writer

        monkeypatch.setattr(history, "_private_write", paused_index)
        monkeypatch.setattr(store, "_scan", scan_during_publication)
        monkeypatch.setattr(store, "writer", serialized_sync)

    def wait_for(predicate):
        deadline = time.monotonic() + 3
        pending.set()
        while True:
            value = predicate()
            if value:
                return value
            assert not quit_file.exists() and time.monotonic() < deadline
            time.sleep(0.01)

    def exit_tui():
        quit_file.touch()
        pending.set()

    def explicit_sync(arguments, environment, cwd):
        assert arguments[0] == "sync" and cwd == workspace.work
        assert gate["tick"] and read_calls
        inspecting_sync[0] = True
        try:
            # Public sync serializes its saved-state inspection with publication.
            # Native receiving IO has already completed outside this context.
            with store.writer(timeout=3) as writer:
                assert writer.snapshot.events == events
        finally:
            inspecting_sync[0] = False
        synchronized.append(arguments)
        return SimpleNamespace(returncode=0)

    namespace.update(
        wait_for=wait_for,
        exit_tui=exit_tui,
        cli=explicit_sync,
        base=workspace.environment,
        launch=workspace.work,
        original=SimpleNamespace(events=events),
        after=SimpleNamespace(events=events),
    )

    callback_data = []

    def user_view():
        try:
            published = register(target, callback, adapter, 3, select=False)
            callback_data.append(target.path.read_bytes())
            namespace["data"] = published
            if cold:
                namespace["old" if ordering == "cold-initial" else "new"] = replace(
                    callback, owner=RuntimeOwner(published["agent_id"], callback.owner.process)
                )
            gate["ready"] = ordering == "foreign"
            exec(
                compile(ast.Module(body=[predicate, *calls], type_ignores=[]), str(path), "exec"),
                namespace,
            )
        except BaseException as error:
            actor_errors.append(error)
            exit_tui()

    actor = threading.Thread(target=user_view)

    def popen(*args, **kwargs):
        assert args[0] == plan.argv and kwargs["cwd"] == workspace.work
        # Like the real child callback, publication waits until Popen's parent lock is released.
        actor.start()
        return child

    original_wait = child.wait

    def wait(timeout=None):
        if timeout == 1:
            assert pending.wait(3)
            if quit_file.exists():
                return original_wait(timeout=3)
            assert store.snapshot().events == baseline and not read_calls
            gate["ready"] = True
            raise subprocess.TimeoutExpired("controlled SDK observation", timeout)
        if timeout == 5 and (ordering == "parent-history" or cold) and not gate["tick"]:
            gate["tick"] = True
            assert store.snapshot().events == baseline
            raise subprocess.TimeoutExpired("normal five-second parent opportunity", timeout)
        return original_wait(timeout=3)

    monkeypatch.setattr(child, "wait", wait)
    monkeypatch.setattr(launch.subprocess, "Popen", popen)
    try:
        result = launch.interactive(
            target,
            store,
            {"opencode": adapter},
            workspace.environment,
            "opencode",
            3,
            warning=warnings.append,
        )
        if actor.ident is not None:
            actor.join(3)
        assert not actor.is_alive() and child.poll() == 0
        if ordering == "parent-history" or cold:
            assert result == 0 and not actor_errors, (
                result,
                warnings,
                [(type(error).__name__, str(error)) for error in actor_errors],
                len(read_calls),
                gate,
            )
            assert store.snapshot().events == events and read_calls and gate["tick"]
            assert all(request.session.session_id == "ses_owned" for request in read_calls)
            assert len(synchronized) == int(cold)
            assert len(verification_reads) == int(ordering == "cold-resumed")
            assert store.snapshot().events[: len(baseline)] == baseline
            if ordering == "cold-resumed":
                assert pending_index.is_set() and published_index.is_set()
        else:
            assert (
                result == 1 and not store.snapshot().events and not read_calls and not finalizations
            )
            assert target.path.read_bytes() == callback_data[0]
            if ordering == "foreign":
                assert isinstance(actor_errors[0], AssertionError)
            else:
                assert not actor_errors
    finally:
        release_index.set()
        quit_file.touch()
        if actor.ident is not None:
            actor.join(3)
