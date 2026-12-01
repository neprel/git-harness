"""Public source-verified cancel label; never infer a default/Enter/Escape action."""

import re

from approval_fixture import COMMAND


def dialog(frame):
    if COMMAND not in frame or "Do you want to proceed?" not in frame:
        return None
    choices = []
    for line in frame.splitlines():
        match = re.fullmatch(r"\s*(?:[>❯›]\s*)?([1-8])\.\s+(Yes, proceed|No, cancel)\s*", line)
        if match:
            choices.append((match[1], match[2]))
    yes = [key for key, label in choices if label == "Yes, proceed"]
    no = [key for key, label in choices if label == "No, cancel"]
    if len(yes) != 1 or len(no) != 1 or yes == no:
        return None
    return {"cancel_digit": no[0], "approve_digit": yes[0], "command_exact": True}
