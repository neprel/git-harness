"""One native queue attempt between fresh checks of the exact immutable view.

The common delivery service holds the target lock. Monotonic view retirement
makes matching current observations bracket the native call. A lost/changed
post-observation or ambiguous native receipt never reports accepted or retries.
"""

import uuid

import psutil

from ...activation import ActivationState, Budget, EnrollmentRequest, runtime_owner
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...session import process_alive
from .api import APIError
from .witness import native_client, reference, verify


def send(request):
    uncertain = DeliveryResult(
        DeliveryStatus.UNCERTAIN, "OpenCode native admission is unverified", "native"
    )
    try:
        budget = Budget(request.timeout)
        native = request.session
        enrolled = native.enrollment
        reference(enrolled)  # Validate complete typed enrollment and captured native metadata.
        key = enrolled.owner.key
        if (
            native.owner != request.expected_owner
            or request.expected_owner != runtime_owner(enrolled)
            or (native.harness, native.session_id, str(native.launch_directory))
            != (key.harness, key.session_id, key.launch_directory)
        ):
            return uncertain
        client, backend = native_client(enrolled)

        def current():
            return (
                verify(EnrollmentRequest(enrolled, uuid.uuid4().hex, budget.remaining())).state
                == ActivationState.CURRENT
            )

        if not current():
            return uncertain
        result = client.queue(
            key.session_id, native.launch_directory, request.message, budget.remaining()
        )
        if process_alive(backend) is not True or not current():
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
