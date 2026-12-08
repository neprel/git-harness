---
id: TASK-021
title: Assess native runtime lease evidence and lifecycle blockers
role: manager
review_role: reviewer
executor: manager/1
worker: manager/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-006", "git-harness/FEATURE-007"]
depends_on: ["TASK-003", "TASK-005", "TASK-009"]
---

# Assess runtime lease evidence

## Objective and manager assessment

Independently assess the experimental lease candidate and known failure cases,
not the unfinished Codex adapter. Immutable initial evidence checkpoint: 94d295b;
private product components: 86bf6f1. [Candidate and explicit proof gaps](../../../probes/TASK-011/lease-contract-candidate.md)
and [native findings](../../../probes/TASK-011/findings.md) are the inputs.

Manager assessment: current evidence is insufficient to authorize shared-code or
specification changes. Alive-owner rejection remains unchanged. An inode witness
must not be accepted as a generation proof if native cleanup errors permit reuse,
callback authority is mutable, or the platform cannot prove ownership. Distinguish
logical native writer activity from one exact runtime's lease revocation.

## Acceptance criteria

- Independently check immutable source/probe provenance and which claims are
  actually demonstrated; preserve original evidence and prior corrected oracles.
- Assess inode reuse/revocation, coordinator ordering, kernel owner identity,
  witness tampering/link/foreign-boot cases, read-only probing and cleanup lifetime.
- Assess Start/End lazy timing, timeout/cancellation/parent-death ordering and exact
  old callback binding. Do not infer old authority from today's descriptor.
- Evaluate the approved private directory-mode native unlink-failure experiment.
  Developer owns the first run; do source-only review until its final checkpoint,
  then reproduce decisive cases independently if needed in separate private fixtures.
  Effective permission denial must be proved; no native bytes or lock paths replaced.
- Record verified Linux limits and unproved macOS behavior. If proof fails, state
  that outcome; do not weaken the acceptance target to force a viable contract.
- Conclude whether a safe neutral design is established, which concrete proof gaps
  remain, and whether any future substantial specification/contract proposal is needed.
- No common/runtime code, current-spec edits, adapter capability advertisement,
  native-client patch, trust bypass, user session access or paid inference.

## Execution and review scope

Manager submits the conservative assessment and exact evidence links to reviewer/1.
TASK-011 stays assigned/incomplete; this is not partial adapter acceptance. Use
probes/TASK-021/ for independent findings/reproduction and record results here.
All native experiments retain existing positive audit, network denial/mock provider,
private home/PID namespace, bounded limits and complete cleanup. Coordinate native
runs with developer's fault checkpoint to avoid concurrent experiments.

## Review

Reviewer/1 may accept this evidence assessment with a qualified or negative design
conclusion. Acceptance authorizes no common implementation or support boundary.
If accepted, move to tasks/done/manager/TASK-021.md and adjust link depth.

### Independent review, 2026-11-28

Accepted by reviewer/1 with a negative design conclusion. Exact initial94d295b
source/evidence and final fault6d93c27 verified. Independent exact-script native
Linux arm64 replay reproduces effective directory permission denial, native
unload/unlock, same-daemon same-inode reacquisition and false old-proof current.
No safe neutral runtime-generation design is established. Preserve existing
alive-owner rejection and logical-writer history guards. Additional tampering,
immutable End binding, parent-death/cleanup and macOS proof gaps remain.

[Independent assessment and reproducible evidence](../../../probes/TASK-021/review.md).
Acceptance authorizes no common/specification implementation or adapter support.
TASK-011 and TASK-018 remain open. Owner LICENSE and original evidence preserved.
