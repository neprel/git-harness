"""Bounded hook protocol; unpaired End never adopts current cleanup authority.

The owned foreground helper registers its verified child and finalizes only its
in-memory receipt at child exit. These hooks declare that delegation, not a new
current-owner lookup, registration transaction or callback store.
"""

import sys

from ...errors import GitHarnessError
from .history import _json, session_id
from .read_context import _path


def handle(raw):
    if len(raw) > 65536:
        raise ValueError("Claude hook input is too large")
    payload = _json(raw)
    if not isinstance(payload, dict) or payload.get("hook_event_name") not in {
        "SessionStart",
        "SessionEnd",
    }:
        raise ValueError("Claude hook event is unverified")
    session_id(payload.get("session_id"))
    _path(payload.get("cwd"))
    # In particular SessionEnd(clear/resume/exit) has no original receipt here.
    # It must not read a newer descriptor, sync it, or stop its workers.
    return None


def main():
    try:
        handle(sys.stdin.buffer.read(65537))
        return 0
    except (ValueError, TypeError, OSError, GitHarnessError):
        print("git-harness: Claude lifecycle hook input is unverified", file=sys.stderr)
        return 1
