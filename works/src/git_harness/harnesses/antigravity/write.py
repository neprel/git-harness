"""Fresh verified import into an initialized inactive Native profile; Core owns intent."""

import os
import shutil
from contextlib import suppress
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from ... import diagnostics
from ...errors import ExitCode, GitHarnessError
from ...history import HistoryConflict, _boundary
from ...runtime import Budget
from ...session import NativeSession
from ..base import Capability, ReadHistoryRequest, Unsupported, WriteHistoryResult
from . import native, read_context, runtime, selection, storage
from .history import decode, serialize_candidate


def write(request):
    if request.dry_run:
        return Unsupported(
            Capability.WRITE_HISTORY, "Antigravity import preview is handled by Core"
        )
    budget = Budget(request.timeout)
    projection = _boundary(asdict(request.projection))
    if (
        projection.event_count != len(request.events)
        or projection.last_event_id != (request.events[-1].event_id if request.events else None)
        or len({event.event_id for event in request.events}) != len(request.events)
    ):
        raise HistoryConflict("Antigravity import projection differs from canonical history")
    sid, trajectory = str(uuid4()), str(uuid4())
    stamp = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    data, losses = serialize_candidate(
        request.events, sid, trajectory, request.launch_directory, stamp
    )
    snapshot = decode(data, sid)
    user_message = "Cannot start: install agy and check PATH."
    reason = "Antigravity executable is unavailable; install agy and check PATH"
    try:
        executable = shutil.which("agy", path=request.environment.get("PATH", ""))
        if executable is None:
            raise ValueError
        executable = Path(executable)
        if not executable.is_absolute():
            raise ValueError
        executable = native.selected_executable(executable)
        user_message = "Cannot switch: the selected profile could not be verified. Check its setup."
        reason = "Antigravity requires a canonical absolute native HOME"
        home = Path(request.environment["HOME"])
        if not home.is_absolute() or home.resolve() != home:
            raise ValueError
        reason = "Antigravity selected target could not be verified"
        target = runtime.selected(request.launch_directory, request.environment)
        reason = (
            "Antigravity native profile is not initialized; "
            "start agy normally before importing history"
        )
        user_message = "Before switching, open Antigravity once to initialize its profile."
        profile = home / ".gemini/antigravity-cli"
        if profile.resolve() != profile or not (profile / "conversation_summaries.db").is_file():
            raise ValueError
        user_message = "Cannot switch: the destination changed. Check its history before retrying."
        reason = "Antigravity destination import receipt already exists"
        if os.path.lexists(
            read_context.receipt_path(
                NativeSession("antigravity", sid, request.launch_directory), home
            )
        ):
            raise ValueError
        reason = (
            "Antigravity destination profile inactivity could not be verified; "
            "close its native sessions"
        )
        user_message = (
            "Cannot switch: profile use could not be verified. "
            "Check other sessions before retrying."
        )
        runtime.require_inactive_profile(target, home, executable=executable, budget=budget)
        # Validate representable selection before any publication can start.
        user_message = "Cannot switch: this history cannot be imported. Use --verbose for details."
        reason = "Antigravity destination history selection could not be represented"
        selection.render(data, sid, trajectory, request.launch_directory, stamp)
        budget.remaining()
    except (OSError, ValueError, TypeError, KeyError, GitHarnessError) as error:
        if isinstance(error, GitHarnessError) and error.user_message:
            user_message = error.user_message
            reason += ": " + str(error)
        return Unsupported(Capability.WRITE_HISTORY, reason, user_message)
    try:
        selection.publish_inactive(
            profile,
            data,
            sid,
            trajectory,
            request.launch_directory,
            stamp,
            budget.remaining(),
            lambda: runtime.require_inactive_profile(
                target, home, executable=executable, budget=budget
            ),
        )
        session = NativeSession("antigravity", sid, request.launch_directory)
        session = replace(
            session,
            history_context=read_context.encode(session, home),
        )
        read_context.publish(session, home, executable, target, projection, snapshot.cursor)
        result = storage.read(ReadHistoryRequest(session, budget.remaining()))
        if result.projection != projection or result.cursor != snapshot.cursor:
            raise HistoryConflict("Antigravity import readback differs from its projection")
        runtime.require_inactive_profile(target, home, executable=executable, budget=budget)
        budget.remaining()
    except (OSError, ValueError, TypeError, GitHarnessError) as error:
        with suppress(Exception):
            diagnostics.warn_exception("warning: Antigravity native import unverified", error)
        raise GitHarnessError(
            "native_import_uncertain",
            "Antigravity native import outcome is unverified; do not retry",
            ExitCode.UNCERTAIN,
        ) from error
    return WriteHistoryResult(result.session, projection, True, losses)
