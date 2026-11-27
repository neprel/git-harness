---
id: TASK-007
title: Implement timer
role: developer
review_role: reviewer
developer: null
reviewer: null
priority: 1
specs: ["git-harness/FEATURE-004", "git-harness/FEATURE-001"]
depends_on: ["TASK-004", "TASK-005"]
---

# Implement timer

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-007/`.

Implement cron and elapsed interval schedules with shared worker lifecycle.

## Acceptance criteria

- [ ] Cron and interval validation and timezone/DST tests pass.
- [ ] Ticks coalesce and never replay unbounded backlog.
- [ ] Background, stop and timeout behavior match watcher.

- [ ] Implement timer in works/src/git_harness/commands/timer.py; reuse works/src/git_harness/delivery.py and works/src/git_harness/processes.py.

- [ ] Test timer defaults, required schedule selection and explicit overrides from FEATURE-001 R6.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.
