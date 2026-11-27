---
id: TASK-010
title: Implement config and prime
role: developer
review_role: reviewer
developer: null
reviewer: null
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

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.
