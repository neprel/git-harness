"""Fresh verified import into an initialized inactive Native profile; Core owns intent."""

import hashlib
import os
import shutil
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from ...activation import Budget
from ...errors import ExitCode, GitHarnessError
from ...history import HistoryConflict, _boundary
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
    try:
        executable = shutil.which("agy", path=request.environment.get("PATH", ""))
        if executable is None:
            raise ValueError
        executable = Path(executable)
        if not executable.is_absolute():
            raise ValueError
        executable = executable.resolve(strict=True)
        with executable.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != native.PIN:
                raise ValueError
        home = Path(request.environment["HOME"])
        if not home.is_absolute() or home.resolve() != home:
            raise ValueError
        target = runtime.selected(request.launch_directory, request.environment)
        profile = home / ".gemini/antigravity-cli"
        if profile.resolve() != profile or not (profile / "conversation_summaries.db").is_file():
            raise ValueError
        if os.path.lexists(
            read_context.receipt_path(
                NativeSession("antigravity", sid, request.launch_directory), home
            )
        ):
            raise ValueError
        runtime.require_inactive_profile(target, home, executable=executable, budget=budget)
        # Validate representable selection before any publication can start.
        selection.render(data, sid, trajectory, request.launch_directory, stamp)
        budget.remaining()
    except (OSError, ValueError, TypeError, KeyError, GitHarnessError):
        return Unsupported(
            Capability.WRITE_HISTORY, "Antigravity initialized inactive destination is unverified"
        )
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
        raise GitHarnessError(
            "native_import_uncertain",
            "Antigravity native import outcome is unverified; do not retry",
            ExitCode.UNCERTAIN,
        ) from error
    return WriteHistoryResult(result.session, projection, True, losses)
