"""Public source-verified cancel label; never infer a default/Enter/Escape action."""

import re

from approval_fixture import COMMAND
from foreground_oracle import composer_candidate as default_candidate
from right_probe import paste_active

MODE_HINT = "> Accept-edits mode: file edits auto-approved (shift+tab to cycle)"


def input_frame(frame):
    # Exact public line observed in42fec/d927, not a general approval filter.
    # This is the untouched EMPTY input placeholder, not a separate prompt.
    # Preserve the prompt and physical row indices for the cursor/readback checks.
    return "\n".join("> " if line == MODE_HINT else line for line in frame.splitlines())


def composer_candidate(frame):
    return default_candidate(input_frame(frame))


def composer(frame, cursor, output, expected=""):
    normalized = input_frame(frame)
    if not composer_candidate(frame) or not paste_active(output):
        return False
    rows = normalized.splitlines()
    x, y = cursor
    literal = "> " + expected
    return (
        0 <= y < len(rows)
        and rows[y].rstrip() == literal.rstrip()
        and x in ((0, len(literal)) if expected else (2,))
        and sum(bool(re.match(r"^>(?: |$)", row)) for row in rows) == 1
        and not (not expected and "TASK026_NATIVE_CONTEXT_" in normalized)
    )


def dialog(frame, command=COMMAND):
    if command not in frame:
        return None
    variants = [
        ("Do you want to proceed?", "Yes, proceed"),
        ("Requesting permission for:", "Yes, run command"),
    ]
    active = [yes for header, yes in variants if header in frame]
    if len(active) != 1:
        return None
    choices = []
    for line in frame.splitlines():
        match = re.fullmatch(
            r"\s*(?:[>❯›]\s*)?([1-8])\.\s+(Yes, proceed|Yes, run command|No, cancel)\s*",
            line,
        )
        if match:
            choices.append((match[1], match[2]))
    yes = [key for key, label in choices if label == active[0]]
    no = [key for key, label in choices if label == "No, cancel"]
    if len(yes) != 1 or len(no) != 1 or yes == no:
        return None
    return {"cancel_digit": no[0], "approve_digit": yes[0], "command_exact": True}
