"""Owned read-only Unix witness and backend/view separation; no native client."""

import json
import os
import socket
import sys
import tempfile
import threading
import uuid
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import activation
from git_harness.activation import (
    ActivationKey,
    ActivationState,
    BoundOwner,
    Enrollment,
    EnrollmentRequest,
    ResponderIdentity,
    namespace,
)
from git_harness.harnesses.base import Activity, ProbeRequest, SendRequest
from git_harness.harnesses.opencode import witness as service
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, local_boot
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
        key = ActivationKey(
            str(workspace.work / "agent.json"),
            str(workspace.work),
            "opencode",
            "ses_owned",
            local_boot(),
            namespace(),
            identity,
            uuid.uuid4().hex,
        )
        metadata = json.dumps(
            {
                "version": 1,
                "setup": "unit-setup",
                "endpoint": str(path),
                "backend": asdict(identity),
                "url": "http://127.0.0.1:12345",
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        enrollment = Enrollment(
            str(uuid.uuid4()),
            BoundOwner(key, "owned-otter-a111", "runtime-A"),
            ResponderIdentity(identity, key.boot, key.namespace, metadata),
        )
        state = {"value": "current", "wrong_challenge": False}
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
                        known = request["enrollment"] == asdict(enrollment)
                        response = {
                            "challenge": "old"
                            if state["wrong_challenge"]
                            else request["challenge"],
                            "enrollment": request["enrollment"],
                            "state": state["value"] if known else "unknown",
                        }
                        connection.sendall(
                            json.dumps(response, separators=(",", ":")).encode() + b"\n"
                        )
                    except (OSError, ValueError):
                        pass

        thread = threading.Thread(target=serve)
        thread.start()
        try:
            yield enrollment, state
        finally:
            stop.set()
            listener.close()
            thread.join()


def test_exact_external_verification_and_endpoint_loss(workspace, monkeypatch):
    with native_witness(workspace, monkeypatch) as (enrolled, state):
        request = EnrollmentRequest(enrolled, uuid.uuid4().hex, 1)
        assert service.verify(request).state == ActivationState.CURRENT
        state["value"] = "revoked"
        assert service.verify(request).state == ActivationState.REVOKED
        state["value"] = "unknown"
        assert service.verify(request).state == ActivationState.UNKNOWN
        state["value"] = "current"
        state["wrong_challenge"] = True
        assert service.verify(request).state == ActivationState.UNKNOWN
    assert service.verify(request).state == ActivationState.UNKNOWN


def test_view_and_backend_activity_remain_separate(workspace, monkeypatch):
    with native_witness(workspace, monkeypatch) as (enrolled, state):
        calls = []
        active = [False]
        process = SimpleNamespace(
            create_time=lambda: enrolled.owner.key.process.created_at,
            uids=lambda: SimpleNamespace(real=os.getuid()),
            environ=lambda: {"OPENCODE_PASSWORD": "backend-only"},
            cmdline=lambda: ["opencode", "serve", "--stdio"],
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
        native = NativeSession(
            "opencode", enrolled.owner.key.session_id, workspace.work, enrollment=enrolled
        )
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
            adapter.probe(replace(request, session=replace(native, enrollment=None))).available
            is None
        )
        assert not adapter.authorize_activation(None).verified
        assert adapter.enroll_activation(None).state == ActivationState.UNKNOWN


def test_dead_or_unknown_backend_does_not_read_caller_auth(workspace, monkeypatch):
    with native_witness(workspace, monkeypatch) as (enrolled, state):
        request = ProbeRequest(
            NativeSession(
                "opencode", enrolled.owner.key.session_id, workspace.work, enrollment=enrolled
            ),
            1,
        )
        monkeypatch.setattr(service, "process_alive", lambda identity: False)
        assert service.WitnessAdapter().probe(request).available is None
        monkeypatch.setattr(service, "process_alive", lambda identity: None)
        assert service.WitnessAdapter().probe(request).available is None
        legacy = replace(
            enrolled, responder=replace(enrolled.responder, identity="old-private-reference")
        )
        assert (
            service.verify(EnrollmentRequest(legacy, "fresh", 1)).state == ActivationState.UNKNOWN
        )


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
        key = replace(enrolled.owner.key, process=identity)
        enrolled = replace(
            enrolled,
            owner=replace(enrolled.owner, key=key),
            responder=replace(enrolled.responder, process=identity),
        )
        backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
        calls = []

        class Client:
            def busy(self, sid, cwd, timeout):
                assert sid == key.session_id and cwd == workspace.work and timeout > 0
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

        # An unavailable live/unknown view cannot be inferred revoked.
        def unavailable(request):
            calls.append("view")
            return service.VerifyResult()

        original_verify = service.verify
        monkeypatch.setattr(service, "verify", unavailable)
        request = ProbeRequest(
            NativeSession("opencode", key.session_id, workspace.work, enrollment=enrolled), 1
        )
        result = service.WitnessAdapter().probe(request)
        assert result.available is (True if busy else False if view in {"dead", "reused"} else None)
        assert calls == (
            ["activity", "view"] if not busy and view in {"unknown", "live"} else ["activity"]
        )
        assert (
            original_verify(EnrollmentRequest(enrolled, "fresh", 1)).state
            == ActivationState.UNKNOWN
        )


@pytest.mark.parametrize("change", ["backend-exited", "deadline", "ready"])
def test_dead_view_still_requires_live_backend_and_remaining_deadline(
    workspace, processes, monkeypatch, change
):
    from git_harness import activation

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
        key = replace(enrolled.owner.key, process=identities[0])
        metadata = json.loads(enrolled.responder.identity)
        metadata["backend"] = asdict(identities[1])
        enrolled = replace(
            enrolled,
            owner=replace(enrolled.owner, key=key),
            responder=replace(
                enrolled.responder, process=identities[0], identity=json.dumps(metadata)
            ),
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
        request = ProbeRequest(
            NativeSession("opencode", key.session_id, workspace.work, enrollment=enrolled),
            0.01 if change == "deadline" else 1,
        )
        result = service.WitnessAdapter().probe(request)
        assert len(calls) == 1 and calls[0][:2] == (key.session_id, workspace.work)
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
def test_send_has_one_real_boundary_attempt_and_fresh_post_view(workspace, monkeypatch, after):
    from git_harness.delivery import DeliveryResult, DeliveryStatus
    from git_harness.harnesses.opencode import send as operation
    from git_harness.harnesses.opencode.adapter import Adapter
    from git_harness.session import RuntimeOwner

    with native_witness(workspace, monkeypatch) as (enrolled, state):
        attempts = []
        process = SimpleNamespace(
            create_time=lambda: enrolled.owner.key.process.created_at,
            uids=lambda: SimpleNamespace(real=os.getuid()),
            environ=lambda: {"OPENCODE_PASSWORD": "backend-only"},
            cmdline=lambda: ["opencode", "serve", "--stdio"],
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
                    Path(json.loads(enrolled.responder.identity)["endpoint"]).unlink()
                return DeliveryResult(
                    DeliveryStatus.UNCERTAIN
                    if after == "ambiguous-receipt"
                    else DeliveryStatus.ACCEPTED,
                    "native result",
                    "native",
                )

        monkeypatch.setattr(service, "Client", Client)
        owner = RuntimeOwner(
            enrolled.owner.agent_id, enrolled.owner.key.process, enrolled.owner.runtime_id
        )
        native = NativeSession(
            "opencode",
            enrolled.owner.key.session_id,
            workspace.work,
            owner=owner,
            enrollment=enrolled,
        )
        text = "Unicode 世界\nquotes ' and $(data)\n"
        result = Adapter().send(SendRequest(native, text, 1, owner))
        assert result.status == (
            DeliveryStatus.ACCEPTED if after == "current" else DeliveryStatus.UNCERTAIN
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
    from git_harness.session import RuntimeOwner

    with native_witness(workspace, monkeypatch) as (enrolled, state):
        attempts = []
        client = SimpleNamespace(queue=lambda *args: attempts.append(args))
        monkeypatch.setattr(
            operation, "native_client", lambda captured: (client, captured.owner.key.process)
        )
        owner = RuntimeOwner(
            enrolled.owner.agent_id, enrolled.owner.key.process, enrolled.owner.runtime_id
        )
        native = NativeSession(
            "opencode",
            enrolled.owner.key.session_id,
            workspace.work,
            owner=owner,
            enrollment=enrolled,
        )
        if change == "owner":
            native = replace(native, owner=replace(owner, runtime_id="another"))
        elif change == "matching-foreign-owner":
            owner = replace(owner, runtime_id="another")
            native = replace(native, owner=owner)
        elif change == "session":
            native = replace(native, session_id="ses_another")
        elif change == "launch":
            native = replace(native, launch_directory=workspace.work.parent)
        elif change == "binding":
            native = replace(native, enrollment=None)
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
