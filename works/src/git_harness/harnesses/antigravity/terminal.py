"""Pinned Native composer comparison; shared tmux still owns all input operations."""

import re
import subprocess
import unicodedata

import psutil

from ...activation import Budget
from ...errors import GitHarnessError
from ...tmux import TmuxTransport
from ..base import Activity

_SGR = re.compile(r"\x1b\[[0-9;:]*m")
_FOOTER = r"(?:accept-edits · )?Gemini 3\.1 Pro · low"
_GEOMETRY = " ".join(
    "#{" + name + "}"
    for name in ("pane_width", "pane_height", "cursor_x", "cursor_y", "cursor_flag", "alternate_on")
)


def _width(text):
    if any(unicodedata.category(char)[0] in {"C", "M"} for char in text):
        return None
    return sum(2 if unicodedata.east_asian_width(char) in {"W", "F"} else 1 for char in text)


def matches(plain, styled, geometry, expected=None):
    """Compare the entire final input rectangle, cursor and normal footer.

    Unsupported themes, sizes, wrapping and hidden/ambiguous characters stay
    unknown. Historical prompts are not the active composer. Native idle alone
    is insufficient: the actual permission popup can also report idle.
    """
    if not isinstance(expected, str) and expected is not None:
        return False
    width, height, x, y, visible, alternate = geometry
    if (width, height, visible, alternate) != (120, 40, 1, 0):
        return False
    text = "" if expected is None else expected
    if len(text) > width * height:
        return False
    parts = text.split("\n")
    widths = [_width(part) for part in parts]
    if any(value is None or value + 2 >= width for value in widths):
        return False
    # Capture trims spaces; only the final line's cursor can prove their count.
    if any(part.endswith(" ") for part in parts[:-1]):
        return False
    rows, styles = plain.splitlines(), styled.splitlines()
    start = y - len(parts) + 1
    if (
        len(rows) != height
        or len(styles) != height
        or start < 1
        or y + 4 >= height
        or x != 2 + widths[-1]
        or _SGR.sub("", styled) != plain
        or not styles[start].startswith("\x1b[94m>\x1b[39m")
        or rows[start - 1] != "─" * width
        or rows[y + 1] != "─" * width
    ):
        return False
    rendered = ["> " + parts[0], *["  " + part for part in parts[1:]]]
    if rows[start : y + 1] != [line.rstrip(" ") for line in rendered]:
        return False
    left = r"\? for shortcuts" if not text else ""
    return (
        re.fullmatch(left + r" +" + _FOOTER, rows[y + 2]) is not None
        and not rows[y + 3]
        and not rows[y + 4].lstrip().startswith((">", "❯", "›"))
        and all(not line for line in rows[y + 5 :])
    )


def safe_input(request, before, transport=None):
    """Read a pane-bound candidate; Adapter rechecks current Native afterward."""
    if before.available is not True or before.status != Activity.IDLE:
        return False
    transport = transport or TmuxTransport()
    try:
        budget = Budget(request.timeout)
        endpoint = transport._pane(request.session, budget.remaining())
        if endpoint is None:
            return False
        pane, socket = endpoint
        arguments = ["display-message", "-p", "-t", pane, _GEOMETRY]
        geometry = transport._run(socket, arguments, budget.remaining())
        plain = transport._run(socket, ["capture-pane", "-p", "-t", pane], budget.remaining())
        styled = transport._run(
            socket, ["capture-pane", "-p", "-e", "-t", pane], budget.remaining()
        )
        repeated = transport._run(socket, ["capture-pane", "-p", "-t", pane], budget.remaining())
        if (
            len(plain.encode()) > 65536
            or len(styled.encode()) > 131072
            or plain != repeated
            or geometry != transport._run(socket, arguments, budget.remaining())
            or transport._pane(request.session, budget.remaining()) != endpoint
        ):
            return False
        values = geometry.split()
        return (
            len(values) == 6
            and all(value.isascii() and value.isdecimal() for value in values)
            and matches(plain, styled, tuple(map(int, values)), request.expected_input)
        )
    except (
        OSError,
        ValueError,
        TypeError,
        IndexError,
        psutil.Error,
        subprocess.SubprocessError,
        GitHarnessError,
    ):
        return False
