"""Test-owned first-use controls and literal input; never product input authority."""

import re

MODEL = "Gemini 3.1 Pro · low"
DATA = "Yes, I agree to help improve Antigravity CLI by allowing"
MODE_HINT = "> Accept-edits mode: file edits auto-approved (shift+tab to cycle)"


def consent(frame, actions, cwd):
    if "Terms of Service & Data Use" in frame:
        checked = [
            row
            for row in frame.splitlines()
            if re.fullmatch(r"\s*(?:[>❯›]\s*)?\[[xX]\]\s*" + re.escape(DATA) + r"\s*", row)
        ]
        if len(checked) != 1:
            return None
        if (
            "terms_focus" not in actions
            and "enter Toggle" in frame
            and re.match(r"\s*[>❯›]", checked[0])
        ):
            return "terms_focus", b"\x1b[B"
        if (
            actions.count("terms_focus") == 1
            and "terms_right" not in actions
            and "enter Confirm" in frame
            and any(
                re.fullmatch(r"\s*[>❯›]\s*Previous\s+\[\s*Done\s*\]\s*", row)
                for row in frame.splitlines()
            )
        ):
            return "terms_right", b"\x1b[C"
        if (
            actions.count("terms_right") == 1
            and "terms" not in actions
            and "enter Confirm" in frame
            and any(
                re.fullmatch(
                    r"\s*(?:(?:Previous|\[\s*Previous\s*\])\s+[>❯›]\s*(?:Done|\[\s*Done\s*\])|[>❯›]\s*\[\s*Previous\s*\]\s+Done)\s*",
                    row,
                )
                for row in frame.splitlines()
            )
        ):
            return "terms", b"\r"
        return None
    if "theme" not in actions and "Choose your color scheme" in frame:
        return "theme", b"\r"
    if (
        "trust" not in actions
        and str(cwd) in frame
        and "trust" in frame.lower()
        and re.search(r"(?mi)^[\s│┃]*[❯>●]\s*(?:Yes|I trust)\b", frame)
    ):
        return "trust", b"\r"
    return None


def input_equals(view, frame, text):
    if (
        "Gemini API key" not in frame
        or MODEL not in frame
        or re.search(
            r"choose your|terms of service|trust (?:this|the)|"
            r"Requesting permission|permission request|esc to (?:cancel|interrupt)",
            frame,
            re.I,
        )
        or view.output.rfind(b"\x1b[?2004h") <= view.output.rfind(b"\x1b[?2004l")
    ):
        return False
    rows = frame.splitlines()
    x, y = view.renderer.cursor()
    if not 0 < y < len(rows) - 1:
        return False
    literal = "> " + text
    row = "> " if not text and rows[y] == MODE_HINT else rows[y]
    return (
        row.rstrip() == literal.rstrip()
        and x in ((0, len(literal)) if text else (2,))
        and rows[y - 1].strip("─") == ""
        and len(rows[y - 1]) == 120
        and rows[y + 1].strip("─") == ""
        and len(rows[y + 1]) == 120
    )


def seed_step(view, frame, text, state):
    import os

    if not state.get("pasted") and input_equals(view, frame, ""):
        raw = b"\x1b[200~" + text.encode() + b"\x1b[201~"
        assert os.write(view.master, raw) == len(raw)
        state["pasted"] = True
    elif state.get("pasted") and not state.get("submitted") and input_equals(view, frame, text):
        assert view.renderer.capture() == frame
        assert os.write(view.master, b"\r") == 1
        state["submitted"] = True


def fresh_completed_idle(stops, callback, since):
    """Require this phase's Stop and a later actual idle-status publication."""
    if len(stops) <= since or not isinstance(callback, list):
        return False
    stamps = [row.get("observer_callback") for row in stops]
    return all(isinstance(stamp, list) for stamp in stamps) and tuple(callback) > max(
        map(tuple, stamps)
    )


def reply_evidence(marker, events):
    from git_harness.history import EventKind, MessageContent, Role

    count = sum(
        event.content.text.count(marker)
        for event in events
        if event.kind == EventKind.MESSAGE
        and event.role == Role.ASSISTANT
        and isinstance(event.content, MessageContent)
    )
    return "native_history" if count == 1 else None
