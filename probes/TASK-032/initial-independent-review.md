# TASK-032 initial independent source review

Reviewer/1,2026-12-07. Preliminary only; no acceptance or correction verdict.
Read TASK-032 and relevant current R6 constraints. Parent TASK-030/031 are done.
Original run evidence remains in their existing probes; no additional fetch.

Inspected native_isolation._run_traced/run_audited_client, Processes.spawn/
capture/close, OpenCode runner/root-family controller and Antigravity capsule.
Linux _run_traced launches strace -f with pipe stdio, then communicates before
owned cleanup/audit. Its tracked Popen is the tracer, not the controller. Darwin
uses existing file-backed Processes.capture. That helper waits its root before
cleanup, then snapshots bounded file sizes; it avoids inherited-pipe EOF waits.
Replacing Linux communicate with capture alone would still wait a tracer kept
alive by followed descendants.

Read developer's existing /tmp/task032-traced-root-control.py/.log: an ordinary
controller exits7 while its known child remains held at a Unix socket; real
strace stays alive and _run_traced is pending, then child release allows returned7
and both processes end. This distinguishes controller/tracer/descendant lifetime;
it does not by itself prove an unintended helper behavior, given full descendant
network auditing, or attribute either historical CI stall. Reviewer did not run
this experiment or any native client.

Controller-internal waiting is separately possible: OpenCode family controller
closes server stdin and waits with no deadline on its passed path before writing
the final report. No saved CI stack/progress identifies whether that controller,
the tracer or inherited stdio blocked. Earlier Antigravity stall follows a
different first incomplete controller; no common-cause claim is justified.

Task explicitly prohibits patching merely a plausible synthetic scenario.
Preserve network audit scope, original-owner/normal-exit/no-forced-success and
cleanup/error semantics. Need concrete defect/boundary evidence or a useful
content-free next observation before a correction verdict. No new experiment,
product/test edit, timeout, framework, native replay or CI action by reviewer.

## Manager-authorized correction scope

Manager subsequently authorized a minimal helper correction for the reproduced
failure-to-cleanup coupling: controller exit7 is positively established while
the known held descendant keeps tracing/capture pending. This is the authorized
latent defect scope; no further approval/acknowledgement gate applies. Final
review will verify actual controller status, error propagation, complete network
audit, cleanup and no forced success against the coherent submitted source.
Historical root exit and inner waits remain unknown. No correction is submitted
yet; the earlier source analysis is retained as preliminary history.

Manager further limits this to positively failed-root error cleanup. Following
live descendants on a successful root is intentional: no root0 shortcut,
truncated audit, forced success or changed normal child lifetime is authorized.
Failure-path return/audit/error cleanup needs direct proof; the different
controller/tracer lifetimes alone do not satisfy final acceptance.

## Superseding narrow proof and scope

Manager stopped the proposed detached-tracer/process-enumeration architecture;
no such change is authorized. Read the distinct existing ordinary control
/tmp/task032-tracer-exit-control.py/.log: the actual default-f tracer is killed
after tracee readiness, wait returns-9, the exact tracee remains alive holding
stdio, and old capture is pending until manual tracee release. It then returns
-9 with exact stdout/stderr and an audit file. This establishes exited-tracer
versus pipe-EOF coupling, unlike the earlier live-tracer observation.

Manager authorizes only minimal reuse of existing Processes.capture with
unchanged tracing flags, subject to healthy full-audit/error-status/cleanup proof.
Reviewer has read this distinct control but not executed it. Final source is
not yet submitted. Neither control establishes the historical CI inner state.

## Working capture patch — prelaunch error finding

The initial working diff reuses owned.capture with unchanged strace-f argv and
audit finally. Independently invoked _run_traced with a nonexistent tracer in
an ordinary temporary Workspace; no executable launches. Working patch raises
IsolationUnavailable("native syscall audit was not produced"), while exactaa41
helper loaded from Git in the same separate Python process raises original
FileNotFoundError. Moving spawn inside the try makes audit finally run even when
no child ever started. This masks the primary launch error, contrary to AC3's
error-propagation preservation. Developer/manager notified with concrete results;
request preserves prelaunch/setup errors and auditing after actual spawn. This
is an early working-source finding, not a formal task return or speculation about
the CI. No reviewer source edit, native or real-strace execution.
