"""Installed Pi's bounded native-owned pipe to Core and original-receipt cleanup."""

import json
import os
import selectors
import socket
import stat
import sys
from contextlib import suppress
from dataclasses import asdict, replace

import psutil

from ...activation import Budget
from ...defaults import DEFAULTS, Environment
from ...errors import GitHarnessError
from ...history import HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...processes import ProcessIdentity, stop_workers
from ...session import NativeSession, RuntimeOwner, Target, local_boot, register, resolve_target
from . import activity, native, protocol, read_context, storage
from .history import _load


def selected_file(value):
    path = read_context.path(value)
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("Pi Core target is not a regular file destination")
    return path


def target_for(context, environment):
    launch = read_context.path(context["launch_directory"])
    if native.REGISTRATION in environment:
        return Target(selected_file(environment[native.REGISTRATION]), launch)
    target = resolve_target(
        DEFAULTS.target, launch, Environment.from_environ(environment), create=True
    )
    if target.launch_directory != launch:
        raise ValueError("Pi Core target launch directory differs")
    return target


def captured_origin(target, session, budget):
    """Preserve this exact target's existing import receipt, never another SID."""
    store = HistoryStore(target, Environment.from_environ(os.environ))
    pin = store.pin()
    snapshot, pending = store.snapshot(), store._pending()
    entry = (
        snapshot.sessions.get(SourceIdentity("pi", session.session_id).key) if snapshot else None
    )
    candidate = pending.get("candidate") if pending else None
    contexts = set()
    if entry is not None and entry.history_context is not None:
        contexts.add(entry.history_context)
    if (
        candidate is not None
        and candidate["source"]
        == {
            "harness": "pi",
            "session_id": session.session_id,
        }
        and candidate.get("history_context") is not None
    ):
        contexts.add(candidate["history_context"])
    if len(contexts) > 1:
        raise ValueError("Pi selected import/checkpoint origins disagree")
    if contexts:
        captured = replace(session, history_context=contexts.pop())
        if activity.origin(captured) != activity.origin(session):
            raise ValueError("Pi native SDK origin differs from selected captured history")
        if "import" in read_context.decode(captured):
            raw = native.raw_file(captured.history_path, 256 * 1024**2)
            storage.prefix(captured, raw)
        session = captured
    store.check_pin(pin)
    budget.remaining()
    return session


def registration(context, endpoint, target, identity, budget, adapters):
    path = read_context.path(endpoint)
    captured = protocol._endpoint(path)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(path))
        if protocol.peer_identity(connection) != (identity.pid, os.geteuid()):
            raise ValueError("Pi startup endpoint has another native peer")
    if protocol._endpoint(path) != captured:
        raise ValueError("Pi startup endpoint changed")
    session = NativeSession(
        "pi",
        context["session_id"],
        target.launch_directory,
        {"socket": str(path)},
        history_path=read_context.path(context["session_file"]),
        owner=RuntimeOwner("", identity, "pi:" + context["session_id"]),
    )
    session = replace(
        session,
        history_context=read_context.encode(
            session,
            agent_dir=context["agent_directory"],
            session_file=context["session_file"],
            session_dir=context["session_directory"],
            client_version=context["client_version"],
        ),
    )
    session = replace(
        session, history_context=read_context.with_backend(session, identity, local_boot())
    )
    session = captured_origin(target, session, budget)
    committed = register(
        target,
        session,
        adapters["pi"],
        budget.remaining(),
        adapters=adapters,
        return_receipt=True,
    )
    if committed.enrollment is not None:
        raise ValueError("Pi optional activation enrollment has not been verified")
    owner = replace(session.owner, agent_id=committed.descriptor["agent_id"])
    return {
        "version": 1,
        "target": str(target.path),
        "session_id": session.session_id,
        "owner": asdict(owner),
        "context": context,
    }


def original_receipt(value, identity, environment):
    if (
        not isinstance(value, dict)
        or set(value)
        != {
            "version",
            "target",
            "session_id",
            "owner",
            "context",
        }
        or type(value["version"]) is not int
        or value["version"] != 1
    ):
        raise ValueError("Pi original receipt fields differ")
    context = native.validate_context(value["context"])
    target = target_for(context, environment)
    if str(target.path) != value["target"] or context["session_id"] != value["session_id"]:
        raise ValueError("Pi original receipt target/session differs")
    record = value["owner"]
    if not isinstance(record, dict) or set(record) != {"agent_id", "process", "runtime_id"}:
        raise ValueError("Pi original receipt owner differs")
    process = record["process"]
    if not isinstance(process, dict) or set(process) != {"pid", "created_at"}:
        raise ValueError("Pi original receipt process differs")
    if type(process["pid"]) is not int or type(process["created_at"]) not in {int, float}:
        raise ValueError("Pi original receipt process must be explicit")
    captured = ProcessIdentity(process["pid"], process["created_at"])
    if captured != identity or record["runtime_id"] != "pi:" + value["session_id"]:
        raise ValueError("Pi original receipt native instance differs")
    if not isinstance(record["agent_id"], str) or not record["agent_id"]:
        raise ValueError("Pi original receipt label is missing")
    return (
        target,
        value["session_id"],
        RuntimeOwner(record["agent_id"], captured, record["runtime_id"]),
    )


def finalize(receipt, identity, environment, budget, adapters):
    target, sid, owner = original_receipt(receipt, identity, environment)
    clean = True
    try:
        synchronize(
            HistoryStore(target, Environment.from_environ(environment)),
            adapters,
            environment,
            SyncRequest(
                min(2, budget.remaining()),
                enable=False,
                require_owner=True,
                expected_owner=owner,
                expected_source=SourceIdentity("pi", sid),
            ),
        )
    except (OSError, ValueError, GitHarnessError):
        clean = False
        print("git-harness: Pi original-owner final sync failed", file=sys.stderr)
    finally:
        try:
            stop_workers(
                target,
                budget.remaining(),
                agent_id=owner.agent_id,
                session_id=sid,
                expected_owner=owner,
                adapters=adapters,
            )
        except (OSError, ValueError, GitHarnessError):
            clean = False
            print("git-harness: Pi original-owner worker stop failed", file=sys.stderr)
    return {"clean": clean}


def handle(mode, value, budget, adapters):
    fields = {
        "prepare": {"extension", "native"},
        "register": {"extension", "native", "socket", "target"},
        "finalize": {"extension", "native", "receipt"},
    }
    if mode not in fields or not isinstance(value, dict) or set(value) != fields[mode]:
        raise ValueError("Pi installed helper operation differs")
    # Cleanup verifies the captured original context. A replacement SDK view is
    # never used to adopt its newer owner or to bypass Core's original-owner CAS.
    context = value["receipt"]["context"] if mode == "finalize" else value["native"]
    identity, environment = native.verify(context, value["extension"])
    target = target_for(context, environment)
    if mode == "prepare":
        return {"target": str(target.path), "launch_directory": str(target.launch_directory)}
    if mode == "register":
        if value["target"] != str(target.path) or context["closing"]:
            raise ValueError("Pi native registration target/state changed")
        return registration(context, value["socket"], target, identity, budget, adapters)
    return finalize(value["receipt"], identity, environment, budget, adapters)


def read_pipe(budget, incoming=0, outgoing=1):
    for fd in (incoming, outgoing):
        node = os.fstat(fd)
        if not (stat.S_ISFIFO(node.st_mode) or stat.S_ISSOCK(node.st_mode)):
            raise ValueError("Pi helper requires native-owned subprocess pipes")
    pending = bytearray()
    os.set_blocking(incoming, False)
    with selectors.DefaultSelector() as selector:
        selector.register(incoming, selectors.EVENT_READ)
        while True:
            if not selector.select(budget.remaining()):
                raise ValueError("Pi installed helper input deadline expired")
            chunk = os.read(incoming, min(4096, protocol.MAX_FRAME + 1 - len(pending)))
            if not chunk:
                break
            pending.extend(chunk)
            if len(pending) > protocol.MAX_FRAME:
                raise ValueError("Pi installed helper input exceeds limit")
    if pending[-1:] != b"\n" or b"\n" in pending[:-1]:
        raise ValueError("Pi installed helper requires one complete frame")
    return _load(bytes(pending[:-1]))


def _error_diagnostic(error, arguments):
    """Fixed private codes from the caught exception only; no I/O or payloads."""
    operation = 0
    if (
        isinstance(arguments, (list, tuple))
        and len(arguments) == 1
        and isinstance(arguments[0], str)
    ):
        operation = {"prepare": 1, "register": 2, "finalize": 3}.get(arguments[0], 0)
    kinds = (
        PermissionError,
        FileNotFoundError,
        ProcessLookupError,
        TimeoutError,
        psutil.AccessDenied,
        psutil.NoSuchProcess,
        psutil.Error,
        GitHarnessError,
        ValueError,
        TypeError,
        KeyError,
        OSError,
        RuntimeError,
    )
    kind = next((index for index, cls in enumerate(kinds, 1) if isinstance(error, cls)), 0)
    modules = (
        "harnesses/pi/registration.py",
        "harnesses/pi/native.py",
        "harnesses/pi/read_context.py",
        "harnesses/pi/activity.py",
        "harnesses/pi/storage.py",
        "harnesses/pi/protocol.py",
        "harnesses/pi/history.py",
        "activation.py",
        "session.py",
        "history.py",
        "processes.py",
    )
    points = []
    frame = error.__traceback__
    for _ in range(32):
        if frame is None:
            break
        filename = frame.tb_frame.f_code.co_filename.replace("\\", "/")
        site = next(
            (
                index
                for index, name in enumerate(modules, 1)
                if filename.endswith("/git_harness/" + name)
            ),
            0,
        )
        if site and 0 < frame.tb_lineno <= 999999:
            points.append((site, frame.tb_lineno))
        frame = frame.tb_next
    if frame is not None:
        points = []  # Truncated traceback is unknown, never an invented innermost site.
    site, line = points[-1] if points else (0, 0)
    caller, caller_line = points[-2] if len(points) > 1 else (0, 0)
    return operation, kind, site, line, caller, caller_line


def main(arguments=None):
    from .. import HARNESSES

    try:
        args = sys.argv[1:] if arguments is None else arguments
        if len(args) != 1:
            raise ValueError("Pi installed helper requires one operation")
        budget = Budget(4)
        value = handle(args[0], read_pipe(budget), budget, HARNESSES)
        budget.remaining()
        output = json.dumps(value, separators=(",", ":"), allow_nan=False).encode() + b"\n"
        if len(output) > protocol.MAX_FRAME:
            raise ValueError("Pi helper result exceeds limit")
        sys.stdout.buffer.write(output)
        sys.stdout.buffer.flush()
        return 0
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        RuntimeError,
        GitHarnessError,
        psutil.Error,
    ) as error:
        # Fixed codes only: never print native payloads, argv, paths or exception
        # details from the caller/OS into the TUI or a persisted diagnostic.
        stage = {
            "Pi native context fields differ": "native_context",
            "Pi native interactive mode differs": "native_mode",
            "Pi native parent identity differs": "native_parent",
            "Pi native parent command differs": "native_command",
            "Pi native extension selection is unverified": "native_route",
            "Pi native interactive extension route is unverified": "native_route",
            "Pi installed extension differs": "native_resource",
            "Pi native parent changed": "native_changed",
            "Pi native Node build differs": "native_build",
            "Pi native CLI build differs": "native_build",
            "Pi native modules differ from the verified build": "native_build",
        }.get(str(error), "native_operation")
        print("git-harness Pi helper unverified: " + stage, file=sys.stderr)
        try:
            diagnostic = _error_diagnostic(error, args)
        except Exception:
            diagnostic = (0, 0, 0, 0, 0, 0)
        with suppress(OSError, ValueError):
            print(
                "git-harness Pi helper diagnostic: " + ",".join(map(str, diagnostic)),
                file=sys.stderr,
            )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
