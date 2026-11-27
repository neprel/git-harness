---
id: TASK-008
title: Implement canonical history storage
role: developer
review_role: reviewer
developer: null
reviewer: null
priority: 1
specs: ["git-harness/FEATURE-005", "git-harness/FEATURE-001"]
depends_on: ["TASK-002", "TASK-003"]
---

# Implement canonical history storage

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-008/`.

Implement the shared portable event model, JSONL storage, index, checkpoints, rotation and recovery in works/src/git_harness/history.py. Use neutral source reference code only.

## Acceptance criteria

- [ ] 256 KiB and UTC date rotation tested, including large record and rollback.
- [ ] Imported prefixes never duplicate; repeated identical text preserved.
- [ ] Interrupted writes recover safely or report conflict.
- [ ] No automatic truncation, compression or LLM calls.

- [ ] No native harness format parsing or writing in shared works/src/git_harness/history.py.

- [ ] Test 256K rotation default, override, empty and invalid GIT_HARNESS_HISTORY_MAX_SIZE.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.
