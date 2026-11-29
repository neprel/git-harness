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

## Common foreground correction accepted as a source component

Reviewer/1 independently inspected runtime4268859, its changed tests and delivery
documentation, and executor evidencea503f35. The Linux helper reads only the known
PID's bounded proc stat, parses command names containing spaces/parentheses,
rejects unknown/dead/malformed/background state, and binds the returned device to
an opened character TTY. Group equality, kernel group, stable proc birth/session/
terminal state, original OS owner birth, pane ancestry and path/descriptor device
identity remain required. Non-Linux retains conservative ioctl behavior. No
harness-name branch, process enumeration, API/dependency/config/default change,
readiness inference or unknown-to-safe conversion was introduced. Common send
framing, input comparison, post-paste validation, Enter and uncertainty rules
remain unchanged. No demonstrated source defect remains in this component.

Independent exact4268859 snapshot:50 focused tests on Mac3.13 and50 on offline
LinuxARM3.12 pass, including26 new parser/refusal/state-change cases. Linux Ruff
passes. Focused coverage is diagnostic only; independently recomputed executor
full-suite actual branch fractions85.6091% Mac/85.7614% Linux and inspected2365
passed/6 native deselected each. Source archive digest matches executor archive.
All81 runtime files match exact Git source, wheel27611ebb and sdistf2e00493;
29 distribution checks and8 clean public-wheel checks independently pass.
Commands/logs and package parity JSON are retained alongside this report.

Independent candidate-driver.py reuses our frozen pre-fix literal Python child
probe with only exact candidate wheel/evidence paths changed. Fresh private
image456/networknone/no mounts:child33 owns actual PTY, inside ioctl=pgrp=kernel
tpgid33; observer terminal absent and ioctl still ENOTTY25. Actual installed
common _foreground now returnsTrue. Child reaped, container removed, all command
statuses0; no native harness/model invocation. This directly verifies the common
OS defect correction, preserving the old false result under pre-fix/ unchanged.

Accept this source component only. Neither this literal OS result nor source
review proves subsequent Claude geometry/cursor/two-frame stability predicates,
actual native Core delivery or fresh import inactivity. Both failed native runs,
R1 import finding and all prior history remain preserved; TASK-012/public caps
remain open. Test-only observer preparation has separate manager authority and
requires exact source/installed-origin preflight before any native execution.
Reviewer changed no product files and invoked no native harness.
