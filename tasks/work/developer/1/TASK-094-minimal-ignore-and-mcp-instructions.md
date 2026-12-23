---
id: TASK-094
title: Simplify generated ignores and stop AGENTS communication injection
priority: 1
points: 3
estimate_status: agreed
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
ACTIVE: owner-approved CHANGE-021, settled full estimate batch (TASK-094 agreed3), successfully closed TASK-090 verified. Developer/1 assigned minimal generated-ignore/AGENTS cleanup and affected guides while TASK-093 is independently reviewed. Use only the escaped configured-directory rule, remove only recognized owned legacy instruction text, preserve user bytes/unknown blocks/native callbacks/MCP. Existing OpenCode review source remains frozen; handle direct concrete corrections when needed without editing reviewer-owned records. No owner-file mutation or new branch/PR/Native matrix. Product tests/docs and real Git synthetic controls are authorized; integrated release gates remain TASK-095.
Safe checkpoint `e9028c92250e16a52a4f041d54e0a958dd4aa844` (four config/test paths atop093candidate687). Minimum DIR rule and exact legacy-block cleanup implemented; first affected run114P/two stale test preconditions, corrected locally. Instruction cleanup negatives/docs and final owning verification remain. Preserved while handling reviewer093B1; no Native/profile mutations. Literal DIR linebreak is unrepresentable as one Git rule: scoped configuration refuses before writes rather than generating wildcards. Mind: TASK-090 config intent, NORM-001 and TASK-082 Git preservation controls apply; no duplicate capture.

## Estimation
Developer/1 proposes **3 points**, initial manager **3** preserved. Replace only the owned ignore block, remove only recognized generated instructions and preserve user bytes/custom layout/dry-run behavior; explain the existing Antigravity settings overlay without changing it. Real Git pattern checks and exact-block/idempotence/malformed-content negatives bound the work; no Native matrix. Comparables: completed TASK-082 (3, generated ignores/custom paths/real Git preservation) and TASK-088 (1, two prose replacements). This adds conservative legacy-block recognition to the former configuration seam and remains materially more than a wording-only correction.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **3 points**. 3 matches the existing configuration seam plus conservative legacy-block/user-byte preservation, comparable to082 and broader than088 prose-only work; no Native matrix is added. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Normal initial submission to review/.unassigned after applicable component checks; corrections return directly to reviewer/1. TASK-095 holds integrated/final release gates; component acceptance must state any explicitly integrated verification limits.

## Review
Pending deliverable.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.
