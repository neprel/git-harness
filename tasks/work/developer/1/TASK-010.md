---
id: TASK-010
title: Implement config and prime
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-006", "git-harness/FEATURE-011"]
depends_on: ["TASK-003", "TASK-005"]
---

# Implement config and prime

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-010/`.

Implement works/src/git_harness/commands/config.py and works/src/git_harness/commands/prime.py separately. Use Harness.configure for native integration.

## Acceptance criteria

- [ ] Repeated config does not duplicate or overwrite unrelated settings.
- [ ] Custom config directory and nested targets work.
- [ ] Prime stays under 200 words.
- [ ] Trust and timeout requirements documented.

- [ ] Config has no concrete harness installation branches; a fake harness provides its own resources.

- [ ] Test selective hook merge, preserve unrelated entries and reject invalid existing configuration. Do not package JSON configuration templates.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 after independent acceptance of TASK-003/TASK-005, as next implementation while TASK-009 receives isolated exact-revision review. Finish the existing TASK-018 deterministic branch-gate verification at this boundary without adding a duplicate gate, then proceed with TASK-010 as the sole implementation. Follow FEATURE-006 R1-R6 and FEATURE-001 config/prime defaults. Keep native resource paths/fragments/installation inside adapters through Harness.configure; use a fake harness to verify shared orchestration, owned selective merges and installed-wheel resources without claiming built-in native integration support before adapter tasks. Validate before writes, preserve unrelated settings/order/symlinks and conflicting user-owned TypeScript files, make dry-run read-only and repeated config idempotent. Keep managed instructions under 100 words and prime at most 200 words with all ten commands and sender/reply/default/foreground examples. Use only private temporary configs/fixtures; do not install into the owner workspace or home while testing. Record evidence in probes/TASK-010/ and submit to original reviewer/1. Returned TASK-009 corrections retain priority at a safe separate boundary. TASK-006 stays incomplete pending owner policy; TASK-018 stays open; preserve root LICENSE.

### Preserved draft boundary, developer/1, 2026-11-27

Unverified three-file draft `2bc9408613bd6a21089aa54fb0f28d87ea90383c` is preserved before priority TASK-009 R3
correction. [Plan](../../../../probes/TASK-010/design.md) and
[exact draft state/limits](../../../../probes/TASK-010/draft-state.json) preserve
resume details and a product-only patch. Config command/adapters are unchanged;
no config was installed. Restore only these unaccepted product paths to the
TASK-009 baseline in a separate ordinary commit before correction; no history
rewrite or owner LICENSE change. Task remains incomplete, not submitted.

## Review

Record independent findings and acceptance or rejection.
