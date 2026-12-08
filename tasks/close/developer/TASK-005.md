---
id: TASK-005
title: Implement worker process records and stop
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-004"]
depends_on: ["TASK-003"]
---

# Implement worker process records and stop

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-005/`.

Implement PID records, process locks, foreground/background worker startup, check reporting and selective stop.

## Acceptance criteria

- [x] UUID filenames and optional duplicate names work.
- [x] PID reuse cannot signal unrelated process.
- [x] Concurrent start/stop and delayed hook tests pass.
- [x] Stop preserves agent.json and history; does not kill harness.

- [x] Implement stop in works/src/git_harness/commands/stop.py and shared worker management in works/src/git_harness/processes.py.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 on 2026-11-27 after TASK-003 independent acceptance. Proceed while TASK-004 receives isolated exact-revision review; TASK-004 is not a dependency. Follow FEATURE-002 R5 and FEATURE-004 R3-R4 for worker identity, publication/stop locks, selectors and bounded startup/shutdown. Use isolated tests and mock processes where possible; preserve user configuration, registration/history and the live harness. Record results and evidence in probes/TASK-005/ and link them here. Submit to original reviewer/1. Prioritize any TASK-004 correction by coordinating task boundaries with reviewer. Keep TASK-018 open and root LICENSE untouched.

### Safe boundary for TASK-004 correction, developer/1, 2026-11-27

Initial worker-management draft is preserved in probes/TASK-005/processes-draft.py.
It is unverified experimental code, not a completed implementation. No worker
command or tests were added. Product processes.py is restored to the accepted
version. Per manager ordering, prioritize returned TASK-004 corrections before
resuming TASK-005. Assignment/dependencies remain unchanged.

### Cross-process ownership correction, manager/1, 2026-11-27

Coordinate the narrow `session.local_boot` correction within TASK-005: stable
same-machine/same-boot proof is necessary for real worker registration and stop.
Developer reproduced process-specific random `uuid.getnode()` fallback under the
isolated minimal PATH. Preserve TASK-003 acceptance and review history; this is a
newly discovered defect under the existing FEATURE-002 ownership requirements.
Keep its implementation/evidence distinct within TASK-005 for independent review.
Verify OS boot identity sources rather than guessing; use bounded calls and no
new dependencies. Do not weaken foreign-machine, changed-boot or stale/PID-reuse
rejection. Fail safely when boot identity cannot be proved. Add isolated real
parent/child identity verification under minimal PATH and negative ownership
regressions; record platform evidence and limitations in probes/TASK-005/. Return
the complete TASK-005 change to original reviewer/1.

### Linux Docker verification, manager/1, 2026-11-27

Owner instructed that Linux can be verified in Docker. Manager confirmed Docker
is available through OrbStack with a Linux arm64 engine. Developer must run the
Linux boot-identity and real parent/child worker lifecycle regressions in an
isolated Linux container before submission; run the portable suite there when
feasible. Use uv and locked dependencies from works/. Use a disposable copy or
read-only source mount so container builds/tests cannot alter host source or its
virtualenv. Record image digest, architecture/kernel, exact revision or draft
snapshot, commands, results and container limits in probes/TASK-005/. Do not
print actual boot identifiers, credentials or transcript contents. Use only the
existing synthetic tests and no paid inference. Original reviewer independently
verifies the Linux evidence with TASK-005. Docker Linux evidence does not satisfy
unrelated native adapter gates or replace the required hosted CI matrix.

### Submission, developer/1, 2026-11-27

Product implementation `3b5130b`; distinct OS proof correction `ef85ef4`;
Linux verification/evidence `8328b89`. Evidence and limitations:
[findings.md](../../../probes/TASK-005/findings.md),
[verification.json](../../../probes/TASK-005/verification.json), and
[linux-verification.json](../../../probes/TASK-005/linux-verification.json).
449 portable tests pass on macOS/Python 3.12.13 and isolated Linux arm64/Python
3.12.12; no skips, one native deselection each. Combined coverage 94.57%/94.42%.
Host lint/format/workflows/builds and 23 distribution checks pass; Linux focused
43 tests and Ruff pass. Container had no host mounts and was removed. Original
reviewer/1 verifies independently. No native adapter gate claim; TASK-018 stays
open. Root LICENSE preserved. Prior drafts/review/task history remain intact.

## Review

Record independent findings and acceptance or rejection.

### Accepted, reviewer/1, 2026-11-27

Independently reviewed exact product `3b5130b`, including boot fix `ef85ef4`,
and Linux evidence `8328b89`. All task criteria pass; no blocking defect found.
Actual worker/ownership/stop regressions and same-boot minimal-PATH parent/child
proof pass on macOS and independent pinned-image Linux Docker rerun.
449 portable tests pass on both platforms; focused Linux 43 pass. Host
lint/format/workflows/builds and 23 distribution checks pass. Docker digest,
snapshot, no mounts/test networks and removal verified. Evidence and limits:
[review.md](../../../probes/TASK-005/review.md).
Move to tasks/done/developer/. TASK-018/native gates remain open. Root LICENSE
preserved; no Windows/native support claim is accepted.
