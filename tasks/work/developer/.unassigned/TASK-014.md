---
id: TASK-014
title: Implement Pi adapter
role: developer
review_role: reviewer
developer: null
reviewer: null
priority: 1
specs: ["git-harness/FEATURE-010", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010"]
---

# Implement Pi adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-014/`.

Implement Pi extension, socket protocol, resume and native history adapters.

## Acceptance criteria

- [ ] Session lifecycle and reload tested.
- [ ] Socket permissions, owner validation and follow-up semantics tested.
- [ ] Native session import/resume verified.
- [ ] Nested extension discovery documented.

- [ ] Implement all common Harness methods in works/src/git_harness/harnesses/pi/adapter.py; keep extension.ts and native history conversion in that package.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [ ] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.
