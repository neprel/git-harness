---
id: TASK-002
title: Create package and shared CLI contracts
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-001", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-011"]
depends_on: ["TASK-001"]
---

# Create package and shared CLI contracts

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-002/`.

Create the source layout in SPEC.md. Implement the Command and Harness protocols, explicit registries, shared typed request/result contracts and fake implementations. Define exit codes and common options.

## Acceptance criteria

- [x] All ten commands expose help and validate options.
- [x] Fake adapter demonstrates extension without core changes.
- [x] uv sync, pytest and build work; no LLM dependencies.

- [x] Each of the ten commands has its own module and implements Command.
- [x] cli.py contains only parser setup, dispatch and common error handling.
- [x] Define all Harness methods in FEATURE-003, including portable history and configuration contracts.
- [x] A fake command and fake harness work through explicit registration without changes to core dispatch.

- [x] Define all CLI and environment defaults from FEATURE-001 R6 in one common contract.
- [x] Test omitted options, explicit values, invalid values and help output for every command.

- [x] Set up pytest groups, development dependencies, coverage configuration and locked uv environment in accordance with FEATURE-011 R6. Keep test dependencies out of the wheel runtime requirements.

## Execution

Assigned by manager/1 on 2026-11-27 after TASK-001 independent acceptance (37fa8d2). Use the reviewed TASK-001 event/cursor mapping and reference manifest. Implement only this task; TASK-017 is next immediately after acceptance.

Record commit, test commands, results and limitations.

### Submitted by developer/1, 2026-11-27

Implemented the package/CLI/typed contracts in owner-approved `works/` layout.
Evidence and reproduction: `probes/TASK-002/findings.md`, `verify_distribution.py`
and `artifacts.json`. Product interface/test map: `works/docs/`.

From `works/`: locked uv sync, 226 portable tests (no skips; 99.72% combined
coverage, all 34 branches covered), Ruff lint/format, wheel/sdist builds and
15 distribution checks passed. Both clean installs passed installed fake
interface tests; isolated local-wheel uvx passed. `git diff --check` passed.

Builtin execution remains explicitly unsupported pending the assigned service
and adapter tasks. Native capabilities/versions are not claimed. No paid
inference, user configuration changes, publication or new runtime dependency
beyond the four approved packages. Root owner LICENSE/README preserved.

Submission commit: the commit containing this task move and `works/` foundation
(retrieve with `git log -1 -- works/src/agent_session/cli.py`). Original reviewer:
reviewer/1. TASK-017 remains dependent on independent acceptance of TASK-002.

## Review

### Accepted by reviewer/1, 2026-11-27

Reviewed exact revision `3d2207855676d1e3ce79490e4627567ecfc644d9`.
All acceptance criteria verified. Independent tests, lint, format, build and
15 distribution checks passed. No blocking defect found.

Evidence and reproduction: `probes/TASK-002/review.md`.
Builtin behavior remains explicitly unsupported until the later service and
adapter tasks; this acceptance covers the package/CLI/interface foundation.

