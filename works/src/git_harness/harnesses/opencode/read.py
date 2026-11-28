"""Read a stable native prefix only through its captured live backend."""

from pathlib import Path

import psutil

from ...activation import Budget, namespace
from ...errors import ExitCode, GitHarnessError
from ...session import local_boot, process_alive
from ..base import ReadHistoryResult
from .api import APIError
from .witness import native_client


def read(request):
    native = request.session
    try:
        budget = Budget(request.timeout)
        enrolled = native.enrollment
        key = enrolled.owner.key
        if (
            native.harness != "opencode"
            or key.harness != native.harness
            or key.session_id != native.session_id
            or Path(key.launch_directory) != native.launch_directory.resolve()
            or key.boot != local_boot()
            or key.namespace != namespace()
        ):
            raise ValueError("native history context differs")
        client, backend = native_client(enrolled)
        snapshot = client.export(
            native.session_id, native.launch_directory, budget.remaining(), cursor=request.cursor
        )
        if process_alive(backend) is not True:
            raise ValueError("native history backend changed")
        budget.remaining()
    except (OSError, ValueError, TypeError, AttributeError, psutil.Error, APIError) as error:
        # A transport error or HTTP404 is not an attestation of missing history.
        raise GitHarnessError(
            "native_history_unavailable",
            "OpenCode history context or export is unverified",
            ExitCode.UNCERTAIN,
        ) from error
    return ReadHistoryResult(native, snapshot.events, snapshot.cursor, losses=snapshot.losses)
