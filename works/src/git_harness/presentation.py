"""Short human text from known outcomes; structured diagnostics remain unchanged."""

from .delivery import DeliveryStatus
from .errors import ExitCode


def delivery_message(result):
    if result.status == DeliveryStatus.ACCEPTED:
        return "Message sent."
    if result.status == DeliveryStatus.UNCERTAIN:
        return "Message status unknown."
    if result.user_message:
        return result.user_message
    if result.status == DeliveryStatus.UNAVAILABLE:
        return "Cannot send: session unavailable."
    if result.status == DeliveryStatus.UNSUPPORTED:
        return "Cannot send: messaging unavailable."
    return "Cannot send: agent not ready."


def error_message(error):
    if error.user_message:
        return error.user_message
    if error.exit_code == ExitCode.INVALID:
        return "Invalid arguments or configuration."
    if error.exit_code == ExitCode.UNAVAILABLE:
        return "Session unavailable."
    if error.exit_code == ExitCode.UNSUPPORTED:
        return "Operation unsupported."
    if error.exit_code == ExitCode.UNCERTAIN:
        return "Operation status unknown."
    if error.exit_code == ExitCode.CONFLICT:
        return "Cannot continue: session or history conflict."
    return "Operation failed."


def worker_message(kind, name, identifier, *, existing=False):
    label = kind.removesuffix("s").capitalize()
    if existing:
        return f"{label} {name or identifier} already running ({identifier})."
    selected = f": {name}" if name else ""
    return f"{label} initialized{selected} ({identifier})."


def sync_message(count):
    noun = "event" if count == 1 else "events"
    return f"History synchronized. Added {count} {noun}."
