---
id: TASK-009
title: Implement sync and run core
role: developer
review_role: reviewer
developer: null
reviewer: null
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-005"]
depends_on: ["TASK-004", "TASK-008"]
---

# Implement sync and run core

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-009/`.

Implement works/src/git_harness/commands/sync.py and works/src/git_harness/commands/run.py separately. Reuse shared works/src/git_harness/history.py operations for synchronization and use the common Harness interface for native history and launch planning.

## Acceptance criteria

- [ ] Same-harness resume and new launch work.
- [ ] Cross-harness sync creates new native history and preserves originals.
- [ ] Conflict, missing history, dry-run and failed migration tested.
- [ ] run --print is read-only; duplicate launch blocked.

- [ ] Both commands use the same synchronization operations, without invoking another CLI parser or subprocess for internal reuse.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.
