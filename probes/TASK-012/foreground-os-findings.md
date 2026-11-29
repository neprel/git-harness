# Confirmed common foreground-query defect (no native client execution)

Second actual Core failure3367e78 registered and reported availableTrue/unknown
input. Offline matcher accepts the saved empty prompt. Source calls common
TmuxTransport._pane -> _foreground before geometry/matcher. Discovery runs inside
the recipient's controlling session; later probes run in the outside controller.

Literal foreground-os-repro uses one Python child with its own controlling PTY
in private networknone/no-mount Docker, exact installed wheel11a44900/image456eb1b.
No Claude/native harness/model process runs. Actual results:
- Child terminal /dev/pts/0; inside tcgetpgrp and process group both33.
- Kernel /proc/33/stat pgrp=session=tpgid33, tty_nr34816, start_ticks34393533.
- Outside observer has no terminal; opening that PTY with O_NOCTTY then tcgetpgrp
  raises ENOTTY25. Actual installed common _foreground returnsFalse.
- Literal child reaped, container removed; command results and raw JSON retained.

This agrees with the [Linux tcgetpgrp contract](https://man7.org/linux/man-pages/man3/tcgetpgrp.3.html):
the queried terminal must control the caller. The
[documented process stat fields](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html)
provide the known recipient PID's terminal/device/process-group and foreground
process-group values independently of the observer's controlling terminal.

Thus common _foreground's observer ioctl is a confirmed Linux defect and a
sufficient blocker in this outside-observer code path. This does not establish
that every other Claude observation predicate passes, nor native delivery.

Minimal source correction proposed: on Linux, read only the already verified
recipient PID's bounded proc stat, bind terminal device and pgrp/tpgid to the open
recipient TTY, recheck process birth/ancestry/terminal and stable stat values.
Preserve current foreground requirement; no synthetic positive, harness branch,
backend, process census, common public API or dependency. Non-Linux behavior stays
conservative until separately verified. Add meaningful negative/race parser tests
and rerun the literal OS case plus portable/package checks before independent
source review and any new finite native scope. No product change made yet.
