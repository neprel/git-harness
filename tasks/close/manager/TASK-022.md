---
id: TASK-022
title: Assess exact activation ownership proposal
role: manager
review_role: reviewer
executor: manager/1
worker: manager/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-006", "CHANGE-004"]
depends_on: ["TASK-003", "TASK-009", "TASK-021"]
---

# Assess exact activation ownership proposal

Manager submits [CHANGE-004](../../../specs/archive/CHANGE-004-activation-ownership/CHANGE.md)
for independent source/evidence-only design assessment. This is a substantial
architecture/semantic decision proposal, not an owner clarification. Current
specifications and existing common guards remain authoritative.

## Acceptance criteria

- Check the concrete common alive-process guard and exact independently reviewed
  OpenCode/Pi evidence. Preserve TASK-021's negative inode conclusion.
- Assess whether the optional three-state contract can be made safe; identify
  exact missing owner-binding, monotonic revocation and mutation-ordering proof.
  Do not mistake fixture labels, peer identity or a snapshot for that proof.
- Explicitly assess allowing registered-view supersession while a separate
  logical backend remains alive, against current requirements. Do not relax
  history writer/duplicate-launch safety or claim native inactivity.
- Record a precise verdict: ready for owner decision, revisions required, or
  no safe design established. A negative assessment is acceptable.
- No native launches, product/common edits, current-spec edits, capability
  advertisement, owner approval or implementation approval in this task.

## Manager assessment

Current evidence is insufficient for implementation. The proposal separates a
potential neutral contract from the unproved adapter-specific owner binding,
proof lifetime and mutation behavior. Reviewer must challenge these gaps rather
than infer them solved. Any owner question must concern a concrete reviewed
proposal; no approval is requested before this assessment.

## Review

Record assessment here and link focused supporting findings in probes/TASK-022/
only if needed. Keep existing TASK-014 source/evidence verdict independent.
Acceptance of this assessment authorizes no implementation. If accepted, move to
tasks/done/manager/TASK-022.md and adjust link depth; CHANGE-004 remains proposed
until its own owner/lifecycle conditions are met.

### Independent assessment, reviewer/1, 2026-11-28

Assessment completed and accepted with negative design conclusion. Exact6b98061
proposal requires revisions; no safe implementable contract is established and
it is not ready for owner implementation approval. Blocking points: actual Core
label/owner enrollment, native-vs-Core mutation linearization/crash ordering,
monotonic revocation/proof lifetime, and explicit live-backend semantic exception
to FEATURE-002 R3. Current evidence is correctly qualified but does not solve
these points. [Concrete source/evidence findings](../../../probes/TASK-022/review.md).
No native launch/product/common/current-spec edit, support or owner approval.
CHANGE-004 stays proposed; existing guard and TASK-021 inode rejection stand.
Completing TASK-022 authorizes no implementation. LICENSE preserved.

### Source-only re-review, reviewer/1, round 2

Exactdd7932d materially addresses D1-D4 at model level, with explicit R3 policy
exception and conservative snapshot/unknown boundaries. Policy choice is now
concrete; implementation contract still requires revisions: separate explicit
user stop from captured callback cleanup, finish durable-intent CAS/completion/
duplicate recovery rules, and define accurate read-only check consistency.
[Round-two findings](../../../probes/TASK-022/round2.md).
Original accepted negative assessment remains unchanged; task stays done and
CHANGE-004 proposed. No native/code/current-spec edit or owner/implementation
approval. Policy-only approval, if considered, must grant no implementation
authority. LICENSE preserved.

### Source-only re-review, reviewer/1, round 3

Reviewed0c9242f plus final proof-entry/no-descriptor clarificationscfdc94a.
Prior blockers are resolved at design level; narrow policy and conditional
neutral contract are ready for explicit owner decision. [Readiness assessment](../../../probes/TASK-022/round3.md).
No owner/implementation/native-support approval is granted. Adapter provenance,
actual enrollment/recovery/races/resource limits remain mandatory implementation
and support proof gates. Existing current specs/guards, TASK-021 rejection and
all earlier qualified/negative verdicts stand. Original TASK-022 assessment
remains done; CHANGE-004 stays proposed pending owner. No native/code/current-spec
changes. LICENSE preserved.
