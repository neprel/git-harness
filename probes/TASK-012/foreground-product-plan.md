# Common Linux foreground correction source candidate

TASK-012 manager authorizes a minimal implementation under the existing actual
foreground contract after bb414b3, independently verified86c0db6. Preserve TASK-004
history and old11a449 failure. No public interface/default/dependency/spec change.

Linux now reads a bounded4096-byte /proc/<known-owner-PID>/stat, validating PID,
required terminal/group/birth fields and unknown/dead/malformed observations.
Require kernel pgrp=tpgid=os.getpgid(owner), actual open character TTY device
agreement, stable kernel group/device/start tick tuple, same terminal and process
birth, live owner and pane ancestry before/after. FD is read-only/noncontrolling/
nonblocking and always closed. Only the already-known PID is read; no census.

The observer's controlling terminal is no longer required on Linux. This preserves
recipient foreground proof rather than substituting availability/idle or a pane
name. Other platforms keep conservative ioctl behavior. Claude-specific predicates
and runtime capabilities are unchanged; cursor visibility/stability remain unproved.

126 focused tests pass. New26 cases cover kernel parsing with unusual comm names,
malformed/truncated/oversized/mismatched/unreadable observations, background/unknown,
character-device and pathname identity, group changes, PID birth, terminal/ancestry
changes and unknown owner. Legacy non-Linux behavior remains exercised. Initial
focused command referenced a nonexistent test filename (no tests ran); retained and
corrected. Full Mac/Linux, exact artifacts/installed distribution and literal PTY
OS proof follow. No additional Claude/model call is authorized by this source work.
