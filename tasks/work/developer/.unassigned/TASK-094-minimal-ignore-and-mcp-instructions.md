---
id: TASK-094
title: Simplify generated ignores and stop AGENTS communication injection
priority: 1
points: 3
estimate_status: pending
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness/FEATURE-006"]
depends_on: ["TASK-090"]
---
# Objective
Simplify generated ignores and stop AGENTS communication injection under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [ ] Managed .gitignore contains only .harness/ by default, no leading slash/temp-prefix/multifile patterns; custom DIR is literal escaped directory plus slash, with all descendants ignored.
- [ ] Preserve unrelated user rules and tracked files; no deletion/untracking. Document direct FILE/external destination/symlink scope and deliberate Git inclusion without adding patterns.
- [ ] Stop creating/emitting the AGENTS communication block. Remove only a recognized previous block idempotently, preserving surrounding user bytes; absent file stays absent, unknown/customized/malformed content stays untouched with concise actionable reporting.
- [ ] Preserve native status/Stop/hooks, MCP configuration, user trust and normal CLI/help/prime; explain Antigravity session-only --settings overlay in affected guides without new AG behavior.
- [ ] Real Git check-ignore, idempotence/dry-run/custom-name/direct-layout and instruction-preservation controls pass; no Native matrix needed for these configuration edits.

## Progress
Created after owner approval; queued for one TASK-091–095 developer/reviewer estimate batch. Implementation is blocked until all scoped estimates settle, manager verifies and dependency/assignment prerequisites pass.
Mind: recalled NORM-001, native binding/result retention lessons and TASK-090 causal/privacy boundaries; no new duplicate capture.

## Estimation
Initial manager proposal: 3 points, pending. Developer proposes complexity/uncertainty/verification with completed analogies; reviewer agrees or counters once. Preserve initial points and rationale. No implementation authority from the provisional value.

## Review request
Normal initial submission to review/.unassigned after applicable component checks; corrections return directly to reviewer/1. TASK-095 holds integrated/final release gates; component acceptance must state any explicitly integrated verification limits.

## Review
Pending deliverable.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.
