"""Private exact command entry with separate verified Enter and no retry."""

import hashlib
import os

import psutil
from foreground_oracle import inspect_composer


def command_step(view, frame, cursor, command, state):
    assert command in {"/fork", "/clear"}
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
        if not inspect_composer(frame, cursor, view.output, command)["verified"]:
            return
        state["exact_command_frame_sha256"] = hashlib.sha256(frame.encode()).hexdigest()
        if os.write(view.master, b"\r") != 1:
            raise OSError("partial command Enter; no retry")
        state["submitted"] = True
