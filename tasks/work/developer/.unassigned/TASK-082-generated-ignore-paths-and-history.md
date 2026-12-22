---
id: TASK-082
title: Generated ignore paths and default local-history exclusion
priority: 1
estimate_status: pending
points: 3
worker: developer/1
reviewer: reviewer/2
change: CHANGE-019
specs: ["git-harness/FEATURE-006#R1", "git-harness/FEATURE-005#R2"]
depends_on: ["TASK-077"]
---
# Objective
Generate correct local-artifact ignore rules, including history by default, without hiding public configuration or changing stored history.

## Scope
Implement approved CHANGE019 replacements and producer-path findings. Retain actual configuration temporary-prefix, direct/nested worker/runtime coverage; add literal configured history rules with collision-safe omission/narrowing. Preserve descriptor/saved triggers and unrelated user rules, scope writes to existing generated launch-directory managed block. Document custom paths/external config limits and explicit Git inclusion for history transfer. No history deletion/untracking, arbitrary recursive profile edits, dependencies or Native matrix.

## Acceptance criteria
- [ ] Real Git check-ignore checks default/direct/nested/custom layouts and history-name/file collisions: actual history and temporary artifacts ignored while descriptor/saved configuration remains visible under generated rules.
- [ ] Reconfiguration updates only the managed block, is idempotent, respects dry-run/symlinks/escaping/user rules and supported external-directory limits; no unsupported blanket ignore or negation overriding user rules.
- [ ] Actual temporary producers retain needed coverage; docs explain history default and deliberate Git inclusion without automatic Git actions/deletion.
- [ ] Proportional config/Git/atomic-write/docs checks pass and independent reviewer accepts exact task-owned source. Integrated CI/build/release remains081.

## Progress
Queued after active077 closes; dependency prevents concurrent identity/configuration work. Owner approval and independent spec PASS recorded in CHANGE019. Next: manager activates eligible assignment; no implementation before dependency closure.
Mind(manager): reused019 producer-path research and prior notes; no new reusable mechanism to capture.

## Review request
Initial submission review/.unassigned with exact revision and affected tests; manager routes reviewer2. Corrections directly original reviewer. Use approved019 for changed006/005 and coordinated018/current for unaffected behavior.

## Review
Pending.

## Decisions
Owner explicitly approved019 and3-point task on2026-12-22. Routine implementation/investigation/isolated tests/local task-owned commits authorized; no intermediate grants, new PRs/push/publication or owner-profile mutation. Manager owns remote integration/release and applies018 before019. Do not interrupt077;082 is a mandatory081 dependency.

Owner clarification: preserve existing working portable-history/Git handoff; this task changes default ignore and documentation only. Explicit user inclusion still works and existing tracked files stay tracked; do not reimplement portability.

## Estimation
Pending developer/reviewer batch under owner-required task-estimate policy. Initial planning points retained above; current active077 work preserved at safe checkpoint. No claim of historical estimation agreement.
