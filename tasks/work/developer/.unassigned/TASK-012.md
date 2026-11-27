---
id: TASK-012
title: Implement Claude adapter
role: developer
review_role: reviewer
developer: null
reviewer: null
priority: 1
specs: ["git-harness/FEATURE-008", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010"]
---

# Implement Claude adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-012/`.

Implement Claude discovery, hooks, verified transport or safe fallback, run and history conversion.

## Acceptance criteria

- [ ] Test startup/resume/clear/exit.
- [ ] No sender inference or guessed socket protocol.
- [ ] Native history import/resume verified.
- [ ] Unsupported transport documented.

- [ ] Implement all common Harness methods in works/src/git_harness/harnesses/claude/adapter.py; construct hook entries in Python and selectively merge the user's settings.json. Keep native history conversion in that package. Do not ship a JSON template.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [ ] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.
