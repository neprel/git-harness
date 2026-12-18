"""Bounded End pairing for a verified direct Native owner; no JSON authority."""

import sys

from ...diagnostics import warning_scope
from ...runtime import Budget
from . import channel, channel_binding, supervisor
from .history import _json, _warn_fields, session_id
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
    _warn_fields(
        payload,
        {
            "hook_event_name",
            "session_id",
            "cwd",
            "transcript_path",
            "permission_mode",
            "model",
            "agent_type",
            "source",
            "reason",
        },
        operation="lifecycle hook",
    )
    sid = session_id(payload.get("session_id"))
    cwd = _path(payload.get("cwd"))
    if payload["hook_event_name"] == "SessionStart":
        return channel_binding.starting(sid, cwd, 2.0)
    if payload["hook_event_name"] == "SessionEnd":
        # Leave startup/import overhead inside the managed Native 3s hook limit.
        budget = Budget(2.0)
        try:
            paired = channel_binding.ending(sid, cwd, min(0.75, budget.remaining()))
        except channel.ERRORS:
            return None  # Unpaired/foreign callbacks preserve the prior no-op.
        if paired is not None:
            from .. import HARNESSES

            receipt, environment = paired
            return supervisor.finalize(
                receipt,
                HARNESSES,
                environment,
                stop_timeout=budget.remaining(),
                checkpoint=False,
            )
    return None


@warning_scope(new=True)
def main():
    try:
        return 1 if handle(sys.stdin.buffer.read(65537)) is False else 0
    except channel.ERRORS:
        print(
            "git-harness: Claude lifecycle hook input or native identity is unverified",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
