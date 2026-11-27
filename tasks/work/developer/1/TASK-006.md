---
id: TASK-006
title: Implement filesystem watcher
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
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

Assigned by manager/1 as the next implementation after TASK-008 completes verification and is submitted to original reviewer/1. TASK-004 and TASK-005 are independently accepted; TASK-008 is not a dependency. Do not start two implementations at once. Follow FEATURE-004 R1/R3/R4 and FEATURE-001 R6: hidden/moved paths, either-endpoint inclusion with exclusions, no initial-event replay, bounded debounce/max-wait and 50-change overflow/rescan, one pending batch, owner/unavailability checks and no retry after uncertain admission. Reuse accepted worker and delivery services without native harness parsing. Use isolated deterministic tests plus actual filesystem/worker checks on macOS and Docker Linux where applicable; no inference or user transcript data. Record results and platform limits in probes/TASK-006/ and link them here. Submit to original reviewer/1; prioritize any returned TASK-008 corrections at a safe separate boundary. TASK-018 remains open; preserve root LICENSE.

## Review

Record independent findings and acceptance or rejection.
