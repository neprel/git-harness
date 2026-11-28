"""Owned read-only Unix witness and backend/view separation; no native client."""

import json
import os
import socket
import tempfile
import threading
import uuid
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil

from git_harness.activation import (
    ActivationKey,
    ActivationState,
    BoundOwner,
    Enrollment,
    EnrollmentRequest,
    ResponderIdentity,
    namespace,
)
from git_harness.harnesses.base import Activity, ProbeRequest
from git_harness.harnesses.opencode import witness as service
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, local_boot


@contextmanager
def native_witness(workspace, monkeypatch):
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
                    connection.settimeout(1)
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
        if not hasattr(socket, "SO_PEERCRED"):
            # Only the Linux native run proves kernel PID; this portable branch
            # models that result while exercising actual Unix transport/framing.
            monkeypatch.setattr(
                service, "peer_identity", lambda connection: (os.getpid(), os.getuid())
            )
        try:
            yield enrollment, state
        finally:
            stop.set()
            listener.close()
            thread.join(timeout=2)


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
        assert service.WitnessAdapter().probe(request).available is False
        monkeypatch.setattr(service, "process_alive", lambda identity: None)
        assert service.WitnessAdapter().probe(request).available is None
        legacy = replace(
            enrolled, responder=replace(enrolled.responder, identity="old-private-reference")
        )
        assert (
            service.verify(EnrollmentRequest(legacy, "fresh", 1)).state == ActivationState.UNKNOWN
        )
