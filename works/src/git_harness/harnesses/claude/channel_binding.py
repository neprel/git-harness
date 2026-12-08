"""Actual direct-native parent capture and receipt-preserving endpoint publication."""

import os
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import psutil

from ...activation import Budget
from ...defaults import Environment
from ...errors import GitHarnessError
from ...processes import ProcessIdentity
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    local_boot,
    native_session,
    read_registration,
    register,
    registered_owner,
    resolve_target,
)
from . import launch, metadata, read_context, storage, supervisor
from .channel_wire import NAME
from .history import _dump, session_id

PREFIX = "claude-channel-v1:"
_process = psutil.Process
DEVELOPMENT_FLAG = "--dangerously-load-development-channels"


def opted_in(arguments):
    """Recognize an unambiguous option prefix, not prompt text or option values.

    Unknown prefixes stay unverified rather than recreating the entire native
    parser. Put native channel selection first, or after a UUID SID/resume flag.
    """
    index = 1
    while index < len(arguments):
        argument = arguments[index]
        if argument == DEVELOPMENT_FLAG:
            for value in arguments[index + 1 :]:
                if value.startswith("-"):
                    break
                if value == "server:" + NAME:
                    return True
            return False
        if argument == DEVELOPMENT_FLAG + "=server:" + NAME:
            return True
        if argument not in {"--session-id", "--resume", "-r"} or index + 1 == len(arguments):
            return False
        try:
            session_id(arguments[index + 1])
        except GitHarnessError:
            return False
        index += 2
    return False


@dataclass(frozen=True)
class Binding:
    parent: ProcessIdentity
    child: ProcessIdentity
    sid: str
    cwd: Path
    home: Path
    target: Target
    owned: bool
    proc_start: str
    pid_domain: str
    # Release observations do not identify the captured native parent scope.
    client_version: str | None = field(default=None, compare=False)


def capture(timeout):
    """Read parent environment, never substitute configurable MCP child env."""
    budget = Budget(timeout)
    if not supervisor.supported_platform():
        raise supervisor.OwnedUnknown("Claude Channels requires the verified Linux ARM build")
    sid = session_id(os.environ.get("CLAUDE_CODE_SESSION_ID"))
    parent = _process(os.getppid())
    child = _process(os.getpid())
    identity = ProcessIdentity(parent.pid, parent.create_time())
    child_identity = ProcessIdentity(child.pid, child.create_time())
    if parent.uids().real != os.geteuid() or child.ppid() != identity.pid:
        raise supervisor.OwnedUnknown("Claude MCP direct parent is unverified")
    cwd = read_context._path(str(Path(parent.cwd()).resolve(strict=True)))
    environment = parent.environ()
    if not opted_in(parent.cmdline()):
        raise supervisor.OwnedUnknown("Claude parent did not select the development channel")
    if "CLAUDE_CODE_PROJECT_DIR_NAME" in environment:
        raise supervisor.OwnedUnknown("custom Claude project layouts are unverified")
    home = storage.native_home(environment)
    observed = metadata.observe(home, identity.pid, sid, cwd, budget.remaining())
    handoff = environment.get(launch.REGISTRATION)
    target = (
        Target(launch.selected_file(handoff), cwd)
        if handoff is not None
        else resolve_target(".", cwd, Environment.from_environ(environment))
    )
    if (
        parent.create_time() != identity.created_at
        or os.getppid() != identity.pid
        or parent.environ() != environment
        or Path(parent.cwd()).resolve() != cwd
    ):
        raise supervisor.OwnedUnknown("Claude MCP parent changed during capture")
    return Binding(
        identity,
        child_identity,
        sid,
        cwd,
        home,
        target,
        handoff is not None,
        observed.proc_start,
        observed.pid_domain,
        observed.client_version,
    )


def revalidate(binding, timeout):
    if capture(timeout) != binding:
        raise supervisor.OwnedUnknown("Claude MCP captured parent scope changed")


def _runtime(target, cwd, home, sid, parent):
    return PREFIX + _dump(
        {
            "target": str(target.path),
            "cwd": str(cwd),
            "home": str(home),
            "sid": sid,
            "parent": asdict(parent),
            "boot": local_boot(),
        }
    )


def ending(sid, cwd, timeout):
    """Pair End with its independently verified Native parent and existing proof.

    No live MCP child or caller-supplied owner/target is used. A matching local
    record must already bind this exact Native process/SID/profile; Core then
    rechecks that captured owner/source during sync and stop. Owned runs retain
    their helper's original receipt instead of gaining a second finalizer.
    """
    budget = Budget(timeout)
    if not supervisor.supported_platform():
        return None
    sid = session_id(sid)
    parent = _process(os.getppid())
    identity = ProcessIdentity(parent.pid, parent.create_time())
    environment = dict(parent.environ())
    arguments = parent.cmdline()
    if launch.REGISTRATION in environment:
        return None
    if (
        parent.uids().real != os.geteuid()
        or Path(parent.cwd()).resolve(strict=True) != cwd
        or not opted_in(arguments)
        or "CLAUDE_CODE_PROJECT_DIR_NAME" in environment
    ):
        return None
    # Verify the actual executable/PID domain even when Native has removed its
    # session publication during shutdown. SID authority remains the existing
    # registration's independently checked original Native scope, not hook JSON.
    observed_cwd = metadata._process(identity.pid, budget.deadline)[3]
    if observed_cwd.resolve() != cwd:
        return None
    home = storage.native_home(environment)
    target = resolve_target(".", cwd, Environment.from_environ(environment))
    data = read_registration(target)
    owner, alive = registered_owner(target, data)
    if (
        data["harness"] != "claude"
        or alive is not True
        or owner is None
        or owner.process != identity
        or owner.runtime_id != _runtime(target, cwd, home, sid, identity)
    ):
        return None
    native = native_session(target, data, owner)
    if (
        native.session_id != sid
        or native.launch_directory != cwd
        or native.enrollment is not None
        or read_context.home(native) != home
    ):
        return None
    if (
        os.getppid() != identity.pid
        or parent.create_time() != identity.created_at
        or parent.uids().real != os.geteuid()
        or parent.environ() != environment
        or parent.cmdline() != arguments
        or Path(parent.cwd()).resolve() != cwd
        or read_registration(target) != data
        or registered_owner(target, data)[0] != owner
    ):
        raise supervisor.OwnedUnknown("Claude End parent or original owner changed")
    budget.remaining()
    return supervisor.Receipt(target, sid, owner), environment


def publish(binding, url, adapter, adapters, timeout):
    """Existing owned launch registers first; preserve that exact helper receipt."""
    budget = Budget(timeout)
    revalidate(binding, budget.remaining())
    target = binding.target
    if target.path.exists():
        data = read_registration(target)
        owner, alive = registered_owner(target, data)
    else:
        data, owner, alive = None, None, False
    if binding.owned:
        from .managed import _owned, scope

        if data is None or data["harness"] != "claude" or owner is None or alive is not True:
            raise supervisor.OwnedUnknown("Claude foreground helper has not registered")
        native = native_session(target, data, owner)
        value = scope(native)
        _owned(native, value)
        if (
            owner.process != binding.parent
            or native.session_id != binding.sid
            or value["target"] != target.path
            or value["home"] != binding.home
            or native.launch_directory != binding.cwd
        ):
            raise supervisor.OwnedUnknown("Claude helper receipt differs from MCP parent")
    else:
        runtime = _runtime(target, binding.cwd, binding.home, binding.sid, binding.parent)
        owner = RuntimeOwner("", binding.parent, runtime)
        native = NativeSession("claude", binding.sid, binding.cwd, owner=owner)
        native = replace(
            native,
            history_context=read_context.encode(
                native, binding.home, client_version=binding.client_version
            ),
        )
        if alive is True:
            current = native_session(target, data)
            if (
                data["harness"] != "claude"
                or current.owner is None
                or current.owner.process != owner.process
                or current.owner.runtime_id != runtime
                or current.session_id != binding.sid
                or current.launch_directory != binding.cwd
                or read_context.home(current) != binding.home
            ):
                raise supervisor.OwnedUnknown("Claude target belongs to another current owner")
            native = current
    expected_owner = native.owner
    native = replace(native, endpoints={**native.endpoints, "url": url})
    register(target, native, adapter, budget.remaining(), adapters=adapters)
    data = read_registration(target)
    owner, alive = registered_owner(target, data)
    current = native_session(target, data, owner)
    if (
        alive is not True
        or owner is None
        or expected_owner is None
        or owner.process != expected_owner.process
        or owner.runtime_id != expected_owner.runtime_id
        or (expected_owner.agent_id and owner != expected_owner)
        or current.session_id != binding.sid
        or current.endpoints.get("url") != url
        or current.history_context != native.history_context
    ):
        raise supervisor.OwnedUnknown("Claude channel publication readback differs")
    revalidate(binding, budget.remaining())
    return current


def current(binding, native, url, timeout):
    budget = Budget(timeout)
    revalidate(binding, budget.remaining())
    data = read_registration(binding.target)
    owner, alive = registered_owner(binding.target, data)
    if (
        alive is not True
        or owner != native.owner
        or data["harness"] != "claude"
        or data["claude"]["session_id"] != binding.sid
        or data["claude"].get("url") != url
        or native_session(binding.target, data, owner).history_context != native.history_context
    ):
        raise supervisor.OwnedUnknown("Claude current channel owner changed")
    # Re-observe activity independently after parent capture; no busy queue claim.
    return metadata.observe(
        binding.home, binding.parent.pid, binding.sid, binding.cwd, budget.remaining()
    )
