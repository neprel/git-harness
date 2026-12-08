# TASK-044 independent audit/reap assessment

Reviewer: reviewer/1. In-work manager-requested assessment; no task acceptance or transition.
Inputs: correction-exit-readiness/REVIEW.md and RESULTS.md, source manifest
3b905b1495fea9bcb0788559469698a422c6974c2ec2f2b7a0cb1c9142d337ff,
scripts 08eb4222e71ff8741da9d7862b094c6a44b2e877d2a07aaa39ff8bd375c156b7.
Product wheel aa71ea03 unchanged. Historical failures remain failures/incomplete.

## Finding and minimum next action

The available evidence does not establish an audit-wrapper defect. A private
ordinary Python child reproduced dead/blank without strace, while the same child
under the exact existing audit obtained explicit final status0. Thus strace is
not necessary for the observed condition, and removing the audit is unjustified.
The image has a relevant known tmux/libutempter lost-SIGCHLD defect. The smallest
source-backed correction target is the existing tmux test prerequisite, using
upstream fix fa5f3cef3d651b0eb9abfa77fc37ccade81679b5 (or an existing-tool build
containing it), not a product change, status shortcut, new monitor or audit redesign.
Manager should coordinate that existing-tool correction/provenance before another
native run; no dependency installation or source change is authorized by this review.
A version label alone is insufficient: confirm the actual build contains the fix.
After correction, an ordinary child check can establish explicit reaped normal0
under the unchanged audit before considering affected native verification.

## Evidence

* Original correlated Core35 is zombie, kernel exitword0, PPid34, TracerPid0;
  tmux34 is traced by27, pane dead1/statusblank/signalblank. Kernel0 does not
  substitute for tmux's final reaped status. Existing network-only trace cannot
  establish waitpid/ptrace ordering. Signal substring counts are not event counts.
* Existing _run_traced invokes the original network syscall filter, waits the
  tracer, cleans its owned group, then audits destinations. Processes.capture uses
  TemporaryFile output, not blocking output pipes. No demonstrated pipe deadlock.
* First ordinary control: files/report.json and direct/result.json show child12
  dead1/statusblank through a two-second diagnostic observation. existing_audit/
  result.json shows child259 dead1/status0 with unchanged strace6.1 audit. These
  are ordinary controls, not native gate passes; bounded observation adds no
  product deadline. container.json/control.log preserve exact command and results.
* image-linkage.json verifies exact image dcad5a3f, tmux3.3a-3 and
  libutempter0:arm64 1.2.1-3, with dynamic linkage to libutempter.so.0.
* Exact previously retained tmux3.3a source calls utempter_remove_record before
  closing pane fd, but has no compensating SIGCHLD there. Its event handler reaps
  waitpid children on SIGCHLD and then sets PANE_STATUSREADY.
* Debian libutempter1.2.1 original iface.c lines83-114 sets SIGCHLD to SIG_DFL,
  waits only for its helper, then restores the saved handler. A different child
  exiting during this window can lose the notification that drives tmux reaping.
* Official upstream issue4559 reports this zombie condition with utempter and
  timing sensitivity; maintainer fix adds kill(getpid(),SIGCHLD) immediately after
  utempter_remove_record at the two existing tmux cleanup sites. Reporter confirms
  corrected reaping. Unchanged primary patch/API evidence and provenance are in
  upstream/. Debian source archive fetched over HTTPS; no signature verification.
* One followup direct ordinary control prepared to inspect and signal only its
  own verified server did NOT reproduce: explicit status0 appeared before any
  intervention. No SIGCHLD was sent. reap-files/ and reap-container.json retain
  this negative result; it must not be claimed as causal signal-intervention proof.

This is a concrete known-defect match and correction candidate, not a captured
proof that the historical native child exited inside libutempter's signal window.
Do not add process tracing infrastructure to close that unnecessary uncertainty.
Both ordinary runs used the existing image and existing isolation verification:
loopback connected; child IPv4/IPv6/DNS denied with errno101. Zero native coding
clients, zero inference. Private containers removed, copy/cleanup results retained.

## Requirement and scope checks

FEATURE-011 R7 separately requires denying and verifying non-loopback access,
failing attempted external-provider connections, and the same local audit.
Network confinement prevents traffic; the destination audit detects attempts.
These are not demonstrated redundant constraints. Removing attempt detection is
a contract conflict, not a permissible cleanup. No broader cybersecurity scope
is required. Preserve exact normal0, blank pending, named-signal/nonzero failure,
real error/cancellation behavior, and unbounded existing exit semantics. Add no
new deadline, polling framework, native-exit allowance or runtime requirement.
Task remains work; Claude/cycle remain incomplete/held. No source/oracle edits,
index/commit/push/dispatch, new dependency, or native client run by reviewer.
Root LICENSE remains fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.

Primary references: https://github.com/tmux/tmux/issues/4559 and
https://github.com/tmux/tmux/commit/fa5f3cef3d651b0eb9abfa77fc37ccade81679b5 .
