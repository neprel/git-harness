---
id: TASK-015
title: Integrate lifecycle and cross-harness history
role: developer
review_role: reviewer
developer: null
reviewer: null
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-011"]
depends_on: ["TASK-006", "TASK-007", "TASK-011", "TASK-012", "TASK-013", "TASK-014", "TASK-027"]
---

# Integrate lifecycle and cross-harness history

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-015/`.

Integrate all adapters and execute cross-harness route matrix and crash/concurrency tests.

## Acceptance criteria

- [ ] All 12 routes tested with native resume oracle; unsupported routes block advertised support.
- [ ] Repeated OpenCode -> Codex -> Claude -> Pi -> OpenCode preserves portable history without duplicates.
- [ ] Nested two-instance workflow and foreground/background cleanup tested.
- [ ] All integration tests use synthetic fixtures or a loopback mock provider. No paid inference.

- [ ] Verify the source layout and common interfaces; register a fake harness without changing core services.

- [ ] Run all 12 synthetic routes and all 12 native resume routes. Verify required tests do not skip. Record exact client versions and offline-provider request evidence. Verify no real model requests.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.

## Planning clarification — manager/1, 2026-11-30

TASK-014 is accepted. TASK-027 closes the owner-required Claude Channels primary
path before full integration/support claims; TASK-012 fallback acceptance is
preserved. The current matrix remains twelve routes. Proposed Antigravity scope
and eight additional routes await CHANGE-010 owner approval.
