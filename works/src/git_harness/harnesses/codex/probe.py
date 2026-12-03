"""Private read-only owned-pane capture, with no terminal submission attestation.

Process facts, foreground TTY and repeated identical frames strengthen the
presentation parser. They do not expose native hidden composer or modal state.
The public Adapter remains unsupported; private probe never enables Enter.
"""

import hashlib
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import psutil

from ...activation import Budget
from ...errors import GitHarnessError
from ...session import RuntimeOwner, process_alive
from ...tmux import TmuxTransport
from ..base import Activity, ProbeResult
from . import read_context, registration
from .storage import _regular_file, native_home
from .terminal import Snapshot, VisibleInput, match_input

_FIELDS = (
    "pane_id",
    "pane_pid",
    "pane_tty",
    "socket_path",
    "pane_dead",
    "pane_in_mode",
    "pane_input_off",
    "bracket_paste_flag",
    "cursor_x",
    "cursor_y",
    "cursor_flag",
    "pane_width",
    "pane_height",
    "alternate_on",
)
_FORMAT = "\t".join("#{" + field + "}" for field in _FIELDS)
_ATOMIC_INPUT = re.compile(r"\[Image #[0-9]+\]|\[Pasted Content [0-9]+ chars(?: #[0-9]+)?\]")
_process = psutil.Process


@dataclass(frozen=True)
class OwnedSnapshot:
    """Owned visible-line evidence only; never a safe_terminal or modal-free receipt."""

    owner: RuntimeOwner
    pane_id: str
    socket: str
    snapshot: Snapshot
    visible: VisibleInput


def _native(native, budget):
    owner = native.owner
    if (
        not registration._supported_platform()
        or native.harness != "codex"
        or native.enrollment is not None
        or owner is None
        or not owner.agent_id
        or owner.runtime_id != "codex:" + native.session_id
        or process_alive(owner.process) is not True
    ):
        return None
    budget.remaining()
    process = _process(owner.process.pid)
    facts = registration._snapshot(process)
    identity, uid, executable, arguments, cwd, environment = facts
    if (
        identity != owner.process
        or uid != os.getuid()
        or cwd != native.launch_directory.resolve()
        or not any(
            registration._mode(arguments, native.session_id, source)
            for source in ("startup", "resume")
        )
        or (
            native.history_context is not None
            and read_context.home(native) != native_home(environment)
        )
    ):
        return None
    digest = hashlib.sha256()
    with _regular_file(executable) as stream:
        while True:
            budget.remaining()
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    if digest.hexdigest() != registration.native_sha256():
        return None
    return facts, process.terminal()


def _metadata(transport, pane, socket, budget):
    raw = transport._run(socket, ["display-message", "-p", "-t", pane, _FORMAT], budget.remaining())
    values = raw.rstrip("\n").split("\t")
    if len(values) != len(_FIELDS):
        return None
    metadata = dict(zip(_FIELDS, values, strict=True))
    if (
        metadata["pane_id"] != pane
        or metadata["pane_dead"] != "0"
        or metadata["pane_in_mode"] != "0"
        or metadata["pane_input_off"] != "0"
        or metadata["bracket_paste_flag"] != "1"
        or metadata["cursor_flag"] != "1"
        or metadata["alternate_on"] != "0"
    ):
        return None
    return metadata


def capture_owned(request, transport=None):
    """Read only. Require stable native facts, foreground pane, cursor and frames.

    Known visible attachment/paste and dialog-shaped surfaces refuse, including
    when they occur in transcript rows (a deliberate conservative false negative).
    Absence of these surfaces does not establish whole-composer or modal absence.
    """
    transport = transport or TmuxTransport()
    native = request.session
    try:
        budget = Budget(request.timeout)
        before = _native(native, budget)
        if before is None:
            return None
        endpoint = transport._pane(native, budget.remaining())
        if endpoint is None:
            return None
        pane, socket = endpoint
        metadata = _metadata(transport, pane, socket, budget)
        if metadata is None:
            return None
        if (
            metadata["pane_pid"] != str(native.owner.process.pid)
            or metadata["pane_tty"] != before[1]
            or not Path(metadata["socket_path"]).is_absolute()
            or Path(metadata["socket_path"]).resolve() != Path(socket).resolve()
        ):
            return None
        plain, styled = [], []
        for _ in range(2):
            plain.append(
                transport._run(socket, ["capture-pane", "-p", "-t", pane], budget.remaining())
            )
            styled.append(
                transport._run(socket, ["capture-pane", "-p", "-e", "-t", pane], budget.remaining())
            )
        after_metadata = _metadata(transport, pane, socket, budget)
        if (
            metadata != after_metadata
            or plain[0] != plain[1]
            or styled[0] != styled[1]
            or transport._pane(native, budget.remaining()) != endpoint
            or _native(native, budget) != before
            or process_alive(native.owner.process) is not True
        ):
            return None
        budget.remaining()
        if _ATOMIC_INPUT.search(plain[0]) or any(c in plain[0] for c in "╭╮╯╰┌┐└┘│┃"):
            return None
        frame = Snapshot(
            plain[0],
            styled[0],
            int(metadata["pane_width"]),
            int(metadata["pane_height"]),
            int(metadata["cursor_x"]),
            int(metadata["cursor_y"]),
            True,
        )
        visible = match_input(frame, request)
        if visible is None:
            return None
        return OwnedSnapshot(native.owner, pane, socket, frame, visible)
    except (
        OSError,
        ValueError,
        RuntimeError,
        psutil.Error,
        subprocess.SubprocessError,
        GitHarnessError,
    ):
        return None


def probe(request, transport=None):
    """Fail closed for delivery while the complete composer/modality gate is unproved."""
    owned = capture_owned(request, transport)
    reason = (
        "owned visible input matches; complete Codex composer/modality is unverified"
        if owned is not None
        else "Codex owned foreground input is unverified"
    )
    return ProbeResult(None, Activity.UNKNOWN, reason)
