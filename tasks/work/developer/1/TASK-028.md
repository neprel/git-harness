---
id: TASK-028
title: Implement native macOS parity and hosted verification
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-003", "git-harness/FEATURE-006", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-011", "git-harness/FEATURE-012", "CHANGE-011"]
depends_on: ["TASK-017", "TASK-018"]
---

# Native macOS parity

## Source and scope

Owner-approved [CHANGE-011](../../../../specs/changes/CHANGE-011-macos-native-parity/CHANGE.md).
Product commands run from works/. Evidence belongs in probes/TASK-028/.
Specification/task review must pass before implementation. TASK-016 release
assembly is held; only this task becomes active after that review.

## Acceptance criteria

- [ ] Inventory official macOS artifacts for the existing five native pins and
      minimum adapter/test portability gaps. Report concrete blockers and any
      material proposed correction before implementation; do not guess behavior.
- [ ] Existing config/init/check/message/watcher/timer/sync/run/stop functions work
      on macOS with the same specified semantics and actual delivery outcomes.
      Use the existing adapter interfaces, history model and shared transports.
- [ ] Real client integration scenarios and the shared history cycle run on free
      standard GitHub-hosted macOS and Linux runners with the same functional
      criteria. Retain the existing identical portable Python matrix.
- [ ] Use disposable private state, fixed local mocks, no paid inference or real
      credentials; preserve required isolation and verified cleanup. Do not invoke
      or modify the owner's local native clients, including version/help checks.
- [ ] Verify actual native macOS artifacts, registration/identity, transport,
      import/export and receiving-context behavior. No Linux-container substitute,
      fake native pass, silent required skip or weakened functionality.
- [ ] Keep observations stable and OS-appropriate; no new public commands, defaults,
      history schema or transport design. Additional dependency/interface/scope
      changes require manager/owner coordination under existing instructions.
- [ ] Preserve accepted Linux behavior/evidence. Record exact hosted commits,
      versions, architecture, commands, outcomes and remaining limitations.
- [ ] Original reviewer independently accepts source and hosted functional proof;
      update actual support documentation, without claiming unverified modes.

## Execution

Pending specification review. No local Native or hosted dispatch authorized yet.

## Review

Pending reviewer/1.
