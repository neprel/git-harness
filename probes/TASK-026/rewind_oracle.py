"""Only the private pinned rewind command; literal readback then separate Enter."""

import hashlib
import os
import re

import psutil
from foreground_oracle import inspect_composer


def command_step(view, frame, cursor, command, state):
    assert command == "/rewind"
    assert psutil.Process(view.pid).create_time() == view.birth
    if not state:
        if not inspect_composer(frame, cursor, view.output, "")["verified"]:
            return
        state["empty_frame_sha256"] = hashlib.sha256(frame.encode()).hexdigest()
        raw = b"\x1b[200~" + command.encode() + b"\x1b[201~"
        if os.write(view.master, raw) != len(raw):
            raise OSError("partial command paste; no retry")
        state["pasted"] = True
    elif state.get("pasted") and not state.get("submitted"):
        readback = any(
            inspect_composer(frame, cursor, view.output, expected)["verified"]
            for expected in (command, command + " ")
        )
        if not readback:
            if not state.get("completion_requested") and completion(
                frame, cursor, view.output, command
            ):
                state["completion_frame_sha256"] = hashlib.sha256(frame.encode()).hexdigest()
                if os.write(view.master, b"\t") != 1:
                    raise OSError("partial command completion; no retry")
                state["completion_requested"] = True
            return
        state["exact_command_frame_sha256"] = hashlib.sha256(frame.encode()).hexdigest()
        if os.write(view.master, b"\r") != 1:
            raise OSError("partial command Enter; no retry")
        state["submitted"] = True


def completion(frame, cursor, output, command):
    """Only complete the exact test-owned slash text; never Enter a menu."""
    from terms_probe import paste_active

    rows = frame.splitlines()
    x, y = cursor
    return (
        command == "/rewind"
        and "Gemini API key" in frame
        and "Gemini 3.1 Pro · low" in frame
        and "↑/↓ Navigate · enter Select · tab Complete" in frame
        and sum(
            bool(re.fullmatch(r"esc to cancel\s+Gemini 3\.1 Pro · low\s*", row)) for row in rows
        )
        == 1
        and not re.search(
            r"choose your|terms of service|trust (?:this|the)|welcome to antigravity|"
            r"approve|permission request|sign in|log in|onboarding|esc to interrupt",
            frame,
            re.I,
        )
        and frame.count("esc to cancel") == 1
        and paste_active(output)
        and 0 <= y < len(rows)
        and rows[y].rstrip() == "> " + command
        and sum(row.rstrip() == "> " + command for row in rows) == 1
        and x in {0, 2 + len(command)}
    )


def menu(frame, seed):
    """Select only the single controlled prompt under the actual native header/hint."""
    rows = frame.splitlines()
    headers = [
        r.strip()
        for r in rows
        if r.strip() in {"Rewind Conversation", "Rewind Conversation (chat only)"}
    ]
    hints = [
        r.strip() for r in rows if re.search(r"\benter\b.*\b(?:rewind|select|confirm)\b", r, re.I)
    ]
    if len(headers) != 1 or len(hints) != 1 or frame.count(seed) != 1:
        return None
    if re.search(r"Requesting permission|Do you want to proceed|Yes, run command", frame, re.I):
        return None
    return {"header": headers[0], "hint": hints[0], "controlled_prompt": seed}
