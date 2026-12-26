"""One foreground child and its original in-memory source observation."""

import os
import subprocess
import sys
import time
from dataclasses import dataclass, replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...errors import GitHarnessError
from ...history import HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...processes import ProcessIdentity
from ...runtime import Budget
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    process_alive,
    read_registration,
    register,
    same_registration,
)
from ...tmux import TmuxTransport
from ...validation import duration
from . import metadata, read_context
from .history import session_id
from .storage import _regular_file, native_home

_process = psutil.Process


class OwnedUnknown(Exception):
    """The requested owned foreground candidate cannot be verified."""


class Superseded(OwnedUnknown):
    """Another selected frontend owns publication; the old source remains intact."""


@dataclass(frozen=True)
class Receipt:
    target: Target
    session_id: str
    owner: RuntimeOwner
    fresh: bool = False
    native: NativeSession | None = None
    socket_identity: tuple[int, int] | None = None


def supported_platform():
    return sys.platform in {"linux", "darwin"}


def verify_client(path, timeout):
    if not supported_platform():
        raise OwnedUnknown("Claude foreground candidate requires Linux or macOS interfaces")
    budget = Budget(timeout)
    resolved = Path(path).resolve(strict=True)
    with _regular_file(resolved) as stream:
        if os.fstat(stream.fileno()).st_size <= 0 or not os.access(resolved, os.X_OK):
            raise OwnedUnknown("Claude selected executable is unavailable")
        budget.remaining()
    return resolved


def closed_selection_guard(receipt, budget):
    """Original ended child and its Native address, never today's arbitrary SID."""
    import socket

    from ...runtime import peer_identity
    from . import inbox

    native = receipt.native
    if native is None or native.owner != receipt.owner:
        raise OwnedUnknown("Claude final checkpoint has no captured Native source")
    if native.history_context is not None:
        read_context.home(native)  # Validate the captured SID/cwd/profile data, not liveness.
    before = read_registration(receipt.target)
    endpoint = native.endpoints.get("socket")

    def check():
        if process_alive(native.owner.process) is not False:
            raise OwnedUnknown("Claude final checkpoint child is not positively ended")
        data = read_registration(receipt.target)
        if not same_registration(data, before) or (
            data["agent_id"] != native.owner.agent_id
            or data["harness"] != "claude"
            or data["claude"].get("socket") != endpoint
            or (
                endpoint is None
                and data.get("tmux", {})
                != {
                    key.removeprefix("tmux_"): value
                    for key, value in native.endpoints.items()
                    if key.startswith("tmux_")
                }
            )
        ):
            raise Superseded("Claude final checkpoint was superseded by another frontend")
        if endpoint is None:
            if data["claude"].get("session_id") != native.session_id:
                raise OwnedUnknown("Claude changed SID has no captured Native endpoint")
        else:
            try:
                address = inbox.endpoint(endpoint)
            except FileNotFoundError:
                address = None  # The positively ended child's own socket was removed.
            if address is not None:
                if receipt.socket_identity is None or address[1] != receipt.socket_identity:
                    raise OwnedUnknown("Claude final checkpoint socket was replaced")
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                    client.settimeout(budget.remaining())
                    try:
                        client.connect(endpoint)
                    except (FileNotFoundError, ConnectionRefusedError):
                        pass  # Removed/closed original endpoint, not another active peer.
                    else:
                        pid, uid = peer_identity(client)
                        if (pid, uid) != (native.owner.process.pid, os.geteuid()):
                            raise OwnedUnknown("Claude final checkpoint endpoint has another peer")
                        if _process(pid).create_time() != native.owner.process.created_at:
                            raise OwnedUnknown("Claude final checkpoint peer birth changed")
                try:
                    after = inbox.endpoint(endpoint)
                except FileNotFoundError:
                    after = None
                if after is not None and after != address:
                    raise OwnedUnknown("Claude final checkpoint socket changed during observation")
        if not same_registration(read_registration(receipt.target), before):
            raise OwnedUnknown("Claude selection changed during final checkpoint observation")
        budget.remaining()

    check()
    return check


def finalize(
    receipt, adapters, environment, *, timeout=None, stop_timeout=None, checkpoint=True, normal=True
):
    """Checkpoint the captured source; this helper creates no restored workers."""
    clean = True
    try:
        if checkpoint:
            budget = Budget(duration(DEFAULTS.timeout) if timeout is None else timeout)
            source = (
                receipt.native
                if normal and receipt.native is not None and receipt.native.endpoints.get("socket")
                else None
            )
            guard = closed_selection_guard(receipt, budget) if source is not None else None
            synchronize(
                HistoryStore(receipt.target, Environment.from_environ(environment)),
                adapters,
                environment,
                SyncRequest(
                    budget.remaining(),
                    expected_owner=receipt.owner,
                    expected_source=SourceIdentity("claude", receipt.session_id),
                    enable=False,
                    allow_empty=receipt.fresh,
                ),
                **(
                    {"_checkpoint_guard": guard, "_captured_read_source": source}
                    if source is not None
                    else {}
                ),
            )
    except Superseded:
        print(
            "git-harness: original Claude checkpoint skipped after another frontend selected",
            file=sys.stderr,
        )
    except (OSError, ValueError, GitHarnessError, OwnedUnknown, psutil.Error):
        clean = False
        print("git-harness: Claude original-owner final sync failed", file=sys.stderr)
    return clean


def supervise(
    target, cwd, environment, client, sid, resumed, adapter, adapters, *, init_timeout=None
):
    """Spawn exactly one Native TUI and retain its actual source in memory.

    Natural foreground lifetime is independent of the finite init budget. A
    native session switch does not create another registered owner here.
    """
    timeout = duration(DEFAULTS.timeout) if init_timeout is None else init_timeout
    budget = Budget(timeout)
    sid = session_id(sid)
    if type(resumed) is not bool or adapter.name != "claude":
        raise OwnedUnknown("Claude launch mode or adapter is unverified")
    cwd = Path(cwd).resolve(strict=True)
    if not cwd.is_dir() or not target.path.is_absolute() or target.path.resolve() != target.path:
        raise OwnedUnknown("Claude selected target or cwd is unverified")
    environment = dict(environment)
    if "CLAUDE_CODE_PROJECT_DIR_NAME" in environment:
        raise OwnedUnknown("custom Claude project layouts are not verified")
    home = native_home(environment)
    executable = verify_client(client, budget.remaining())
    helper_process = _process()
    helper = ProcessIdentity(helper_process.pid, helper_process.create_time())
    arguments = [
        str(executable),
        "--resume" if resumed else "--session-id",
        sid,
    ]
    before = read_registration(target) if target.path.exists() else None
    child = subprocess.Popen(arguments, cwd=cwd, env=environment, close_fds=True)
    receipt = None
    warned = failed = False
    failure = ""
    try:
        identity = owner = None
        try:
            process = _process(child.pid)
            identity = ProcessIdentity(process.pid, process.create_time())
            owner = RuntimeOwner("", identity)
        except psutil.Error as error:
            failure = f": {type(error).__name__}"
            failed = True
        while True:
            code = child.poll()
            if code is not None:
                break
            try:
                if receipt is None and not failed and time.monotonic() < budget.deadline:
                    try:
                        metadata_stage = "metadata"
                        observed = metadata.observe(
                            home, identity.pid, sid, cwd, budget.remaining()
                        )
                        if (
                            observed.created_at != identity.created_at
                            or process.ppid() != helper.pid
                            or process.uids().real != os.geteuid()
                        ):
                            raise OwnedUnknown("Claude child association is unverified")
                        native = NativeSession("claude", sid, cwd, owner=owner)
                        native = replace(
                            native,
                            history_context=read_context.encode(
                                native, home, client_version=observed.client_version
                            ),
                        )
                        from .inbox import metadata_endpoint

                        native = replace(
                            native,
                            endpoints=metadata_endpoint(native, observed, budget.remaining()),
                        )
                        endpoints = TmuxTransport().discover_current(
                            native, environment, budget.remaining()
                        )
                        native = replace(native, endpoints={**native.endpoints, **endpoints})
                        metadata_stage = "registration"
                        from .inbox import preserve_endpoint

                        selected = read_registration(target) if target.path.exists() else None
                        if not same_registration(selected, before):
                            from ...session import current_session

                            actual = (
                                current_session(
                                    target,
                                    adapters,
                                    budget.remaining(),
                                    data=selected,
                                    environment=environment,
                                )
                                if selected is not None
                                else None
                            )
                            if (
                                actual is None
                                or actual.owner is None
                                or actual.owner.process != identity
                                or actual.harness != "claude"
                                or actual.session_id != sid
                                or actual.launch_directory != cwd
                                or read_context.home(actual) != home
                            ):
                                raise OwnedUnknown(
                                    "Claude startup was superseded by another selection"
                                )
                        prepared_native, socket_identity = native, None

                        def prepare(selected):
                            nonlocal prepared_native, socket_identity
                            from .inbox import endpoint

                            prepared_native = preserve_endpoint(
                                selected,
                                target,
                                budget.remaining(),
                            )
                            value = prepared_native.endpoints.get("socket")
                            socket_identity = endpoint(value)[1] if value is not None else None
                            return prepared_native

                        committed = register(
                            target,
                            native,
                            adapter,
                            budget.remaining(),
                            adapters=adapters,
                            expected_registration=selected,
                            _prepare_session=prepare,
                        )
                        if (
                            committed.get("harness") != "claude"
                            or committed.get("claude", {}).get("session_id") != sid
                            or not committed.get("agent_id")
                        ):
                            raise OwnedUnknown("Claude registration reply is unverified")
                        receipt = Receipt(
                            target,
                            sid,
                            replace(native.owner, agent_id=committed["agent_id"]),
                            fresh=not resumed,
                            native=replace(
                                prepared_native,
                                owner=replace(
                                    prepared_native.owner,
                                    agent_id=committed["agent_id"],
                                ),
                            ),
                            socket_identity=socket_identity,
                        )
                    except metadata.MetadataUnknown as error:
                        details = metadata.failure_details(error)
                        if not failure or not details.startswith(" (metadata_site=_budget:"):
                            stage = f" (init_stage={metadata_stage})" if details else ""
                            failure = f": {error}{details}{stage}"
                    except (OSError, ValueError, GitHarnessError, OwnedUnknown) as error:
                        if isinstance(error, GitHarnessError):
                            failure = f": {error.code}: {error}"
                        elif isinstance(error, OwnedUnknown):
                            failure = f": {error}"
                        else:
                            failure = f": {type(error).__name__}"
                        failed = True
                if (
                    receipt is None
                    and not warned
                    and (failed or time.monotonic() >= budget.deadline)
                ):
                    print(
                        f"git-harness: Claude owned startup did not confirm init{failure}",
                        file=sys.stderr,
                    )
                    warned = True
                child.wait() if receipt is not None or failed or warned else child.wait(
                    timeout=0.05
                )
            except subprocess.TimeoutExpired:
                continue
            except KeyboardInterrupt:
                # The native TUI shares terminal input/group; Ctrl-C may only
                # clear its input. Do not finalize while this child is alive.
                continue
    finally:
        while child.poll() is None:
            try:
                child.wait()
            except KeyboardInterrupt:
                continue
        if receipt is None and not warned:
            print(
                f"git-harness: Claude owned startup did not confirm init{failure}", file=sys.stderr
            )
        clean = (
            finalize(receipt, adapters, environment, normal=child.returncode == 0)
            if receipt is not None
            else False
        )
    code = child.returncode
    code = code if code >= 0 else 128 - code
    return code if code else (0 if clean else 1)
