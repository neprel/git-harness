"""Private exact command entry with separate verified Enter and no retry."""

import hashlib

import psutil
from foreground_oracle import inspect_composer


def command_step(view, frame, cursor, command, state):
    assert command in {"/fork", "/clear"}
    assert psutil.Process(view.pid).create_time() == view.birth
    if not state:
        if not inspect_composer(frame, cursor, view.output, "")["verified"]:
            return
        state["empty_frame_sha256"] = hashlib.sha256(frame.encode()).hexdigest()
        view.write(b"\x1b[200~" + command.encode() + b"\x1b[201~")
        state["pasted"] = True
    elif state.get("pasted") and not state.get("submitted"):
        if not inspect_composer(frame, cursor, view.output, command)["verified"]:
            return
        state["exact_command_frame_sha256"] = hashlib.sha256(frame.encode()).hexdigest()
        view.write(b"\r")
        state["submitted"] = True
