"""Current Native association and ordinary managed operations."""

import os
from dataclasses import replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS
from ...errors import GitHarnessError
from ...processes import ProcessIdentity
from ...runtime import Budget
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    process_alive,
    read_registration,
    same_registration,
)
from ...validation import duration
from ..base import Activity, Capabilities, Capability, DiscoverResult, ProbeResult, Unsupported
from . import inbox, launch, metadata, read_context, storage, supervisor
from .adapter import Adapter
from .history import session_id

_process = psutil.Process


def _metadata_probe(request, budget):
    native = request.session
    if native.owner is None:
        return ProbeResult(
            None, Activity.UNKNOWN, "Claude current Native association is unverified"
        )
    identity = native.owner.process
    if process_alive(identity) is False:
        return ProbeResult(False, Activity.OFFLINE, "captured Native frontend has ended")
    process = _process(identity.pid)
    environment = process.environ()
    home = read_context.home(native)
    if (
        process.create_time() != identity.created_at
        or process.uids().real != os.geteuid()
        or Path(process.cwd()).resolve() != native.launch_directory
        or storage.native_home(environment) != home
    ):
        raise supervisor.OwnedUnknown("Claude current Native process/profile differs")
    path = environment.get(launch.REGISTRATION)
    if request.registration_path is not None:
        if path is not None and launch.selected_file(path) != request.registration_path:
            raise supervisor.OwnedUnknown("Claude current Native target differs")
        path = request.registration_path
    target = Target(launch.selected_file(str(path)), native.launch_directory) if path else None
    data = read_registration(target) if target else None
    if data is not None and (
        data["agent_id"] != native.owner.agent_id
        or data["harness"] != "claude"
        or data["claude"]["session_id"] != native.session_id
        or data["claude"].get("socket") != native.endpoints.get("socket")
    ):
        raise supervisor.OwnedUnknown("Claude selected Native recipient differs")
    state = metadata.observe(
        home, identity.pid, native.session_id, native.launch_directory, budget.remaining()
    )
    if (
        state.pid != identity.pid
        or state.created_at != identity.created_at
        or state.session_id != native.session_id
        or state.status not in {"idle", "busy"}
        or process.create_time() != identity.created_at
        or (data is not None and not same_registration(read_registration(target), data))
    ):
        raise supervisor.OwnedUnknown("Claude Native selection changed during observation")
    return ProbeResult(
        True,
        Activity.BUSY if state.status == "busy" else Activity.UNKNOWN,
        "Claude native Inbox Socket is unavailable",
    )


def probe(request, transport=None):
    unknown = ProbeResult(None, Activity.UNKNOWN, "Claude current Native session is unavailable")
    if not supervisor.supported_platform():
        return unknown
    try:
        budget = Budget(request.timeout)
        primary = inbox.probe(replace(request, timeout=budget.remaining()))
        return primary if primary is not None else _metadata_probe(request, budget)
    except inbox.ERRORS:
        return unknown


def discover_caller(request):
    """Native PID metadata on actual caller ancestry, never a saved GH owner."""
    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    payload = request.hook_payload
    if payload is not None and payload.get("hook_event_name") != "SessionStart":
        raise supervisor.OwnedUnknown("Claude hook is not a Native startup observation")
    sid = (
        request.session_id
        or (payload or {}).get("session_id")
        or request.environment.get("CLAUDE_CODE_SESSION_ID")
    )
    sid = session_id(sid)
    if payload is not None and payload.get("cwd") != str(request.launch_directory):
        raise supervisor.OwnedUnknown("Claude hook workspace differs")
    caller = _process(os.getppid())
    for process in (caller, *caller.parents()):
        budget.remaining()
        try:
            environment = process.environ()
            home = storage.native_home(environment)
            identity = ProcessIdentity(process.pid, process.create_time())
            if (
                process.uids().real != os.geteuid()
                or Path(process.cwd()).resolve() != request.launch_directory
                or "CLAUDE_CODE_PROJECT_DIR_NAME" in environment
            ):
                continue
            state = metadata.observe(
                home, identity.pid, sid, request.launch_directory, budget.remaining()
            )
            if (
                state.pid != identity.pid
                or state.created_at != identity.created_at
                or state.session_id != sid
                or state.cwd != request.launch_directory
                or state.status not in {"idle", "busy"}
            ):
                continue
            selected = environment.get(launch.REGISTRATION)
            if (
                request.registration_path is not None
                and selected is not None
                and launch.selected_file(selected) != request.registration_path
            ):
                continue
            native = NativeSession(
                "claude",
                sid,
                request.launch_directory,
                owner=RuntimeOwner("", identity),
            )
            native = replace(
                native,
                history_context=read_context.encode(
                    native,
                    home,
                    client_version=state.client_version,
                ),
            )
            endpoints = inbox.hook_endpoint(request.environment)
            if endpoints:
                endpoints = inbox.bind_endpoint(native, endpoints["socket"], budget.remaining())
            else:
                endpoints = inbox.metadata_endpoint(native, state, budget.remaining())
            native = replace(native, endpoints=endpoints)
            return DiscoverResult(native, ("actual Native caller ancestry", "current PID metadata"))
        except inbox.ERRORS:
            continue
    raise supervisor.OwnedUnknown("Claude Native caller is unverified")


class ManagedAdapter(Adapter):
    """Claude operations through native metadata and native Inbox Socket."""

    capabilities = Capabilities(
        frozenset(
            {
                Capability.DISCOVER,
                Capability.LAUNCH,
                Capability.PROBE,
                Capability.SEND,
                Capability.READ_HISTORY,
                Capability.WRITE_HISTORY,
                Capability.CONFIGURE,
            }
        ),
        identity_environment=launch.IDENTITY_ENVIRONMENT,
    )

    def launch(self, request):
        try:
            return launch.plan(request)
        except (OSError, ValueError, GitHarnessError, supervisor.OwnedUnknown):
            return Unsupported(Capability.LAUNCH, "Claude owned launch could not be verified")

    def probe(self, request):
        return probe(request)

    def send(self, request):
        from . import inbox

        return inbox.send(request)

    def read_history(self, request):
        budget = Budget(request.timeout)
        home = read_context.home(request.session)
        return storage.read(
            replace(request, timeout=budget.remaining()), {"CLAUDE_CONFIG_DIR": str(home)}
        )

    def write_history(self, request):
        budget = Budget(request.timeout)
        import shutil

        client = shutil.which("claude", path=request.environment.get("PATH", ""))
        if client is None:
            return Unsupported(Capability.WRITE_HISTORY, "Claude verified executable is missing")
        try:
            supervisor.verify_client(client, budget.remaining())
        except supervisor.OwnedUnknown:
            return Unsupported(
                Capability.WRITE_HISTORY, "Claude executable or platform is unverified"
            )
        result = storage.materialize(replace(request, timeout=budget.remaining()))
        native = replace(
            result.session,
            history_context=read_context.encode(
                result.session, storage.native_home(request.environment)
            ),
        )
        return replace(result, session=native)

    def discover(self, request):
        try:
            if request.endpoints and request.endpoints.get("socket"):
                return inbox.discover(request)
            if request.launch_process is not None:
                return Unsupported(
                    Capability.DISCOVER, "Claude Native Inbox publication is pending"
                )
            return discover_caller(request)
        except inbox.ERRORS:
            return Unsupported(Capability.DISCOVER, "Claude current Native session is unavailable")

    def configure(self, request):
        from .configuration import configure

        return configure(request)
