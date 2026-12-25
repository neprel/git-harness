"""Native plugin registration and captured cleanup through ordinary local identity."""

import json
import os
import selectors
import stat
import sys
import time
from contextlib import suppress
from dataclasses import asdict, replace
from pathlib import Path

import psutil

from ...defaults import Environment
from ...diagnostics import run_with_diagnostics, warning_scope
from ...errors import GitHarnessError
from ...local_state import owner as captured_owner
from ...processes import ProcessIdentity, process_entry, stop_workers
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    process_alive,
    read_registration,
    register,
    registered_owner,
    same_registration,
)
from . import origin, read_context
from .api import Endpoint
from .history import native_id
from .witness import current

MAX_FRAME = 65536


def prepare():
    """Resolve once in the native launch cwd with the native startup environment."""
    from ...defaults import DEFAULTS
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
                raise ValueError("OpenCode helper requires owned subprocess pipes")
            os.set_blocking(fd, False)

    def _ready(self, fd, event, deadline):
        remaining = min(deadline, self.deadline) - time.monotonic()
        if remaining <= 0:
            raise ValueError("OpenCode bridge deadline expired")
        with selectors.DefaultSelector() as selector:
            selector.register(fd, event)
            if not selector.select(remaining):
                raise ValueError("OpenCode bridge deadline expired")

    def read(self, timeout=10):
        deadline = time.monotonic() + timeout
        while b"\n" not in self.pending:
            self._ready(self.incoming, selectors.EVENT_READ, deadline)
            chunk = os.read(self.incoming, min(4096, MAX_FRAME + 1 - len(self.pending)))
            if not chunk:
                raise ValueError("OpenCode bridge closed before reply")
            self.pending.extend(chunk)
            if len(self.pending) > MAX_FRAME:
                raise ValueError("OpenCode bridge frame exceeds limit")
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
            raise ValueError("invalid OpenCode bridge frame") from exc

    def write(self, value, timeout=10):
        raw = json.dumps(value, separators=(",", ":"), allow_nan=False).encode() + b"\n"
        if len(raw) > MAX_FRAME:
            raise ValueError("OpenCode bridge frame exceeds limit")
        deadline = time.monotonic() + timeout
        while raw:
            self._ready(self.outgoing, selectors.EVENT_WRITE, deadline)
            raw = raw[os.write(self.outgoing, raw) :]


def _target(context):
    target = Target(Path(context["target"]), Path(context["launch_directory"]))
    if any(
        not value.is_absolute() or value.resolve() != value
        for value in (target.path, target.launch_directory)
    ):
        raise ValueError("OpenCode target or launch directory is invalid")
    return target


def _native(context, target):
    parent = psutil.Process(os.getppid())
    process = ProcessIdentity(parent.pid, parent.create_time())
    process_entry(parent)
    if (
        parent.pid != context["pid"]
        or parent.uids().real != os.getuid()
        or Path(parent.cwd()).resolve() != target.launch_directory
    ):
        raise ValueError("OpenCode native parent changed")
    backend = psutil.Process(context["backend_pid"])
    identity = ProcessIdentity(backend.pid, backend.create_time())
    process_entry(backend)
    if backend.uids().real != os.getuid() or process_alive(identity) is not True:
        raise ValueError("OpenCode native backend changed")
    Endpoint(context["url"])
    # Capture the actual backend profile; credentials are never serialized.
    selected = origin.capture(identity, context["url"])
    runtime = {
        "version": 1,
        "target": str(target.path),
        "session_id": native_id(context["session_id"]),
        "launch_directory": str(target.launch_directory),
        "view": context["endpoint"],
        "backend": asdict(identity),
        "url": context["url"],
    }
    if selected is not None:
        runtime["origin"] = selected
    native = NativeSession(
        "opencode",
        native_id(context["session_id"]),
        target.launch_directory,
        endpoints={"url": context["url"], "socket": context["endpoint"]},
        owner=RuntimeOwner("", process),
        runtime_context=json.dumps(runtime, separators=(",", ":")),
    )
    if selected is not None:
        from ...history import HistoryStore, SourceIdentity

        snapshot = HistoryStore(target).snapshot()
        entry = (
            snapshot.sessions.get(SourceIdentity("opencode", native.session_id).key)
            if snapshot
            else None
        )
        saved = entry.history_context if entry is not None else None
        if saved is not None:
            captured = read_context.parse(saved, native.session_id)
            if (
                captured.origin != selected
                or captured.launch_directory != target.launch_directory
                or (captured.instance is not None and captured.instance != identity)
            ):
                raise ValueError("OpenCode selected root differs from checkpoint context")
        native = replace(
            native,
            history_context=saved
            or read_context.encode(selected, target.launch_directory, backend=identity),
        )
    from ...tmux import TmuxTransport

    return replace(
        native,
        endpoints={
            **native.endpoints,
            **TmuxTransport().discover_current(native, parent.environ(), 5),
        },
    )


def run(pipe):
    start = pipe.read()
    context = start["context"]
    target = _target(context)
    from .. import HARNESSES

    def operation():
        if start["operation"] == "init":
            native = _native(context, target)
            row = current(native, 5, target=target.path)
            if row["state"] != "root" or row["session_id"] != native.session_id:
                raise ValueError("OpenCode selected root changed before registration")
            committed = register(
                target,
                native,
                HARNESSES["opencode"],
                5,
                adapters=HARNESSES,
                return_receipt=True,
                retired_owner=captured_owner(start["retired_owner"])
                if start.get("retired_owner") is not None
                else None,
            )
            data = committed.descriptor
            row = current(native, 5, target=target.path)
            observed = read_registration(target)
            owner, alive = registered_owner(target, observed)
            if (
                alive is not True
                or owner is None
                or owner != committed.owner
                or not same_registration(observed, data)
                or owner.process != native.owner.process
                or row["state"] != "root"
                or row["session_id"] != native.session_id
            ):
                raise ValueError("OpenCode selected root changed during registration")
            pipe.write(
                {"operation": "result", "receipt": {"descriptor": data, "owner": asdict(owner)}}
            )
        elif start["operation"] == "cleanup":
            receipt = start["receipt"]
            owner = captured_owner(receipt["owner"])
            sid = native_id(context["session_id"])
            data = read_registration(target)
            if (
                data["agent_id"] != owner.agent_id
                or data["harness"] != "opencode"
                or data["opencode"]["session_id"] != sid
                or registered_owner(target, data)[0] != owner
            ):
                raise ValueError("OpenCode cleanup belongs to an older session label")
            alive = process_alive(owner.process)
            if alive is None:
                raise ValueError("OpenCode original process is unknown")
            if alive:
                native = _native(context, target)
                row = current(native, 5, target=target.path)
                if row["state"] == "unknown":
                    raise ValueError("OpenCode current root is unknown")
                if row["state"] == "root" and row["session_id"] == sid:
                    # Same-SID reload must retain the current workers.
                    pipe.write({"operation": "result", "removed": []})
                    return 0
            removed = stop_workers(
                target, 5, expected_owner=owner, session_id=sid, adapters=HARNESSES
            )
            pipe.write({"operation": "result", "removed": removed})
        else:
            raise ValueError("unsupported OpenCode bridge operation")
        return 0

    return run_with_diagnostics(target, operation)


@warning_scope(new=True)
def main(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    if arguments == ["prepare"]:
        return prepare()
    if arguments:
        print("git-harness: OpenCode helper arguments are invalid", file=sys.stderr)
        return 4
    pipe = Pipe()
    try:
        return run(pipe)
    except Exception as exc:
        with suppress(OSError, GitHarnessError):
            pipe.write({"operation": "error", "reason": str(exc)})
        # A closed bridge cannot receive an error; never repeat its action.
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
