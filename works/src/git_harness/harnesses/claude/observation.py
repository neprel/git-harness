"""Read-only OS-bound Claude presentation; never an activation or input permission."""

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

import psutil

from ...activation import Budget
from ...errors import GitHarnessError
from ...processes import ProcessIdentity
from ...session import RuntimeOwner, process_alive
from ...tmux import TmuxTransport
from .composer import VisibleInput, match_visible
from .metadata import MetadataUnknown, Observation, observe
from .storage import native_home

_process = psutil.Process
_GEOMETRY = "\t".join(
    "#{" + name + "}"
    for name in ("pane_width", "pane_height", "cursor_x", "cursor_y", "cursor_flag")
)


@dataclass(frozen=True)
class NativeView:
    """Owned process/visible text only; no current activation or safe_terminal claim."""

    owner: RuntimeOwner
    native: Observation
    visible: VisibleInput


def _facts(owner, cwd):
    if process_alive(owner.process) is not True:
        return None
    process = _process(owner.process.pid)
    identity = ProcessIdentity(process.pid, process.create_time())
    uid = process.uids().real
    directory = Path(process.cwd()).resolve()
    environment = process.environ()
    selected = {
        name: environment[name] for name in ("HOME", "CLAUDE_CONFIG_DIR") if name in environment
    }
    if identity != owner.process or uid != os.geteuid() or directory != cwd.resolve():
        return None
    return identity, uid, directory, selected


def _geometry(transport, pane, socket, budget):
    raw = transport._run(
        socket, ["display-message", "-p", "-t", pane, _GEOMETRY], budget.remaining()
    )
    values = raw.rstrip("\n").split("\t")
    if (
        len(values) != 5
        or values[-1] not in {"0", "1"}
        or any(not value.isascii() or not value.isdecimal() for value in values[:4])
    ):
        return None
    width, height, x, y = (int(value) for value in values[:4])
    if width <= 0 or height <= 0 or not (0 <= x < width and 0 <= y < height):
        return None
    # Cursor drawing can be disabled while its position still identifies input.
    return width, height, x, y


def capture_visible(request, transport=None):
    """Compose existing native/PID/pane facts without launching or changing input.

    Even a stable SID/process/visible composer is not an activation generation;
    in-process A-B-A remains outside this observation's authority.
    """
    native = request.session
    owner = native.owner
    if native.harness != "claude" or owner is None or not owner.agent_id or not owner.runtime_id:
        return None
    transport = transport or TmuxTransport()
    try:
        budget = Budget(request.timeout)
        before = _facts(owner, native.launch_directory)
        if before is None:
            return None
        home = native_home(before[3])
        observed = observe(
            home, owner.process.pid, native.session_id, native.launch_directory, budget.remaining()
        )
        if observed.status != "idle":
            return None
        endpoint = transport._pane(native, budget.remaining())
        if endpoint is None:
            return None
        pane, socket = endpoint
        geometry = _geometry(transport, pane, socket, budget)
        if geometry is None:
            return None
        first = transport._run(socket, ["capture-pane", "-p", "-t", pane], budget.remaining())
        second = transport._run(socket, ["capture-pane", "-p", "-t", pane], budget.remaining())
        after_geometry = _geometry(transport, pane, socket, budget)
        after_native = observe(
            home, owner.process.pid, native.session_id, native.launch_directory, budget.remaining()
        )
        if (
            first != second
            or geometry != after_geometry
            or observed != after_native
            or transport._pane(native, budget.remaining()) != endpoint
            or _facts(owner, native.launch_directory) != before
        ):
            return None
        width, height, x, y = geometry
        visible = match_visible(first, width, height, x, y, request.expected_input)
        budget.remaining()
        return NativeView(owner, observed, visible) if visible is not None else None
    except (
        OSError,
        ValueError,
        TypeError,
        RuntimeError,
        psutil.Error,
        subprocess.SubprocessError,
        GitHarnessError,
        MetadataUnknown,
    ):
        return None
