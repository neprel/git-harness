---
id: TASK-013
title: Implement OpenCode adapter
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-009", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010"]
---

# Implement OpenCode adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-013/`.

Implement TUI plugin lifecycle, API transport and official history transfer.

## Acceptance criteria

- [ ] Plugin registers resumed session and actual target.
- [ ] Queue behavior and no implicit service launch verified.
- [ ] Native import/export and resume tested.
- [ ] TUI cleanup and nested discovery documented.

- [ ] Implement all common Harness methods in works/src/git_harness/harnesses/opencode/adapter.py; keep plugin.ts and native history conversion in that package.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [ ] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Execution

Assigned by manager/1 as next independent implementation after TASK-012 completes current error-boundary/final verification and commits an immutable clean evidence checkpoint. Dependencies TASK-001/TASK-004/TASK-009/TASK-010 are accepted; TASK-011/TASK-012 remain incomplete and are not dependencies. Keep one implementation active. Verify exact pinned OpenCode v2 CLI/plugin/API and public source against TASK-001 evidence; do not confuse legacy opencode-ai schema or observed newer installed client with the pin. Keep native logic/plugin/resources/history inside its package, preserve license provenance and use official export/import (no direct database writes). Prove active route, resume/session switch, actual dispose/cleanup versus server remaining alive, nested discovery, bounded queued delivery and no service launch during probe/send. Use private pinned-client mock-provider fixtures with mandatory positive child syscall audit, external denial and cleanup; no user state, inference, trust bypass or guessed socket/path/body. Full native evidence and unsupported boundaries remain explicit. Any verified extension-owned runtime generation contract requires concrete evidence and manager coordination before common edits; do not reuse falsified inode authority, timestamp identity or current-owner callback guesses. Record probes/TASK-013/ and submit original reviewer/1 only after criteria verified. TASK-006 policy/TASK-018 stay open; preserve owner LICENSE and prior adapter checkpoints.

## Review

Record independent findings and acceptance or rejection.
