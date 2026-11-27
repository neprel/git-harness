---
id: TASK-006
title: Implement filesystem watcher
role: developer
review_role: reviewer
developer: null
reviewer: null
priority: 1
specs: ["git-harness/FEATURE-004", "git-harness/FEATURE-001"]
depends_on: ["TASK-004", "TASK-005"]
---

# Implement filesystem watcher

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-006/`.

Implement watchdog patterns, batching, event payloads and availability lifecycle.

## Acceptance criteria

- [ ] Hidden paths, moves and exclusions work.
- [ ] Debounce/max-wait and overflow are bounded.
- [ ] Background and foreground modes work.
- [ ] Offline/owner change and uncertain delivery handled safely.

- [ ] Implement watcher in works/src/git_harness/commands/watcher.py; reuse works/src/git_harness/delivery.py and works/src/git_harness/processes.py.

- [ ] Test watcher defaults and explicit overrides from FEATURE-001 R6.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.
