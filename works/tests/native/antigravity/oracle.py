"""Test-owned first-use controls and literal input; never product input authority."""

import re

MODEL = "Gemini 3.1 Pro · low"
DATA = "Yes, I agree to help improve Antigravity CLI by allowing"
MODE_HINT = "> Accept-edits mode: file edits auto-approved (shift+tab to cycle)"


def consent(frame, actions, cwd):
    if "Terms of Service & Data Use" in frame:
        choices = [
            row
            for row in frame.splitlines()
            if re.fullmatch(r"\s*(?:[>❯›]\s*)?\[[xX ]\]\s*" + re.escape(DATA) + r"\s*", row)
        ]
        if len(choices) != 1:
            return None
        if (
            "terms_focus" not in actions
            and "enter Toggle" in frame
            and re.match(r"\s*[>❯›]", choices[0])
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


def fresh_completed_stop(stops, since):
    """Require a new owner/SID/fully-idle Stop from the caller's verified list."""
    return len(stops) > since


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


def rendered_trigger_reply(marker, frame):
    """Exact controlled assistant line, never a user notification substring."""
    from .protocol import TIMER_REPLY, WATCH_REPLY

    return (
        marker in (WATCH_REPLY, TIMER_REPLY)
        and sum(line.strip() == marker for line in frame.splitlines()) == 1
    )


def verify_trigger_history(prefix, events, notifications, replies):
    """Validate all persisted events; report displayed events absent from Native."""
    import json

    from git_harness.history import EventKind, MessageContent, Role

    assert len(prefix) == 6 and tuple(events[:6]) == tuple(prefix)
    assert len({event.event_id for event in events}) == len(events)
    assert all(
        event.provenance.harness == "antigravity"
        and event.provenance.session_id == prefix[0].provenance.session_id
        for event in events
    )
    indices = [event.provenance.record_index for event in events]
    assert indices == sorted(indices)
    suffix = events[6:]
    assert all(
        event.kind == EventKind.MESSAGE and isinstance(event.content, MessageContent)
        for event in suffix
    )
    expected = [
        (Role.USER, notifications[0]),
        (Role.ASSISTANT, replies[0]),
        (Role.USER, notifications[1]),
        (Role.ASSISTANT, replies[1]),
    ]
    positions = []
    for event in suffix:
        text = event.content.text
        try:
            content = json.loads(text) if event.role == Role.USER else text
        except ValueError:
            content = None
        matches = [
            i for i, (role, value) in enumerate(expected) if event.role == role and content == value
        ]
        assert len(matches) == 1
        positions.append(matches[0])
    assert positions == sorted(set(positions))
    return 4 - len(positions)


def stored_step_facts(path, marker):
    """Bounded read-only step/status and fixed-marker facts; no payload export."""
    import sqlite3
    import time
    from contextlib import closing

    end = time.monotonic() + 0.5
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.05)) as db:
        db.execute("PRAGMA query_only=ON")
        db.set_progress_handler(lambda: time.monotonic() >= end, 100)
        rows = db.execute(
            "SELECT step_type,status,coalesce(length(step_payload),0),"
            "instr(substr(step_payload,1,1048576),?) FROM steps ORDER BY idx LIMIT 129",
            (marker.encode(),),
        ).fetchall()
    assert len(rows) <= 128 and all(row[2] <= 1048576 for row in rows)
    marked = [row for row in rows if row[3]]
    return {
        "native_stored_steps": len(rows),
        "native_planner_steps": sum(row[0] == 15 for row in rows),
        "native_incomplete_planners": sum(row[0] == 15 and row[1] != 3 for row in rows),
        "native_watch_marker_steps": len(marked),
        "native_watch_marker_last_type": marked[-1][0] if marked else None,
        "native_watch_marker_last_status": marked[-1][1] if marked else None,
        "native_last_step_type": rows[-1][0] if rows else None,
        "native_last_step_status": rows[-1][1] if rows else None,
    }
