# Linux foreground-query source/OS diagnosis

Reviewer reviewer/1. Developer evidencebb414b3 raw JSON/driver/commands and literal
source match committed Git bytes. Independently reran the frozen literal Python
probe in fresh private image456eb1/networknone/no mounts with old wheel11a449
staged offline. No Claude/Codex/native client or model invocation. Real child34
owns /dev/pts/0; inside tcgetpgrp=pgrp34, proc pgrp=tpgid34. Outside observer has no
controlling terminal, ioctl gives ENOTTY25 and actual common _foreground is false.
Literal child reaped/container removed/all command statuses0. Raw report retained
under pre-fix/. Driver changes only unique evidence/source/wheel paths.

The primary Linux tcgetpgrp contract confirms the descriptor must identify the
calling process's controlling terminal and documents ENOTTY otherwise:
https://man7.org/linux/man-pages/man3/tcgetpgrp.3.html
Known recipient process fields can independently report its terminal device,
process group and controlling-terminal foreground group:
https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html
Both official Linux man-pages were independently read during this assessment.

Conclusion: confirmed generic Linux observer-ioctl defect, sufficient to block
this outside-observer path even for a genuine foreground recipient. This refines
3367e78 without claiming every later Claude geometry/stability/matcher guard now
passes or reconstructing unrecorded native subcall values. Source diagnosis is
not native delivery/capability acceptance and old failures stay immutable.

Manager-authorized minimal implementation scope is appropriate: use only known
owner PID's bounded proc stat, bind device/pgrp/tpgid to actual open pane TTY and
preserve birth/ancestry/terminal and before/after stability. Reject unknown/changed/
background values; do not equate absence or failed ioctl with foreground. No
harness branch/public API/dependency/process census/new requirement/epoch. Preserve
conservative non-Linux behavior until separately verified. Concrete source plus
meaningful negative/changed-state tests and literal OS verification still require
independent review before any new native case. No product edits by reviewer.
Reviewer native harness invocations0; one literal Python child/one removed private
Docker container used only to verify OS behavior.
