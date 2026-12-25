"""Shared delivery outcomes; routing implementation follows in TASK-004."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from .errors import ExitCode
from .session import RuntimeOwner, Target

if TYPE_CHECKING:
    from .harnesses.base import Harness
    from .session import NativeSession
    from .tmux import TmuxTransport


class DeliveryStatus(StrEnum):
    ACCEPTED = "accepted"
    UNAVAILABLE = "unavailable"
    UNSUPPORTED = "unsupported"
    DEFERRED = "deferred"
    UNCERTAIN = "uncertain"


@dataclass(frozen=True)
class DeliveryResult:
    status: DeliveryStatus
    reason: str
    transport: str | None = None
    user_message: str | None = None


def delivery_exit(status: DeliveryStatus) -> ExitCode:
    return {
        DeliveryStatus.ACCEPTED: ExitCode.SUCCESS,
        DeliveryStatus.UNAVAILABLE: ExitCode.UNAVAILABLE,
        DeliveryStatus.UNSUPPORTED: ExitCode.UNSUPPORTED,
        DeliveryStatus.DEFERRED: ExitCode.UNAVAILABLE,
        DeliveryStatus.UNCERTAIN: ExitCode.UNCERTAIN,
    }[status]


def message_payload(text: str, sender: Target | None = None) -> str:
    """Validate sender before delivery; routing information is not authentication."""
    import json

    from .session import invalid, read_registration

    if not text.strip() or "\0" in text:
        raise invalid("message must be nonempty and contain no NUL")
    if sender is None:
        return text
    read_registration(sender)
    return json.dumps({"from": str(sender.path), "message": text}, ensure_ascii=False)


def deliver(
    target: Target,
    message: str,
    adapters: Mapping[str, "Harness"],
    timeout: float,
    *,
    expected_owner: RuntimeOwner | None = None,
    expected_session: "NativeSession | None" = None,
    fallback: "TmuxTransport | None" = None,
) -> DeliveryResult:
    """Capture Native association, then perform one submission without a target lock."""
    import subprocess

    from .errors import GitHarnessError
    from .harnesses.base import Activity, Capability, ProbeRequest, SendRequest, Unsupported
    from .runtime import Budget
    from .session import (
        current_session,
        process_alive,
        read_registration,
        same_native_recipient,
        same_registration,
    )
    from .tmux import TmuxTransport

    budget = Budget(timeout)
    data = read_registration(target)
    if "session_id" not in data[data["harness"]]:
        return DeliveryResult(
            DeliveryStatus.UNAVAILABLE, "Native has not selected a conversation",
            user_message="Message not sent: Native has not selected a conversation.",
        )
    adapter = adapters.get(data["harness"])
    if adapter is None:
        return DeliveryResult(DeliveryStatus.UNSUPPORTED, "selected harness is unsupported")
    try:
        native = current_session(target, adapters, budget.remaining(), data=data)
    except (OSError, ValueError, TypeError, GitHarnessError):
        return DeliveryResult(DeliveryStatus.UNCERTAIN, "current Native association is unavailable")
    owner = native.owner
    if expected_session is not None and not same_native_recipient(native, expected_session):
        return DeliveryResult(DeliveryStatus.UNAVAILABLE, "captured Native recipient changed")
    if expected_owner is not None and (
        expected_owner.agent_id != owner.agent_id or expected_owner.process != owner.process
    ):
        return DeliveryResult(DeliveryStatus.UNAVAILABLE, "current Native process changed")

    def verify(expected_input: str | None = None):
        current = read_registration(target)
        if not same_registration(current, data) or process_alive(owner.process) is not True:
            return None
        result = adapter.probe(
            ProbeRequest(native, budget.remaining(), expected_input, registration_path=target.path)
        )
        return None if isinstance(result, Unsupported) else result

    try:
        state = verify()
    except (OSError, ValueError, TypeError, GitHarnessError, subprocess.SubprocessError):
        state = None
    if state is None or state.available is None:
        return DeliveryResult(
            DeliveryStatus.UNCERTAIN,
            "session availability is unknown",
        )
    if state.available is False:
        return DeliveryResult(
            DeliveryStatus.UNAVAILABLE,
            "session is offline",
            user_message=(
                "Message not sent: the agent is offline. Start it in the target directory."
            ),
        )
    if state.status != Activity.IDLE and not state.safe_queue:
        return DeliveryResult(
            DeliveryStatus.DEFERRED,
            f"session cannot safely accept input ({state.status}): {state.reason}",
            user_message=(
                "Message not sent: the agent is busy. Wait for it to finish."
                if state.status == Activity.BUSY
                else (
                    "Message not sent: the agent connection could not be verified. "
                    "Check the conversation."
                )
                if state.status == Activity.UNKNOWN
                else (
                    "Message not sent: the agent is not ready for input. "
                    "Check the conversation."
                )
            ),
        )
    if Capability.SEND in adapter.capabilities.supported:
        try:
            if (
                not same_registration(read_registration(target), data)
                or process_alive(owner.process) is not True
            ):
                return DeliveryResult(DeliveryStatus.UNAVAILABLE, "selected Native session changed")
            result = adapter.send(
                SendRequest(native, message, budget.remaining(), owner, target.path)
            )
        except (OSError, GitHarnessError, subprocess.SubprocessError):
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN, "native admission is uncertain", "native"
            )
        if isinstance(result, Unsupported):
            return DeliveryResult(
                DeliveryStatus.UNSUPPORTED, result.reason, "native", result.user_message
            )
        return result
    result = DeliveryResult(
        DeliveryStatus.UNSUPPORTED, "selected harness has no native send capability"
    )
    if "tmux" not in data:
        return result
    transport = fallback or TmuxTransport()
    return transport.send(native, message, budget.remaining(), verify)
