"""One native queue attempt bracketed by actual selected-root observations."""

from pathlib import Path

import psutil

from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...runtime import Budget
from ...session import process_alive
from .api import APIError
from .witness import current, native_client, reference


def send(request):
    uncertain = DeliveryResult(
        DeliveryStatus.UNCERTAIN, "OpenCode native admission is unverified", "native"
    )
    try:
        budget = Budget(request.timeout)
        native = request.session
        if native.owner is None or native.owner != request.expected_owner:
            return uncertain
        value, _ = reference(native)
        target = (
            request.registration_path.resolve()
            if request.registration_path is not None
            else Path(value["target"])
        )
        before = current(native, budget.remaining(), target=target)
        if before["state"] != "root" or before["session_id"] != native.session_id:
            return uncertain
        client, backend = native_client(native)
        result = client.queue(
            native.session_id, native.launch_directory, request.message, budget.remaining()
        )
        if result.status is DeliveryStatus.ACCEPTED:
            return result
        after = current(native, budget.remaining(), target=target)
        if process_alive(backend) is not True or after != before:
            return uncertain
        budget.remaining()
        return result
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        APIError,
        psutil.Error,
        GitHarnessError,
        RecursionError,
        OverflowError,
    ):
        return uncertain
