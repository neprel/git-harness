---
id: TASK-091
title: Preserve logical agent identity across runtime transitions
priority: 1
points: 8
estimate_status: pending
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-006", "git-harness/FEATURE-009", "git-harness/FEATURE-012"]
depends_on: ["TASK-090"]
---
# Objective
Preserve logical agent identity across runtime transitions under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [ ] Keep an existing valid agent_id across restart, harness/root/SID changes and copied-descriptor handoff; create it once for a new descriptor, without a new reset/rename command.
- [ ] Use one private generation in existing ownership proof/receipts for true transitions; idempotent same-runtime calls reuse it. Keep PID/birth/boot/harness/SID/profile checks, no public field or new registry.
- [ ] Propagate captured generation through workers/fingerprints, pending bindings, original callbacks/cleanup and native receipts; same-process A-B-A cannot revive an old action or stop successor workers.
- [ ] Atomic publication/recovery distinguishes committed private generations even with identical public descriptor bytes; preserve previous history locators and safe legacy handling without label-only adoption.
- [ ] Affected Core/adapter/worker/configuration controls pass, including realistic concurrency/crash/legacy negatives; update concise affected guides. Integrated Native/release gates belong to TASK-095.

## Progress
Created after owner approval; queued for one TASK-091–095 developer/reviewer estimate batch. Implementation is blocked until all scoped estimates settle, manager verifies and dependency/assignment prerequisites pass.
Mind: recalled NORM-001, native binding/result retention lessons and TASK-090 causal/privacy boundaries; no new duplicate capture.

## Estimation
Initial manager proposal: 8 points, pending. Developer proposes complexity/uncertainty/verification with completed analogies; reviewer agrees or counters once. Preserve initial points and rationale. No implementation authority from the provisional value.

## Review request
Normal initial submission to review/.unassigned after applicable component checks; corrections return directly to reviewer/1. TASK-095 holds integrated/final release gates; component acceptance must state any explicitly integrated verification limits.

## Review
Pending deliverable.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.
