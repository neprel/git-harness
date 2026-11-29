"""Shared delivery outcomes; routing implementation follows in TASK-004."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from .errors import ExitCode
from .session import RuntimeOwner, Target

if TYPE_CHECKING:
    from .activation import Enrollment
    from .harnesses.base import Harness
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
    expected_enrollment: "Enrollment | None" = None,
    fallback: "TmuxTransport | None" = None,
) -> DeliveryResult:
    """Serialize against registration changes; never retry uncertain admission."""
    import subprocess

    from .harnesses.base import Activity, ProbeRequest, SendRequest, Unsupported
    from .session import mutation_lock, native_session, read_registration, registered_owner
    from .tmux import TmuxTransport

    with mutation_lock(target, timeout):
        data = read_registration(target)
        owner, alive = registered_owner(target, data)
        if alive is False:
            return DeliveryResult(DeliveryStatus.UNAVAILABLE, "registered runtime is obsolete")
        if owner is None or alive is not True:
            return DeliveryResult(DeliveryStatus.UNCERTAIN, "runtime ownership is unverified")
        if expected_owner is not None and owner != expected_owner:
            return DeliveryResult(DeliveryStatus.UNAVAILABLE, "registered runtime changed")
        adapter = adapters.get(data["harness"])
        if adapter is None:
            return DeliveryResult(DeliveryStatus.UNSUPPORTED, "selected harness is unsupported")
        native = native_session(target, data, owner)
        if (
            expected_enrollment is not None
            and native.enrollment != expected_enrollment
            or expected_owner is not None
            and native.enrollment is not None
            and expected_enrollment is None
        ):
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN, "expected activation binding is missing or changed"
            )

        def verify(expected_input: str | None = None):
            current = read_registration(target)
            actual, live = registered_owner(target, current)
            if current != data or actual != owner or live is not True:
                return None
            from .activation import require_current
            from .errors import GitHarnessError

            try:
                if require_current(target, current, adapter, timeout) != native.enrollment:
                    return None
            except GitHarnessError:
                return None
            result = adapter.probe(
                ProbeRequest(native, timeout, expected_input, registration_path=target.path)
            )
            return None if isinstance(result, Unsupported) else result

        try:
            state = verify()
        except (OSError, subprocess.SubprocessError):
            state = None
        if state is None or state.available is None:
            return DeliveryResult(DeliveryStatus.UNCERTAIN, "session availability is unknown")
        if state.available is False:
            return DeliveryResult(DeliveryStatus.UNAVAILABLE, "session is offline")
        if state.status != Activity.IDLE and not state.safe_queue:
            return DeliveryResult(DeliveryStatus.DEFERRED, "session cannot safely accept input")
        try:
            result = adapter.send(SendRequest(native, message, timeout, owner))
        except (OSError, subprocess.SubprocessError):
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN, "native admission is uncertain", "native"
            )
        if isinstance(result, Unsupported):
            result = DeliveryResult(DeliveryStatus.UNSUPPORTED, result.reason, "native")
        if result.status not in {DeliveryStatus.UNAVAILABLE, DeliveryStatus.UNSUPPORTED}:
            return result
        if "tmux" not in data:
            return result
        transport = fallback or TmuxTransport()
        return transport.send(native, message, timeout, verify)
