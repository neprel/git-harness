---
id: TASK-082
title: Generated ignore paths and default local-history exclusion
priority: 1
estimate_status: agreed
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
Active:077 closed at acceptedb38e5a36. Developer/1 assigned narrow approved019 generator/history-default/docs correction; agreed3-point estimate settled ine2b0ba92. Next implement and run proportional Git/configuration checks; do not reimplement portability or mutate owner profiles.
Mind(manager): reused019 producer-path research and prior notes; no new reusable mechanism to capture.

## Review request
Initial submission review/.unassigned with exact revision and affected tests; manager routes reviewer2. Corrections directly original reviewer. Use approved019 for changed006/005 and coordinated018/current for unaffected behavior.

## Review
Pending.

## Decisions
Owner explicitly approved019 and3-point task on2026-12-22. Routine implementation/investigation/isolated tests/local task-owned commits authorized; no intermediate grants, new PRs/push/publication or owner-profile mutation. Manager owns remote integration/release and applies018 before019. Do not interrupt077;082 is a mandatory081 dependency.

Owner clarification: preserve existing working portable-history/Git handoff; this task changes default ignore and documentation only. Explicit user inclusion still works and existing tracked files stay tracked; do not reimplement portability.

## Estimation
Developer/1 proposes **3 points**; initial planning **3 points** preserved. Named reviewer: reviewer/2. This is a current remaining-release prerequisite, not product acceptance or retrospective agreement.
Narrow existing generated-block correction: literal configured paths, temp-producer coverage and history collisions need actual git check-ignore controls, idempotence/dry-run/symlink checks and user-facing explicit-inclusion docs. Existing history portability and tracked files remain unchanged. Comparables: TASK-065 (3, bounded selective/idempotent configuration preserving user files) and TASK-076 (5, wider path semantics plus a runtime state machine). No new lifecycle, Native matrix or portability mechanism is included.
Mind(developer estimation): recalled NORM001, saved-config-runtime-identity, worker-termination-cleanup and native-oracle-contract using focused rg/semtools retrieval; capture none (sizing approved scope, no new reusable technical finding).
Reviewer/2 agrees **3 points** (initial 3 preserved). Bounded `CHANGE-019` managed `.gitignore` update (anchored history rules, `DIR=history`/filename collision guards, retained temp-prefix rules, explicit-inclusion docs) verified via real `git check-ignore --no-index` tests without Native matrix or portability redesign directly matches comparable `TASK-065` (3). Mind(reviewer/2): reused NORM-001; capture none.
