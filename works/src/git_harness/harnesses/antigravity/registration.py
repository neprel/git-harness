"""Installed native status command bridge; no API call/model or extra service."""

import json
import os
import sys
from pathlib import Path

import psutil

from ...activation import Budget
from ...defaults import DEFAULTS
from ...errors import GitHarnessError
from ...session import Target, register
from ...validation import duration
from . import runtime


def delegate(command, raw):
    """Keep the user's exact native stdin/stdout and shell semantics in this PID.

    Linux memfd is anonymous memory, not a token/history store or helper process.
    Exec leaves the native5s command deadline and process cleanup in force.
    """
    if not command:
        print("")
        return 0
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


def main(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    if arguments == ["--completed-turn"]:
        return completed_turn()
    if len(arguments) != 2 or arguments[0] != "--delegate":
        return 4
    raw = sys.stdin.buffer.read(runtime.LIMIT + 1)
    try:
        if len(raw) > runtime.LIMIT:
            raise ValueError
        payload = json.loads(raw)
        budget = Budget(min(duration(DEFAULTS.timeout), 1.0))
        result = runtime.observe(payload, budget.remaining())
        if result is not None:
            from .adapter import Adapter

            origin = runtime.context(result.session)
            target = Target(Path(origin["target"]), result.session.launch_directory)
            # Legacy Core refuses a replacement while its prior process is live.
            # No current descriptor/owner is adopted by a delayed callback.
            data = register(target, result.session, Adapter(), budget.remaining())
            from .checkpoint import after_status, capture

            capture(result.session, data, budget.remaining())
            report_checkpoint(after_status(result.session, budget.remaining()))
    except (OSError, ValueError, TypeError, KeyError, psutil.Error, GitHarnessError):
        print(
            "git-harness: Antigravity native observation/registration is unverified",
            file=sys.stderr,
        )
    return delegate(arguments[1], raw)


def completed_turn():
    from .checkpoint import on_stop

    try:
        raw = sys.stdin.buffer.read(runtime.LIMIT + 1)
        if len(raw) > runtime.LIMIT:
            raise ValueError
        result = on_stop(json.loads(raw), min(duration(DEFAULTS.timeout), 1.0))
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
