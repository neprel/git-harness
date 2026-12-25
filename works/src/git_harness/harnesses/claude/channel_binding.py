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
    current_session,
    local_boot,
    read_registration,
    register,
    resolve_target,
    same_registration,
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


def starting(sid, cwd, timeout, *, source=None):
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
    from .inbox import hook_endpoint

    native = NativeSession(
        "claude",
        sid,
        cwd,
        endpoints=hook_endpoint(os.environ),
        owner=RuntimeOwner("", identity),
    )
    native = replace(native, history_context=read_context.encode(native, home))

    from ...errors import ExitCode, GitHarnessError
    from .inbox import preserve_endpoint

    before = read_registration(target) if target.path.exists() else None
    native = preserve_endpoint(native, target, budget.remaining())
    explicit_start = isinstance(source, str) and source in {"startup", "resume"}
    if explicit_start and before is not None:
        chosen = before.get("claude", {}) if before["harness"] == "claude" else {}
        same_frontend = bool(native.endpoints.get("socket")) and (
            chosen.get("socket") == native.endpoints["socket"]
        )
        if not same_frontend:
            try:
                observed = current_session(target, HARNESSES, budget.remaining(), data=before)
            except (OSError, ValueError, GitHarnessError):
                pass  # Unconfirmed old addressing is not a direct-startup veto.
            else:
                if observed.owner.process != identity:
                    raise GitHarnessError(
                        "live_owner", "another Native session is already open", ExitCode.CONFLICT,
                        user_message=("Another session is open. "
                                      "Run git-harness to choose whether to continue."),
                    )
        if not same_registration(read_registration(target), before):
            raise GitHarnessError("owner_changed", "selection changed during Native startup",
                                  ExitCode.CONFLICT)
    register(
        target, native, HARNESSES["claude"], budget.remaining(), adapters=HARNESSES,
        select=explicit_start, expected_registration=before,
    )
    return None
