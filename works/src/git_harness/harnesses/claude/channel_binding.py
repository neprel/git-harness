"""Actual direct-native parent capture and receipt-preserving endpoint publication."""

import os
from dataclasses import asdict, replace
from pathlib import Path

import psutil

from ...defaults import Environment
from ...processes import ProcessIdentity
from ...runtime import Budget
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
from .history import _dump, _json, session_id

PREFIX = "claude-channel-v1:"
_process = psutil.Process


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


def direct_scope(native):
    """Existing captured parent context is not an active channel capability."""
    owner = native.owner
    if native.harness != "claude" or owner is None or not owner.runtime_id.startswith(PREFIX):
        raise supervisor.OwnedUnknown("Claude direct native scope is absent")
    value = _json(owner.runtime_id[len(PREFIX) :])
    home = read_context.home(native)
    if (
        not isinstance(value, dict)
        or set(value) != {"target", "cwd", "home", "sid", "parent", "boot"}
        or value["cwd"] != str(native.launch_directory)
        or value["home"] != str(home)
        or value["sid"] != native.session_id
        or value["parent"] != asdict(owner.process)
        or value["boot"] != local_boot()
    ):
        raise supervisor.OwnedUnknown("Claude direct native scope differs")
    return Target(read_context._path(value["target"]), native.launch_directory)


def starting(sid, cwd, timeout):
    """One actual Native hook observation; no MCP/endpoint or model handshake."""
    from .. import HARNESSES

    budget = Budget(timeout)
    sid = session_id(sid)
    parent = _process(os.getppid())
    identity = ProcessIdentity(parent.pid, parent.create_time())
    environment = dict(parent.environ())
    handoff = environment.get(launch.REGISTRATION)
    if (
        parent.uids().real != os.geteuid()
        or Path(parent.cwd()).resolve(strict=True) != cwd
        or "CLAUDE_CODE_PROJECT_DIR_NAME" in environment
    ):
        raise supervisor.OwnedUnknown("Claude startup parent differs")
    home = storage.native_home(environment)
    observed = metadata.observe(home, identity.pid, sid, cwd, budget.remaining())
    if (
        observed.created_at != identity.created_at
        or os.getppid() != identity.pid
        or parent.create_time() != identity.created_at
        or parent.environ() != environment
        or Path(parent.cwd()).resolve() != cwd
    ):
        raise supervisor.OwnedUnknown("Claude startup parent changed")
    target = (
        Target(launch.selected_file(handoff), cwd)
        if handoff is not None
        else resolve_target(".", cwd, Environment.from_environ(environment))
    )
    runtime = _runtime(target, cwd, home, sid, identity)
    if handoff is not None:
        helper = _process(parent.ppid())
        if helper.uids().real != os.geteuid():
            raise supervisor.OwnedUnknown("Claude managed parent differs")
        runtime = supervisor.runtime_id(
            target, cwd, home, sid, ProcessIdentity(helper.pid, helper.create_time()), identity
        )
    from .inbox import hook_endpoint

    native = NativeSession(
        "claude",
        sid,
        cwd,
        endpoints=hook_endpoint(os.environ),
        owner=RuntimeOwner("", identity, runtime),
    )
    native = replace(native, history_context=read_context.encode(native, home))

    # Merge the same actual launch only while register holds its publication lock.
    def preserve_current(selected):
        native = selected

        if target.path.exists():
            data = read_registration(target)
            owner, alive = registered_owner(target, data)
            if (
                data["harness"] == "claude"
                and data["claude"]["session_id"] == sid
                and alive is True
                and owner is not None
                and owner.process == identity
            ):
                current = native_session(target, data, owner)
                if read_context.home(current) != home:
                    raise supervisor.OwnedUnknown(
                        "Claude startup profile differs from current owner"
                    )
                if owner.runtime_id != runtime:
                    raise supervisor.OwnedUnknown("Claude startup process scope differs")
                if owner.runtime_id == runtime:
                    native = replace(
                        native,
                        owner=owner,
                        endpoints={
                            **{
                                key: value
                                for key, value in current.endpoints.items()
                                if key.startswith("tmux_")
                            },
                            **native.endpoints,
                        },
                        history_context=current.history_context,
                    )
        return native

    register(
        target,
        native,
        HARNESSES["claude"],
        budget.remaining(),
        adapters=HARNESSES,
        _prepare_session=preserve_current,
    )
    return None
