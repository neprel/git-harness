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
        i
        for i, row in enumerate(rows)
        if row.strip() in {"Rewind Conversation", "Rewind Conversation (chat only)"}
    ]
    hints = [
        i
        for i, row in enumerate(rows)
        if re.search(r"\benter\b.*\b(?:rewind|select|confirm)\b", row, re.I)
    ]
    if len(headers) != 1 or len(hints) != 1 or hints[0] <= headers[0]:
        return None
    body = rows[headers[0] + 1 : hints[0]]
    if sum(row.count(seed) for row in body) != 1:
        return None
    if re.search(r"Requesting permission|Do you want to proceed|Yes, run command", frame, re.I):
        return None
    currents = [headers[0] + 1 + i for i, row in enumerate(body) if "(current)" in row]
    prompts = [headers[0] + 1 + i for i, row in enumerate(body) if seed in row]
    if len(currents) != 1 or prompts[0] >= currents[0] or "↑/↓ Navigate" not in rows[hints[0]]:
        return None
    return {
        "current_row": currents[0],
        "header": rows[headers[0]].strip(),
        "hint": rows[hints[0]].strip(),
        "header_row": headers[0],
        "hint_row": hints[0],
        "controlled_prompt": seed,
        "controlled_prompt_rows": [headers[0] + 1 + i for i, row in enumerate(body) if seed in row],
    }


def row_styles(view, frame, visible):
    plain = frame.splitlines()
    styled = view.renderer.tmux("capture-pane", "-p", "-e", "-t", "render").splitlines()
    result = {}
    for key, index in (
        ("prompt", visible["controlled_prompt_rows"][0]),
        ("current", visible["current_row"]),
    ):
        if (
            index >= len(styled)
            or re.sub(r"\x1b\[[0-9;]*m", "", styled[index]).rstrip() != plain[index].rstrip()
        ):
            return None
        result[key] = styled[index]
        result[key + "_row"] = index
    if view.renderer.capture() != frame:
        return None
    return result


def selection_changed(before, after):
    return (
        before is not None
        and after is not None
        and all(before[key + "_row"] == after[key + "_row"] for key in ("prompt", "current"))
        and all(before[key] != after[key] for key in ("prompt", "current"))
    )
