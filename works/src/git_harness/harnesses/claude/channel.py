"""Private same-native-child ingress client; no transport acknowledgement is admission."""

import http.client
import os
import re
import socket
import threading
from contextlib import contextmanager, suppress
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlsplit

import psutil

from ...activation import Budget
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...session import Target, native_session, read_registration, registered_owner
from ..base import Activity, ProbeResult
from . import channel_binding, metadata, read_context, storage, supervisor
from .channel_wire import LIMIT
from .history import _dump, _json

_process = psutil.Process
ERRORS = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    RuntimeError,
    psutil.Error,
    GitHarnessError,
    metadata.MetadataUnknown,
    supervisor.OwnedUnknown,
    http.client.HTTPException,
)


@contextmanager
def connection_deadline(connection, timeout):
    """Bound total HTTP IO, including a peer that drips headers or body bytes."""

    def interrupt():
        with suppress(OSError):
            connection.shutdown(socket.SHUT_RDWR)

    timer = threading.Timer(timeout, interrupt)
    timer.start()
    try:
        yield
    finally:
        timer.cancel()
        timer.join()


def endpoint(url):
    if not isinstance(url, str):
        raise ValueError("Claude channel endpoint is absent")
    parts = urlsplit(url)
    match = re.fullmatch(
        r"/claude-channel/v1/([1-9][0-9]*)/([0-9a-f.pex+-]+)/([0-9a-f]{32})", parts.path
    )
    if (
        parts.scheme != "http"
        or parts.hostname != "127.0.0.1"
        or not parts.port
        or parts.username is not None
        or parts.password is not None
        or parts.query
        or parts.fragment
        or match is None
        or parts.netloc != f"127.0.0.1:{parts.port}"
    ):
        raise ValueError("Claude channel endpoint is not a private child URL")
    created = float.fromhex(match[2])
    if created <= 0:
        raise ValueError("Claude channel child birth is invalid")
    return parts, int(match[1]), created


def verify(native, timeout):
    """Recheck actual native publication, child process and selected Core owner."""
    from .managed import _owned, scope

    budget = Budget(timeout)
    parts, pid, birth = endpoint(native.endpoints.get("url"))
    owner = native.owner
    if native.harness != "claude" or owner is None or not supervisor.supported_platform():
        raise supervisor.OwnedUnknown("Claude channel owner is unverified")
    home = read_context.home(native)
    if owner.runtime_id.startswith(channel_binding.PREFIX):
        value = _json(owner.runtime_id[len(channel_binding.PREFIX) :])
        if (
            not isinstance(value, dict)
            or set(value) != {"target", "cwd", "home", "sid", "parent", "boot"}
            or value["cwd"] != str(native.launch_directory)
            or value["home"] != str(home)
            or value["sid"] != native.session_id
            or value["parent"] != asdict(owner.process)
        ):
            raise supervisor.OwnedUnknown("Claude direct channel scope differs")
        from ...session import local_boot

        if value["boot"] != local_boot():
            raise supervisor.OwnedUnknown("Claude direct channel boot differs")
        target = Target(read_context._path(value["target"]), native.launch_directory)
    else:
        value = scope(native)
        _owned(native, value)
        target = Target(value["target"], native.launch_directory)
    parent = _process(owner.process.pid)
    child = _process(pid)
    if (
        parent.create_time() != owner.process.created_at
        or parent.uids().real != os.geteuid()
        or Path(parent.cwd()).resolve() != native.launch_directory
        or storage.native_home(parent.environ()) != home
        or not channel_binding.opted_in(parent.cmdline())
        or child.create_time() != birth
        or child.ppid() != owner.process.pid
        or child.uids().real != os.geteuid()
    ):
        raise supervisor.OwnedUnknown("Claude channel process scope changed")
    state = metadata.observe(
        home, owner.process.pid, native.session_id, native.launch_directory, budget.remaining()
    )
    data = read_registration(target)
    actual, alive = registered_owner(target, data)
    if alive is not True or actual != owner or native_session(target, data, actual) != native:
        raise supervisor.OwnedUnknown("Claude channel registration changed")
    budget.remaining()
    return parts, state, target


def exchange(native, operation, timeout, message=None):
    """Connect errors precede request bytes; later errors are uncertain for send."""
    budget = Budget(timeout)
    parts, state, target = verify(native, budget.remaining())
    body = {
        "owner": asdict(native.owner),
        "session_id": native.session_id,
        "target": str(target.path),
    }
    if message is not None:
        body["message"] = message
    raw = _dump(body).encode()
    if len(raw) > LIMIT:
        return "unavailable"
    client = http.client.HTTPConnection("127.0.0.1", parts.port, timeout=budget.remaining())
    attempted = False
    try:
        client.connect()
        # Recheck after connect, before sending the request that can trigger a write.
        verify(native, budget.remaining())
        client.sock.settimeout(budget.remaining())
        attempted = True
        with connection_deadline(client.sock, budget.remaining()):
            client.request(
                "POST",
                parts.path + "/" + operation,
                body=raw,
                headers={"Content-Type": "application/json", "Connection": "close"},
            )
            client.sock.settimeout(budget.remaining())
            response = client.getresponse()
            value = _json(response.read(4097))
        if (
            response.status != 200
            or not isinstance(value, dict)
            or set(value) != {"status"}
            or value["status"] not in {"idle", "busy", "unavailable", "uncertain"}
        ):
            raise ValueError("Claude child response is invalid")
        return value["status"]
    except ERRORS:
        return "uncertain" if attempted and operation == "send" else "unavailable"
    finally:
        client.close()


def probe(request):
    if "url" not in request.session.endpoints or request.expected_input is not None:
        return None
    try:
        budget = Budget(request.timeout)
        _, _, target = verify(request.session, budget.remaining())
        if request.registration_path is not None and request.registration_path != target.path:
            return None
        status = exchange(request.session, "probe", budget.remaining())
        if status in {"idle", "busy"}:
            return ProbeResult(
                True, Activity(status), "Claude Channels child is current; admission unverified"
            )
    except ERRORS:
        pass
    return None


def send(request):
    unavailable = DeliveryResult(
        DeliveryStatus.UNAVAILABLE, "Claude channel made no native write", "native"
    )
    if request.session.owner != request.expected_owner:
        return unavailable
    try:
        result = exchange(request.session, "send", request.timeout, request.message)
    except ERRORS:
        return unavailable
    if result == "unavailable":
        return unavailable
    # An unexpected idle/busy response cannot certify that no write occurred.
    return DeliveryResult(
        DeliveryStatus.UNCERTAIN, "Claude channel write is not native admission", "native"
    )
