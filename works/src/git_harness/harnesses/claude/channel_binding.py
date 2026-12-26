"""Actual Native startup observations and selected-frontend refresh."""

import os
from dataclasses import replace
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
    read_registration,
    register,
    resolve_target,
    same_registration,
)
from . import launch, metadata, read_context, storage, supervisor
from .history import session_id

_process = psutil.Process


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
    from .inbox import bind_endpoint, preserve_endpoint

    if native.endpoints.get("socket"):
        native = replace(
            native,
            endpoints=bind_endpoint(
                native,
                native.endpoints["socket"],
                budget.remaining(),
            ),
        )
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
                        "live_owner",
                        "another Native session is already open",
                        ExitCode.CONFLICT,
                        user_message=(
                            "Another session is open. "
                            "Run git-harness to choose whether to continue."
                        ),
                    )
        if not same_registration(read_registration(target), before):
            raise GitHarnessError(
                "owner_changed", "selection changed during Native startup", ExitCode.CONFLICT
            )
    register(
        target,
        native,
        HARNESSES["claude"],
        budget.remaining(),
        adapters=HARNESSES,
        select=explicit_start,
        expected_registration=before,
    )
    return None
