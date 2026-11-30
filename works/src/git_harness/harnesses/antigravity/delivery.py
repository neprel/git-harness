"""Native receipt translation for the future adapter; no terminal fallback.

Current conversation/activation selection remains the adapter/Core caller's
responsibility. This component does not establish busy queuing or current-ID
ownership from a successful receipt for an arbitrary saved conversation.
"""

from ...delivery import DeliveryResult, DeliveryStatus
from ..base import Capability, Unsupported
from . import native


def send_configured(request):
    outcome = native.send_configured(
        request.session, request.message, request.expected_owner, request.timeout
    )
    if not outcome.started:
        return DeliveryResult(
            DeliveryStatus.UNAVAILABLE, "Antigravity current native model is unverified", "native"
        )
    if outcome.confirmed:
        return DeliveryResult(
            DeliveryStatus.ACCEPTED,
            "Antigravity current-model native request confirmed admission",
            "native",
        )
    return DeliveryResult(
        DeliveryStatus.UNCERTAIN, "Antigravity native admission is unconfirmed", "native"
    )


def send(request):
    if not native.SUPPORTED:
        return Unsupported(Capability.SEND, "Antigravity native platform is unverified")
    if request.session.owner != request.expected_owner:
        return DeliveryResult(DeliveryStatus.UNAVAILABLE, "Antigravity owner changed", "native")
    outcome = native.invoke(
        request.session,
        "send-message",
        request.timeout,
        message=request.message,
        expected_owner=request.expected_owner,
    )
    if not outcome.started:
        return DeliveryResult(
            DeliveryStatus.UNAVAILABLE, "Antigravity native client did not start", "native"
        )
    response = outcome.response
    receipt = response.get("sendMessage") if isinstance(response, dict) else None
    if (
        outcome.ok
        and isinstance(receipt, dict)
        and receipt.get("recipientId") == request.session.session_id
        and receipt.get("content") == request.message
    ):
        return DeliveryResult(
            DeliveryStatus.ACCEPTED, "Antigravity native recipient confirmed admission", "native"
        )
    # A child can admit input before a timeout, error or malformed/mismatched
    # confirmation. Never classify these as definite non-delivery for fallback.
    return DeliveryResult(
        DeliveryStatus.UNCERTAIN, "Antigravity native admission is unconfirmed", "native"
    )
