"""Owned runtime operations and sealed fresh-history import observations."""

import math
import os
from dataclasses import replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS
from ...errors import GitHarnessError
from ...history import HistoryConflict
from ...processes import ProcessIdentity
from ...runtime import Budget
from ...session import (
    Target,
    local_boot,
    native_session,
    process_alive,
    read_registration,
    registered_owner,
    valid_boot_proof,
)
from ...validation import duration
from ..base import Activity, Capabilities, Capability, DiscoverResult, ProbeResult, Unsupported
from . import import_activity, launch, metadata, observation, read_context, storage, supervisor
from .adapter import Adapter
from .history import _json, session_id

_process = psutil.Process
_PREFIX = "claude-owned-v1:"


def _identity(value):
    if not isinstance(value, dict) or set(value) != {"pid", "created_at"}:
        raise supervisor.OwnedUnknown("Claude process scope is unverified")
    identity = ProcessIdentity(**value)
    if (
        type(identity.pid) is not int
        or identity.pid <= 0
        or type(identity.created_at) not in {int, float}
        or not math.isfinite(identity.created_at)
        or identity.created_at <= 0
    ):
        raise supervisor.OwnedUnknown("Claude process scope is unverified")
    return identity


def scope(native):
    owner = native.owner
    if (
        native.harness != "claude"
        or owner is None
        or not isinstance(owner.runtime_id, str)
        or not owner.runtime_id.startswith(_PREFIX)
    ):
        raise supervisor.OwnedUnknown("Claude owned context is missing")
    if len(owner.runtime_id.encode()) > 65536:
        raise supervisor.OwnedUnknown("Claude owned context is too large")
    value = _json(owner.runtime_id[len(_PREFIX) :])
    if (
        not isinstance(value, dict)
        or set(value)
        != {
            "version",
            "target",
            "launch_directory",
            "home",
            "session_id",
            "helper",
            "child",
            "boot",
        }
        or type(value["version"]) is not int
        or value["version"] != 1
        or not valid_boot_proof(value["boot"])
    ):
        raise supervisor.OwnedUnknown("Claude owned context is unverified")
    result = {
        **value,
        "target": launch.selected_file(value["target"]),
        "launch_directory": read_context._path(value["launch_directory"]),
        "home": read_context._path(value["home"]),
        "helper": _identity(value["helper"]),
        "child": _identity(value["child"]),
        "session_id": session_id(value["session_id"]),
    }
    if (
        result["child"] != owner.process
        or result["helper"] == result["child"]
        or result["session_id"] != native.session_id
        or result["launch_directory"] != native.launch_directory
        or read_context.home(native) != result["home"]
    ):
        raise supervisor.OwnedUnknown("Claude owned context differs from the selected session")
    return result


def _owned(native, value):
    child = _process(value["child"].pid)
    helper = _process(value["helper"].pid)
    if (
        child.create_time() != value["child"].created_at
        or child.ppid() != value["helper"].pid
        or child.uids().real != os.geteuid()
        or helper.create_time() != value["helper"].created_at
        or helper.uids().real != os.geteuid()
        or Path(child.cwd()).resolve() != value["launch_directory"]
    ):
        raise supervisor.OwnedUnknown("Claude owned child association changed")
    environment = child.environ()
    if (
        environment.get(launch.REGISTRATION) != str(value["target"])
        or "CLAUDE_CODE_PROJECT_DIR_NAME" in environment
        or storage.native_home(environment) != value["home"]
    ):
        raise supervisor.OwnedUnknown("Claude owned profile or selection changed")
    selected = Target(value["target"], value["launch_directory"])
    data = read_registration(selected)
    actual, alive = registered_owner(selected, data)
    if (
        actual != native.owner
        or alive is not True
        or data["harness"] != "claude"
        or data["claude"]["session_id"] != native.session_id
    ):
        raise supervisor.OwnedUnknown("Claude current owner differs from owned scope")


def _direct_probe(request, transport, budget):
    from . import channel_binding

    native = request.session
    target = channel_binding.direct_scope(native)
    if request.registration_path is not None and request.registration_path != target.path:
        raise supervisor.OwnedUnknown("Claude direct target differs")
    if process_alive(native.owner.process) is False:
        return ProbeResult(False, Activity.OFFLINE, "Claude direct native process ended")
    home = read_context.home(native)
    state = metadata.observe(
        home,
        native.owner.process.pid,
        native.session_id,
        native.launch_directory,
        budget.remaining(),
    )
    if state.created_at != native.owner.process.created_at:
        raise supervisor.OwnedUnknown("Claude direct native process changed")
    if state.status == "busy":
        return ProbeResult(True, Activity.BUSY, "Claude direct native session is busy")
    view = observation.capture_visible(replace(request, timeout=budget.remaining()), transport)
    if view is None:
        return ProbeResult(True, Activity.UNKNOWN, "Claude direct input cannot be compared exactly")
    after = metadata.observe(
        home,
        native.owner.process.pid,
        native.session_id,
        native.launch_directory,
        budget.remaining(),
    )
    if after != state:
        raise supervisor.OwnedUnknown("Claude direct native state changed")
    return ProbeResult(
        True, Activity.IDLE, "Claude direct requested-SID input matches", safe_terminal=True
    )


def probe(request, transport=None):
    unknown = ProbeResult(None, Activity.UNKNOWN, "Claude owned context is unverified")
    if not supervisor.supported_platform():
        return unknown
    try:
        budget = Budget(request.timeout)
        native = request.session
        from . import channel, channel_binding

        primary = channel.probe(replace(request, timeout=budget.remaining()))
        if primary is not None:
            return primary
        if native.owner is not None and native.owner.runtime_id.startswith(channel_binding.PREFIX):
            return _direct_probe(request, transport, budget)
        if native.owner is None:
            active = import_activity.active(replace(request, timeout=budget.remaining()))
            return ProbeResult(
                active,
                Activity.BUSY if active else Activity.OFFLINE,
                "Claude fresh projection has a known writer"
                if active
                else "Claude sealed fresh projection has no known writer at observation",
            )
        value = scope(native)
        alive = process_alive(value["child"])
        if value["boot"] != local_boot() or alive is False:
            return ProbeResult(False, Activity.OFFLINE, "Claude owned interactive process ended")
        if alive is not True:
            return unknown
        _owned(native, value)
        state = metadata.observe(
            value["home"],
            value["child"].pid,
            native.session_id,
            native.launch_directory,
            budget.remaining(),
        )
        if state.created_at != native.owner.process.created_at:
            raise supervisor.OwnedUnknown("Claude native process changed")
        if state.status == "busy":
            return ProbeResult(True, Activity.BUSY, "Claude owned native session is busy")
        view = observation.capture_visible(replace(request, timeout=budget.remaining()), transport)
        if view is None:
            return ProbeResult(
                True, Activity.UNKNOWN, "Claude owned input cannot be compared exactly"
            )
        _owned(native, value)
        budget.remaining()
        return ProbeResult(
            True, Activity.IDLE, "Claude owned requested-SID input matches", safe_terminal=True
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        RuntimeError,
        psutil.Error,
        GitHarnessError,
        metadata.MetadataUnknown,
        supervisor.OwnedUnknown,
    ):
        return unknown


class ManagedAdapter(Adapter):
    """Claude operations behind the public adapter; native send is unsupported."""

    capabilities = Capabilities(
        frozenset(
            {
                Capability.DISCOVER,
                Capability.LAUNCH,
                Capability.PROBE,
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
        from . import channel

        if "url" not in request.session.endpoints:
            return Unsupported(
                Capability.SEND, "Claude native channel is unavailable; safe tmux only"
            )
        return channel.send(request)

    def read_history(self, request):
        budget = Budget(request.timeout)
        home = read_context.home(request.session)
        if (
            request.session.owner is not None
            and request.session.owner.runtime_id.startswith(_PREFIX)
            and scope(request.session)["home"] != home
        ):
            raise HistoryConflict("Claude history differs from the captured owned profile")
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
        unsupported = Unsupported(
            Capability.DISCOVER, "Claude discovery requires an existing owned run"
        )
        try:
            if not supervisor.supported_platform() or request.endpoints:
                return unsupported
            payload = request.hook_payload
            if payload is not None and payload.get("hook_event_name") != "SessionStart":
                return unsupported
            target = launch.selected_file(request.environment.get(launch.REGISTRATION))
            selected = Target(target, request.launch_directory)
            data = read_registration(selected)
            owner, alive = registered_owner(selected, data)
            if owner is None or alive is not True or data["harness"] != "claude":
                return unsupported
            native = native_session(selected, data, owner)
            value = scope(native)
            if request.launch_directory.resolve() != native.launch_directory:
                return unsupported
            if request.session_id not in (None, native.session_id):
                return unsupported
            if payload is not None and (
                payload.get("session_id") != native.session_id
                or payload.get("cwd") != str(native.launch_directory)
            ):
                return unsupported
            if (
                request.environment.get("CLAUDE_CODE_SESSION_ID", native.session_id)
                != native.session_id
            ):
                return unsupported
            parent = _process(os.getppid())
            if not any(
                (p.pid, p.create_time()) == (owner.process.pid, owner.process.created_at)
                for p in (parent, *parent.parents())
            ):
                return unsupported
            _owned(native, value)
            metadata.observe(
                value["home"],
                owner.process.pid,
                native.session_id,
                native.launch_directory,
                duration(DEFAULTS.timeout),
            )
            return DiscoverResult(native, ("owned process ancestry", "pinned native requested SID"))
        except (
            OSError,
            ValueError,
            TypeError,
            AttributeError,
            KeyError,
            psutil.Error,
            GitHarnessError,
            metadata.MetadataUnknown,
            supervisor.OwnedUnknown,
        ):
            return unsupported

    def configure(self, request):
        from .configuration import configure

        return configure(request)
