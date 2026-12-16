"""TUI-owned pipe bridge to Core registration and captured lifecycle cleanup.

The native plugin owns the child's pipes and answers exact challenged requests
from its captured route state. No endpoint, service launch or manual init path
is added. External verification/probing uses the separate witness client.
"""

from __future__ import annotations

import json
import os
import selectors
import stat
import sys
import time
import uuid
from dataclasses import asdict, replace
from pathlib import Path

import psutil

from ...activation import (
    ActivationInvocation,
    ActivationKey,
    ActivationState,
    InvocationResult,
    ResponderIdentity,
    VerifyResult,
    enrollment_from_record,
    namespace,
    runtime_owner,
    uncertain,
)
from ...errors import GitHarnessError
from ...history import HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...processes import ProcessIdentity, stop_workers
from ...session import NativeSession, RuntimeOwner, Target, local_boot, register
from .adapter import Adapter, supported_platform
from .api import Endpoint
from .origin import capture

MAX_FRAME = 65536


def prepare():
    """Resolve once in the native launch cwd with the native startup environment."""
    from ...defaults import DEFAULTS, Environment
    from ...session import resolve_target
    from .launch import REGISTRATION, selected_file

    launch = Path.cwd().resolve()
    environment = Environment.from_environ(os.environ)
    if REGISTRATION in os.environ:
        target = Target(selected_file(os.environ[REGISTRATION]), launch)
    else:
        target = resolve_target(DEFAULTS.target, launch, environment, create=True)
    print(json.dumps({"target": str(target.path), "launch_directory": str(launch)}))
    return 0


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate bridge field")
        result[key] = value
    return result


class Pipe:
    """One bounded request/reply stream with an absolute helper deadline."""

    def __init__(self, incoming=0, outgoing=1, timeout=10):
        self.incoming, self.outgoing = incoming, outgoing
        self.deadline = time.monotonic() + timeout
        self.pending = bytearray()
        for fd in (incoming, outgoing):
            mode = os.fstat(fd).st_mode
            if not (stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode)):
                raise uncertain("OpenCode helper requires owned subprocess pipes")
            os.set_blocking(fd, False)

    def _ready(self, fd, event, deadline):
        remaining = min(deadline, self.deadline) - time.monotonic()
        if remaining <= 0:
            raise uncertain("OpenCode bridge deadline expired")
        with selectors.DefaultSelector() as selector:
            selector.register(fd, event)
            if not selector.select(remaining):
                raise uncertain("OpenCode bridge deadline expired")

    def read(self, timeout=10):
        deadline = time.monotonic() + timeout
        while b"\n" not in self.pending:
            self._ready(self.incoming, selectors.EVENT_READ, deadline)
            chunk = os.read(self.incoming, min(4096, MAX_FRAME + 1 - len(self.pending)))
            if not chunk:
                raise uncertain("OpenCode bridge closed before reply")
            self.pending.extend(chunk)
            if len(self.pending) > MAX_FRAME:
                raise uncertain("OpenCode bridge frame exceeds limit")
        raw, _, rest = self.pending.partition(b"\n")
        self.pending = bytearray(rest)
        try:
            value = json.loads(
                raw,
                object_pairs_hook=_pairs,
                parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
            )
            if not isinstance(value, dict):
                raise ValueError
            return value
        except (ValueError, UnicodeError, RecursionError) as exc:
            raise uncertain("invalid OpenCode bridge frame") from exc

    def write(self, value, timeout=10):
        raw = json.dumps(value, separators=(",", ":"), allow_nan=False).encode() + b"\n"
        if len(raw) > MAX_FRAME:
            raise uncertain("OpenCode bridge frame exceeds limit")
        deadline = time.monotonic() + timeout
        while raw:
            self._ready(self.outgoing, selectors.EVENT_WRITE, deadline)
            raw = raw[os.write(self.outgoing, raw) :]

    def exchange(self, operation, request):
        deadline = time.monotonic() + request.timeout
        self.write({"operation": operation, "request": asdict(request)}, request.timeout)
        return self.read(deadline - time.monotonic())


class RegistrationAdapter(Adapter):
    """Only instantiated by the native-owned helper, never the public registry."""

    capabilities = replace(Adapter.capabilities, activation_ownership=True)

    def __init__(self, pipe, invocation):
        self.pipe, self.invocation = pipe, invocation

    def authorize_activation(self, request):
        if request.invocation != self.invocation:
            return InvocationResult()
        reply = self.pipe.exchange("authorize", request)
        return InvocationResult(
            request.invocation, reply.get("challenge", ""), reply.get("verified") is True
        )

    def _enrollment(self, operation, request):
        reply = self.pipe.exchange(operation, request)
        try:
            return VerifyResult(
                ActivationState(reply["state"]),
                enrollment_from_record(reply["enrollment"]),
                reply["challenge"],
            )
        except (KeyError, TypeError, ValueError):
            return VerifyResult()

    def enroll_activation(self, request):
        return self._enrollment("enroll", request)

    def verify_activation(self, request):
        return self._enrollment("verify", request)


def run(pipe):
    start = pipe.read()
    context = start["context"]
    # The running native process is the direct parent of this owned helper.
    parent = psutil.Process().parent()
    if (
        parent is None
        or parent.pid != context["pid"]
        or Path(parent.exe()).name != "opencode"
        or not supported_platform()
    ):
        raise uncertain("OpenCode helper has no matching native parent")
    process = ProcessIdentity(parent.pid, parent.create_time())
    target = Target(Path(context["target"]).resolve(), Path(context["launch_directory"]).resolve())
    if (
        str(target.path) != context["target"]
        or str(target.launch_directory) != context["launch_directory"]
    ):
        raise uncertain("OpenCode bridge target must be canonical")
    key = ActivationKey(
        str(target.path),
        str(target.launch_directory),
        "opencode",
        context["session_id"],
        local_boot(),
        namespace(),
        process,
        context["token"],
    )
    backend = psutil.Process(context["backend_pid"])
    if Path(backend.exe()).name != "opencode" or backend.uids().real != os.getuid():
        raise uncertain("OpenCode backend process is unverified")
    Endpoint(context["url"])
    backend_identity = ProcessIdentity(backend.pid, backend.create_time())
    metadata = {
        "version": 1,
        "setup": context["setup"],
        "endpoint": context["endpoint"],
        "backend": asdict(backend_identity),
        "url": context["url"],
    }
    selected_origin = capture(backend_identity, context["url"])
    if selected_origin is not None:
        metadata.update(version=2, origin=selected_origin)
    identity = json.dumps(
        metadata,
        sort_keys=True,
        separators=(",", ":"),
    )
    invocation = ActivationInvocation(
        key, ResponderIdentity(process, key.boot, key.namespace, identity), uuid.uuid4().hex
    )
    from .. import HARNESSES

    adapter = RegistrationAdapter(pipe, invocation)
    adapters = {**HARNESSES, adapter.name: adapter}
    if start["operation"] == "init":
        native = NativeSession(
            "opencode",
            key.session_id,
            target.launch_directory,
            endpoints={"url": context["url"]},
            owner=RuntimeOwner("", process, "native-pending"),
            invocation=invocation,
        )
        receipt = register(target, native, adapter, 5, adapters=adapters, return_receipt=True)
        pipe.write({"operation": "result", "receipt": asdict(receipt)})
    elif start["operation"] == "cleanup":
        enrolled = enrollment_from_record(start["enrollment"])
        if enrolled.owner.key != key or enrolled.responder != invocation.responder:
            raise uncertain("OpenCode cleanup differs from captured activation")
        try:
            synchronize(
                HistoryStore(target),
                adapters,
                dict(os.environ),
                SyncRequest(
                    2,
                    enable=False,
                    expected_owner=runtime_owner(enrolled),
                    expected_source=SourceIdentity(key.harness, key.session_id),
                    require_owner=True,
                    expected_enrollment=enrolled,
                ),
            )
        except (GitHarnessError, OSError):
            print(
                "git-harness: shutdown sync failed; trigger cleanup will still run", file=sys.stderr
            )
        finally:
            removed = stop_workers(target, 5, expected_enrollment=enrolled, adapters=adapters)
        pipe.write({"operation": "result", "removed": removed})
    else:
        raise uncertain("unsupported OpenCode bridge operation")


def main(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    if arguments == ["prepare"]:
        return prepare()
    if arguments:
        print("git-harness: OpenCode helper arguments are invalid", file=sys.stderr)
        return 4
    pipe = Pipe()
    try:
        run(pipe)
    except Exception as exc:
        pipe.write({"operation": "error", "reason": str(exc)})
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
