"""Fresh official imports with verified readback and durable opaque context."""

import uuid

import psutil

from ...activation import Budget
from ...errors import ExitCode, GitHarnessError
from ...history import HistoryConflict
from ...session import NativeSession
from ..base import Capability, Unsupported, WriteHistoryResult
from . import origin, read_context
from .api import APIError
from .history import serialize


def write(request):
    if request.dry_run:
        return Unsupported(
            Capability.WRITE_HISTORY, "OpenCode import preview is handled by shared history"
        )
    budget = Budget(request.timeout)
    session_id = "ses_" + uuid.uuid4().hex
    # Validate/convert before any native operation. Never rewrite a saved ID.
    try:
        payload, losses = serialize(request.events, session_id, request.launch_directory)
    except HistoryConflict:
        return Unsupported(
            Capability.WRITE_HISTORY, "OpenCode cannot represent this portable projection"
        )
    try:
        selected, client, backend = origin.destination(request.environment)
    except (OSError, ValueError, TypeError, KeyError, psutil.Error, APIError):
        # No API write has been attempted. The common importer can retire its
        # intent on this defined unsupported result; it must not start a service.
        budget.remaining()
        return Unsupported(
            Capability.WRITE_HISTORY, "OpenCode import needs a verified running managed destination"
        )
    try:
        snapshot = client.import_history(payload, request.launch_directory, budget.remaining())
        origin.recheck(selected, backend, client)
        budget.remaining()
        context = read_context.encode(
            selected,
            request.launch_directory,
            backend=backend,
            imported_cursor=snapshot.cursor,
            projection=request.projection,
        )
    except (OSError, ValueError, TypeError, KeyError, psutil.Error, APIError) as error:
        # A write/readback error can leave an orphan. No retry, delete or fallback.
        raise GitHarnessError(
            "native_import_uncertain",
            "OpenCode import outcome or readback is unverified",
            ExitCode.UNCERTAIN,
        ) from error
    return WriteHistoryResult(
        NativeSession("opencode", session_id, request.launch_directory, history_context=context),
        request.projection,
        True,
        losses,
    )
