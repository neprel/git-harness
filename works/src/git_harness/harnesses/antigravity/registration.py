"""Installed native status command bridge; no API call/model or extra service."""

import json
import os
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS
from ...diagnostics import warning_scope
from ...errors import GitHarnessError
from ...runtime import Budget
from ...session import Target, register
from ...validation import duration
from . import runtime


def delegate(command, raw):
    """Keep the user's exact native stdin/stdout and shell semantics in this PID.

    Linux memfd or a Darwin unlinked temporary descriptor holds only this input.
    Exec leaves the native5s command deadline and process cleanup in force.
    """
    if not command:
        print("")
        return 0
    if sys.platform == "darwin":
        with tempfile.TemporaryFile() as stream:
            stream.write(raw)
            stream.seek(0)
            os.dup2(stream.fileno(), sys.stdin.fileno(), inheritable=True)
    else:
        fd = os.memfd_create("git-harness-status-input", os.MFD_CLOEXEC)
        try:
            with os.fdopen(os.dup(fd), "wb") as stream:
                stream.write(raw)
            os.lseek(fd, 0, os.SEEK_SET)
            os.dup2(fd, sys.stdin.fileno(), inheritable=True)
        finally:
            os.close(fd)
    os.execve("/bin/sh", ("sh", "-c", command), dict(os.environ))


def report_checkpoint(result):
    if result is not None:
        print(
            "git-harness: Antigravity checkpoint synchronized: added=" + str(result.added_count),
            file=sys.stderr,
        )


@warning_scope(new=True)
def main(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    if arguments == ["--completed-turn"]:
        return completed_turn()
    if len(arguments) != 2 or arguments[0] != "--delegate":
        return 4
    raw = sys.stdin.buffer.read(runtime.LIMIT + 1)
    stage = "payload"
    budget = None
    try:
        if len(raw) > runtime.LIMIT:
            raise ValueError
        payload = json.loads(raw)
        budget = Budget(min(duration(DEFAULTS.timeout), 3.0))
        stage = "observe"
        result, origin = runtime._observe(payload, budget.remaining())
        if result is not None:
            from .. import HARNESSES
            from .adapter import Adapter

            stage = "context"
            context = runtime.context(result.session)
            target = Target(Path(context["target"]), result.session.launch_directory)
            # Legacy Core refuses a replacement while its prior process is live.
            # No current descriptor/owner is adopted by a delayed callback.
            stage = "register"
            adapter = Adapter()
            committed = register(
                target,
                result.session,
                adapter,
                budget.remaining(),
                adapters={**HARNESSES, adapter.name: adapter},
                select=False,
            )
            from .checkpoint import after_status, capture

            stage = "capture"
            observed = replace(result.session, owner=replace(
                result.session.owner, agent_id=committed["agent_id"]
            ))
            capture(observed, committed, budget.remaining())
            stage = "after_status"
            report_checkpoint(after_status(observed, budget.remaining(), origin=origin))
        print(
            "git-harness: Antigravity status callback: "
            + json.dumps({"pid": os.getpid(), "stage": stage, "result": "complete"}),
            file=sys.stderr,
        )
    except (OSError, ValueError, TypeError, KeyError, psutil.Error, GitHarnessError) as error:
        # Fixed source locations/classes only: exception text can contain private data.
        site = error.__traceback__
        caller = None
        while site.tb_next is not None:
            caller = site
            site = site.tb_next
        print(
            "git-harness: Antigravity native observation/registration is unverified: "
            + json.dumps(
                {
                    "pid": os.getpid(),
                    "stage": stage,
                    "error": type(error).__name__,
                    "site": [site.tb_frame.f_code.co_name, site.tb_lineno],
                    "caller": [caller.tb_frame.f_code.co_name, caller.tb_lineno]
                    if caller
                    else ["", 0],
                    "observe": getattr(error, "_antigravity_observe", {}),
                    "budget_expired": budget is not None and time.monotonic() >= budget.deadline,
                }
            ),
            file=sys.stderr,
        )
    return delegate(arguments[1], raw)


def completed_turn():
    from .checkpoint import on_stop

    try:
        raw = sys.stdin.buffer.read(runtime.LIMIT + 1)
        if len(raw) > runtime.LIMIT:
            raise ValueError
        result = on_stop(json.loads(raw), min(duration(DEFAULTS.timeout), 3.0))
        report_checkpoint(result)
    except (OSError, ValueError, TypeError, KeyError, psutil.Error, GitHarnessError) as error:
        print(
            "git-harness: Antigravity completed-turn checkpoint is unverified: "
            + type(error).__name__,
            file=sys.stderr,
        )
    print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
