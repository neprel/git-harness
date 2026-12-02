# TASK-011 authorized directory-mode fault: candidate falsified

The experiment completed successfully as a fault investigation. It is a native
counterexample to the experimental writer-inode generation candidate, NOT a
passing adapter/lifecycle acceptance test. No product source changed.

Authorization: manager67531b8, repeated in native message. Existing proof modules
remain experimental; TASK-011 stays incomplete with empty capabilities.

## Reproduce

From works/:

```
uv run --locked python ../probes/TASK-011/run-native-probe.py native-writer-directory-fault.py NEW_EVIDENCE_DIRECTORY --image sha256:3e1fb03db5c1d86acbd024a3a6f42a7521932605da3620a4fb175621d870cf9e
```

NEW_EVIDENCE_DIRECTORY must be unused. Generator is
`generate-writer-directory-fault.py`; exact generated controller and complete
self-contained script are retained. Driver script creates a fresh Linux arm64
private HOME/PID/networknone container, no mounts, no-new-privileges, all capabilities
dropped except SYS_PTRACE for audit. Official pinned client0.165.0/Node22.19,
private fixed loopback provider and rejecting proxy are unchanged. Before each
native root invocation: real external IPv4/IPv6/DNS denial plus positive grandchild
loopback syscall audit. Full child socket audit remains active. A fixture-only
strace wrapper ADDS unlink/unlinkat/chmod/fchmodat/flock observation to the existing
network trace; it does not remove or replace network auditing.

## Effective fault and native identity

Raw evidence: native-writer-directory-fault/driver.json, report.json,
resume-controller.json, exec.trace, provider-requests.json and native-hooks.jsonl.

Controller and native peer both have effective UID0 and CapEff/CapPrm/CapBnd
0000000000080000 (only SYS_PTRACE), NoNewPrivs1. DAC_OVERRIDE, DAC_READ_SEARCH and
FOWNER are absent. Controller records native task IDs and matches unlink-denial
syscall TID66 to the verified native daemon's tasks. This is not a root-capability
bypass assumption: a separate owned canary unlink actually returns errno13, and
three native unlinkat calls for the exact root writer lock return EACCES.

Only the private writer-lock DIRECTORY mode changes: original0777 ->0500. The
fixture never writes/truncates native lock or transcript bytes, unlinks/replaces
native lock paths, or forces inode allocation. It creates/removes only its own
canary and publishes its own witness hardlinks. Native archive/unarchive/resume
perform ordinary native file operations themselves. Mode is restored in finally
before daemon shutdown; report verifies0777 restoration and canary cleanup.

## Observed counterexample

1. Exact native daemonPID62, birth19967746, boot3fbb5f82-fd8e-4123-b909-d39e37f93dc5,
   executable SHA256b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f
   holds native object(device86,inode603160). Existing witness classifies current.
2. Native archive unload removes root from loaded/list; unarchive reports notLoaded.
   Native unlink is denied by EACCES. Original writer path still exists, old pinned
   object has NO kernel locks, link count2, size0. Conservative helper returns unknown.
3. Ordinary same-ID resume/new completed turn succeeds under the SAME daemon PID,
   birth, boot, executable and coordinator inode603159. Native reacquires object
   (device86,inode603160), rather than creating a distinct inode.
4. A new capture and the OLD witness now both classify current. Report fields
   same_pinned_object_reacquired=true and
   candidate_reports_old_current_after_observed_unload=true expose the false old
   generation authority. Two complete root turns/four fixed local provider requests,
   zero provider rejections; no paid inference.
5. Directory restored, official daemon stop exit0, exact private updater PID90
   terminated by pidfd with matching executable hash/birth; full audited root exits0.
   Driver removes container and records container_removed=true.

The witness prevents freed-inode recycling but cannot prevent reuse of the still
existing native file after failed cleanup. Boot/PID/birth/nativeID/coordinator/
object equality and held FLOCK do NOT identify one uninterrupted acquisition.
Remembering an observed unlocked state would reject this trace but cannot protect
an unobserved unload/reacquire interval. Current directory permissions or current
ownership cannot prove that past interval did not occur. No timestamps, view PID,
current registration or daemon PID workaround is justified by this evidence.

## Consequence

Reject this candidate as a general runtime-generation/revocation authority. Keep
existing common alive-owner rejection and logical-writer history guards unchanged.
No common interface or lifecycle support is authorized. Independent TASK-021 should
assess exact94d295b evidence plus this immutable fault checkpoint before proposing
any stronger native primitive or explicit support boundary. Codex adapter remains
unadvertised; TASK-011, TASK-006 and TASK-018 stay open.
