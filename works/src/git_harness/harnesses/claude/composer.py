"""Private Claude visible-input matcher, not a safe-terminal attestation.

Recognize only the pinned ordinary120x40 layout retained in the receiver probes.
No native identity, activation, modal absence or delivery authority is conferred.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class VisibleInput:
    text: str


_FOOTERS = frozenset(
    {
        "  ⏸ manual mode on · ? for shortcuts · ← for agents",
        "  ⏸ manual mode on · ? for shortcuts",
        "  ⏸ manual mode on",
        "  Press Ctrl-C again to exit",
    }
)


def match_visible(text, width, height, cursor_x, cursor_y, expected_input=None):
    """Return exact visible text at its end cursor, or unknown (None).

    Unsupported layouts/text remain unknown; this does not define public input
    restrictions. Prompt NBSP is structural; never normalize message whitespace.
    """
    if (
        not isinstance(text, str)
        or any(type(value) is not int for value in (width, height, cursor_x, cursor_y))
        or (width, height) != (120, 40)
        or not (0 <= cursor_x < width and 0 <= cursor_y < height)
        or expected_input is not None
        and not isinstance(expected_input, str)
    ):
        return None
    expected = "" if expected_input is None else expected_input
    if any(ord(char) < 32 and char != "\n" or ord(char) == 127 for char in expected):
        return None
    parts = expected.split("\n")
    # Only the observed ASCII ending permits a cell-coordinate comparison here.
    # CJK is retained literally in earlier rows; no general width table is guessed.
    if not parts[-1].isascii():
        return None
    lines = text.splitlines()
    lower = height - 2
    upper = lower - len(parts) - 1
    if (
        len(lines) != height
        or upper < 0
        or lines[lower] != "─" * width
        or lines[upper] != "─" * width
        or lines[-1] not in _FOOTERS
        or cursor_y != lower - 1
        or cursor_x != 2 + len(parts[-1])
    ):
        return None
    rendered = ["❯\u00a0" + parts[0], *["  " + part for part in parts[1:]]]
    if lines[upper + 1 : lower] != rendered:
        return None
    return VisibleInput(expected)
