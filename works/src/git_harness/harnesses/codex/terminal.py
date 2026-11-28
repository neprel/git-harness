"""Conservative visible-input matching for the pinned Codex inline TUI.

Layout checked against 0.165.0 source 360319d8 and retained native pane captures.
No native code copied. This parses presentation only: it does not verify the OS
owner, a modal-free application, attachments, or an activation lifetime. It must
not by itself authorize input or set ProbeResult.safe_terminal.
"""

import re
import unicodedata
from dataclasses import dataclass

from ...history import HistoryConflict
from ..base import ProbeRequest
from .history import session_id

_SGR = re.compile(r"\x1b\[([0-9;]*)m")
_PLACEHOLDER = "Ask Codex to do anything"
_FOOTER = re.compile(
    r"  ([0-9a-f-]{36}) · Ready(?: · ← for agents)?"
    r"(?: +⚠ [1-9][0-9]* warnings? · f2 to view)?"
)


@dataclass(frozen=True)
class Snapshot:
    """One caller-supplied plain/styled capture and its pane geometry."""

    text: str
    styled: str
    columns: int
    rows: int
    cursor_x: int
    cursor_y: int
    cursor_visible: bool
    in_mode: bool = False
    input_off: bool = False
    dead: bool = False
    alternate: bool = False


@dataclass(frozen=True)
class VisibleInput:
    """A matching visible line; no ownership, modality or delivery attestation."""

    session_id: str
    text: str
    row: int


def _width(text):
    width = 0
    for char in text:
        # Grapheme editing, invisible formats and ambiguous hidden cells need a
        # native proof. The retained noncombining Unicode case is supported.
        if unicodedata.category(char)[0] in {"C", "M"}:
            return None
        width += 2 if unicodedata.east_asian_width(char) in {"W", "F"} else 1
    return width


def _styles(styled):
    """Decode capture-pane SGR only, rejecting other terminal controls."""
    rows, attributes = [], set()
    for line in styled.splitlines():
        cells, offset = [], 0
        while offset < len(line):
            if line[offset] != "\x1b":
                char = line[offset]
                if _width(char) is None:
                    return None
                cells.append((char, frozenset(attributes)))
                offset += 1
                continue
            match = _SGR.match(line, offset)
            if match is None:
                return None
            try:
                codes = [int(value or "0") for value in match[1].split(";")]
            except ValueError:
                return None
            index = 0
            while index < len(codes):
                code = codes[index]
                if code == 0:
                    attributes.clear()
                elif 1 <= code <= 9:
                    attributes.add(code)
                elif code == 22:
                    attributes.difference_update({1, 2})
                elif code in {23, 24, 25, 27, 28, 29}:
                    attributes.difference_update({code - 20, 6} if code == 25 else {code - 20})
                elif code in {38, 48}:
                    remaining = codes[index + 1 :]
                    count = 2 if remaining and remaining[0] == 5 else 4
                    if (
                        len(remaining) < count
                        or remaining[0] not in {2, 5}
                        or any(not 0 <= value <= 255 for value in remaining[1:count])
                    ):
                        return None
                    index += count
                elif code not in {
                    *range(30, 38),
                    39,
                    *range(40, 48),
                    49,
                    *range(90, 98),
                    *range(100, 108),
                }:
                    return None
                index += 1
            offset = match.end()
        rows.append(cells)
    return rows


def match_input(snapshot: Snapshot, request: ProbeRequest) -> VisibleInput | None:
    """Match empty/exact expected_input in the observed simple single-line layout.

    Unknown geometry, styling, input and footer states return None. A positive
    result covers the visible line only. The caller still needs independent OS,
    session, modal and native-runtime checks before any availability or delivery
    decision; the public Codex adapter does not use this component yet.
    """
    numbers = (snapshot.columns, snapshot.rows, snapshot.cursor_x, snapshot.cursor_y)
    flags = (
        snapshot.cursor_visible,
        snapshot.in_mode,
        snapshot.input_off,
        snapshot.dead,
        snapshot.alternate,
    )
    if (
        any(type(value) is not int for value in numbers)
        or any(type(value) is not bool for value in flags)
        or snapshot.columns <= 0
        or snapshot.rows <= 0
        or not 0 <= snapshot.cursor_x < snapshot.columns
        or not 0 <= snapshot.cursor_y < snapshot.rows
        or not snapshot.cursor_visible
        or any(flags[1:])
        or not isinstance(snapshot.text, str)
        or not isinstance(snapshot.styled, str)
        or request.session.harness != "codex"
    ):
        return None
    try:
        sid = session_id(request.session.session_id)
    except HistoryConflict:
        return None
    expected = "" if request.expected_input is None else request.expected_input
    if not isinstance(expected, str) or _width(expected) is None:
        return None
    # These native command/shell modes are outside this observed text layout.
    if expected.startswith(("/", "!")):
        return None
    rows, styled = snapshot.text.splitlines(), _styles(snapshot.styled)
    if styled is None or len(rows) != snapshot.rows or len(styled) != snapshot.rows:
        return None
    for text, cells in zip(rows, styled, strict=True):
        width = _width(text)
        if width is None or width > snapshot.columns or "".join(c[0] for c in cells) != text:
            return None
    last = len(rows) - 1
    while last >= 0 and not rows[last].strip():
        last -= 1
    row, footer_row = snapshot.cursor_y, snapshot.cursor_y + 2
    if row < 1 or last != footer_row or rows[row - 1].strip() or rows[row + 1].strip():
        return None
    footer = _FOOTER.fullmatch(rows[footer_row])
    if footer is None or footer[1] != sid:
        return None
    cells = styled[row]
    if len(cells) < 2 or cells[0] != ("›", frozenset({1})) or cells[1][0] != " ":
        return None
    if expected:
        if (
            rows[row] != "› " + expected
            or any(attributes for _, attributes in cells[2:])
            or snapshot.cursor_x != 2 + _width(expected)
        ):
            return None
    elif (
        rows[row] != "› " + _PLACEHOLDER
        or any(attributes != frozenset({2}) for _, attributes in cells[2:])
        or snapshot.cursor_x != 2
    ):
        return None
    return VisibleInput(sid, expected, row)
