# TASK-028 common Darwin foreground reader — developer/1

Manager authorized the minimum OS equivalent for the existing foreground guard.
An [ordinary private PTY control](darwin-foreground-observation.json) proves the
old Darwin tcgetpgrp branch returns ENOTTY from outside the recipient's session.
The required fallback therefore could not pass that prerequisite. No Claude or
other native client was started.

The new Darwin reader uses public proc_pidinfo(PROC_PIDTBSDINFO3), one known PID
and a fixed136-byte BSD record. It maps kernel birth/PGID/controlling-device/
foreground group plus known-PID getsid into the existing guard tuple. Partial,
unreadable, foreign-PID, zombie/unknown or unverified values refuse. The same
existing character-device, current foreground group, matching opened/path TTY,
stable kernel snapshot, owner birth/liveness, terminal and ancestry checks run.
It is a foreground prerequisite, never native idle, composer or input authority.

The implementation remains in common tmux transport, with no harness-specific
logic, dependency, process census, native discovery, input submission or public
interface change. Linux uses its original procfs reader. Other POSIX systems
retain the prior ioctl fallback. [AST control](darwin-tmux-foreground-controls.json)
restores the whole original module after removing the Darwin helper and selecting
the original Linux reader/condition; all Linux guard logic is identical.

From `works/`:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_tmux* tests/unit/test_claude_observation.py tests/unit/test_claude_channel.py
uv run --locked ruff check src/git_harness/tmux.py tests/unit/test_tmux*
uv run --locked ruff format --check src/git_harness/tmux.py tests/unit/test_tmux*
```

174 PASS4.18s/Ruff+format4 PASS. Existing full device/group/birth/TTY/ancestry/
owner-unknown controls now run for both Linux and Darwin reader selection. A
real ordinary Darwin child owns a separate controlling PTY: ioctl first refuses,
the actual transport verifies its foreground using BSD data, a foreign pane PID
refuses, and the reaped child cannot remain foreground. No harness input occurs.
Portable parser controls cover exact PID/flavor/size, permission/partial reads,
bad status, missing group/device/birth/session. Initial real-test attempts failed
before the product guard because pytest captured child print; using fd1 directly
corrected that test fixture. They were not kernel or Native results.

The separate [OS probe](check_darwin_foreground.py) repeats byte-identical output
with kernel group/device/birth matching real OS facts and normal child exit0.
Public field layout is in Apple's proc_info header, whose immutable source
metadata is already retained in darwin-flock-flag-source-facts.json. No new
upstream snapshot is copied into Git.

This source component is independent of Codex47069871873's unknown outer-timeout
cause. Its fix does not change Codex protocol or its capture infrastructure.
Claude ordinary/import/Channels fixture preparation is still incomplete. Original
review precedes any relevant actual acceptance; TASK-028 WORK, TASK-016 held.
