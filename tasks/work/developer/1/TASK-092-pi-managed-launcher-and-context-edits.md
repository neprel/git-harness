---
id: TASK-092
title: Support managed Pi launch and valid no-content context edits
priority: 1
points: 5
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness/FEATURE-003", "git-harness/FEATURE-005"]
depends_on: ["TASK-090"]
---
# Objective
Support managed Pi launch and valid no-content context edits under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [ ] Ordinary run supports direct declared npm entry and the verified managed installer wrapper without user PATH/env workarounds; preserve wrapper Node/PATH/install-root/extension/resume choices.
- [ ] Validate the bounded wrapper recipe/layout/pointer/package and actual resulting runtime independently; unknown inputs get precise refusal, no arbitrary shell resolver, install/version allowlist or preflight execution.
- [ ] Decode valid context_edit records for null edits of earlier empty assistant error content; preserve physical prefix, selected branch, canonical content, provenance and idempotent cursors with explicit omission/loss accounting.
- [ ] Invalid links/targets/replacements or semantic nonempty edits produce precise refusal without private content, Native file rewrites, cursor resets or invented SIDs.
- [ ] Synthetic owning launcher/history controls and adequate isolated changed-property verification pass; document support/limits. Never copy owner history into tests/probes or run against the owner profile.

## Progress
ACTIVE: required TASK-090 successfully closed; approved CHANGE-021 and all-five estimate batch verified, TASK-092 agreed5. Developer/1 assigned independent Pi launcher/context-edit correction while TASK-091 is in reviewer/1 component review. Do not change reviewer-owned TASK-091 records; concrete091 corrections remain direct if requested. Preserve candidate source/owner/shared-index state. Product code/tests/docs belong in works/; no new branch/PR, owner-profile execution or live history copies. Use sanitized synthetic controls and approved isolated verification, with integrated Native/release gates in TASK-095.
Mind: apply TASK-090 Pi structural findings, NORM-001 and native result/binding-retention lessons; capture only new reusable facts.

## Estimation
Developer/1 proposes **5 points**, initial manager **5** preserved. Two reproduced Pi compatibility predicates have a narrow approved mapping: exact managed-wrapper dispatch preserving actual Node/profile/environment, and null context edits of empty error content preserving tree/cursor/provenance. Uncertainty is bounded recipe drift and prefix/branch validation; arbitrary shell resolution and semantic content edits remain excluded. Verify with synthetic launcher/codec positives and refusal controls, with changed real Native properties integrated in TASK-095. Comparables: completed TASK-075 (5, native startup/preflight and verified process association) and TASK-078 (5, captured-origin lifecycle ordering). This reuses existing adapter/codec mechanisms rather than introducing general history editing.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **5 points**. 5 matches two bounded adapter compatibility predicates with established source causes and owning branch/cursor/launcher controls, comparable to075/078; arbitrary shell interpretation and semantic edits remain excluded. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Normal initial submission to review/.unassigned after applicable component checks; corrections return directly to reviewer/1. TASK-095 holds integrated/final release gates; component acceptance must state any explicitly integrated verification limits.

## Review
Pending deliverable.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.
