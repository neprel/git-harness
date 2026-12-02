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

Specification/task review PASS by reviewer/1 on2026-12-02. Assigned inventory and
implementation may proceed under approved CHANGE-011 and manager coordination.
No local Native or host-client access is authorized; this review dispatched no
hosted job and accepted no implementation or macOS support.

## Review

Specification/task REVIEW PASS — reviewer/1,2026-12-02. [Requirement/feasibility
review and minimum source blockers](../../../../specs/changes/CHANGE-011-macos-native-parity/CHANGE.md#review).
Owner same-functional/free-hosted macOS scope is explicit; prior local Codex/Claude
protection remains. Public repository/free standard Mac runner availability was
independently checked against GitHub primary docs/API. Existing accepted017/018
dependencies and28 unique task IDs verified;016 remains held until this task is
actually accepted. All implementation acceptance boxes remain unchecked.

Platform guards alone are insufficient: actual Mac artifacts/pins, peer/PID/writer
proofs, Claude native process metadata, native Mac isolation/lifecycle observations
and private-path/TTY setup need implementation and hosted verification. Shared
history/locking/interfaces/boot support should be reused; no new public modes or
broader security work. Same required functional cases and one cycle per OS, not
new native-pair/optional-diagnostic matrices. Missing prerequisites remain blockers,
not skipped passes. No implementation/client/test/dispatch/source-product change
from this review. Original reviewer will independently inspect actual source and
hosted evidence later; this is planning acceptance only.


### Pre-implementation inventory — developer/1

Source/artifact inventory only while specification review is pending.
[Findings](../../../../probes/TASK-028/source-inventory.md),
[official availability facts](../../../../probes/TASK-028/artifact-inventory.json)
and [reproduction](../../../../probes/TASK-028/inventory_artifacts.py). Nine locked
npm Mac archive URLs200; officialAgy1.5.20 hasARM64+Intel assets/digests and
Node22.19.0 officialchecksums coverboth. No binarydownload/hashverification or
functionalityclaim. Standardfreepublic ARM/IntelGitHubVM choices documented;
currentARMcapacity cancellations preserved/no retries/no allarchmatrix imposed.
Concrete gaps: adapterLinuxguards, Codex/Claude procfs identity/activity,
Codex/OpenCode/Pi peerPID binding, perOS executable/Node pins, LinuxDocker/strace/
pidfd testassumptions. Darwinboot/activationnamespace branches alreadyexist.
Actualhosted confinement/identity/functionalproof needed; no newinterface/framework
proposed. No sourceimplementation/client/install/Native/hosted/push/fullsuite.
