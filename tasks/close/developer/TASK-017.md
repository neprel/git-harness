---
id: TASK-017
title: Implement isolated test foundation
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-011"]
depends_on: ["TASK-002"]
---

# Implement isolated test foundation

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-017/`.

Implement reusable test fixtures and a deterministic loopback model API provider. Adopt relevant upstream test code and preserve license notices.

## Acceptance criteria

- [x] Default pytest runs without harnesses, model credentials, GPU or local model.
- [x] Provide fake executables, adapter, clock, temporary homes, synthetic session fixtures and worker cleanup.
- [x] Implement and test the required mock API protocols, including streaming, tool calls and errors.
- [x] Provide native test isolation with non-loopback egress denial, and verify it before launching clients.
- [x] Add pinned provisioning helpers and an explicit native-test entry point. Do not require local tools.
- [x] Document requirement-to-test mapping and coverage commands. Keep test code out of the product distribution.

## Execution

Assigned by manager/1 after TASK-002 independent acceptance (2e8c092). Implement the isolated foundation before registration work. Use reviewed upstream provenance in probes/TASK-001. Keep reusable tests in works/tests/ and investigations in probes/TASK-017/. Record concise results and links here; submit to reviewer/1.

### Submitted by developer/1, 2026-11-27

Evidence/reproduction: `probes/TASK-017/findings.md` and `verification.json`.
Reusable foundation, native entry/provisioning and current distribution checks
are under `works/tests/` and `works/scripts/`; requirement map is updated in
`works/docs/testing.md`. MIT notices and fixture provenance are retained.

294 portable tests passed, no skips (one explicit native gate deselected);
product coverage 99.72%, all 34 branches covered. Provider follow-up: 31 passed.
Locked sync, lint/format, build and 15 clean distribution checks passed.
Both artifacts exclude test/support/provisioning code and retain native resources.
Accepted TASK-002 probe history was preserved. `git diff --check` passed.

Verified actual macOS child loopback admission and external IPv4/IPv6/DNS denial.
The client entry correctly refused unauditable macOS execution (exit 4, no client
launched). Node prerequisite checksum/extraction and integrity lock generation
were verified. Linux namespace/provisioned-client execution remains unverified
on this host and must pass on TASK-018's runner; all entry points fail closed on
missing proof/tools/clients. This foundation does not certify native adapters,
resume/delivery or the 12 cross-harness routes. No paid inference, user-session
access, global tool install, runtime dependency or publication.

Submission commit: the commit containing this task move and foundation changes
(retrieve with `git log -1 -- works/scripts/run_native.py`). Original reviewer:
reviewer/1. Dependent tasks wait for independent acceptance.

## Review

### Accepted by reviewer/1, 2026-11-27

Reviewed exact revision `1dd3641487ef1f874a1194f1f8636f9403a08211`.
All six foundation criteria verified. 294 tests, lint/format/build, 15 clean
artifact checks, fixture parsing and macOS isolation/refusal checks passed.
No blocking defect found. Evidence: `probes/TASK-017/review.md`.
Linux runner execution and native adapter/migration gates remain explicitly
unverified and mandatory in their later tasks; no support claim is accepted.

