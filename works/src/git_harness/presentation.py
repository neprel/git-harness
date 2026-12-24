"""Short human text from known outcomes; structured diagnostics remain unchanged."""

from .delivery import DeliveryStatus
from .errors import ExitCode


def delivery_message(result):
    if result.status == DeliveryStatus.ACCEPTED:
        return "Message sent."
    if result.status == DeliveryStatus.UNCERTAIN:
        return "Delivery not confirmed. Check the conversation before retrying."
    if result.user_message:
        return result.user_message
    if result.status == DeliveryStatus.UNAVAILABLE:
        return "Message not sent: the agent is unavailable. Check that it is running and connected."
    if result.status == DeliveryStatus.UNSUPPORTED:
        return "Message not sent: messaging is not enabled for this session. Check its setup."
    return "Message not sent: the agent is not ready for input. Check the conversation."


def error_message(error):
    if error.user_message:
        return error.user_message
    if error.exit_code == ExitCode.INVALID:
        return "Cannot continue: check the arguments and configuration. Use --verbose for details."
    if error.exit_code == ExitCode.UNAVAILABLE:
        return "The agent is unavailable. Check that it is running and connected."
    if error.exit_code == ExitCode.UNSUPPORTED:
        return "This operation is unavailable for the current session. Check its setup."
    if error.exit_code == ExitCode.UNCERTAIN:
        return "Operation not confirmed. Check the current state before retrying."
    if error.exit_code == ExitCode.CONFLICT:
        return "Cannot continue safely. Check the session and saved history before retrying."
    return "Operation failed. Use --verbose for details."
