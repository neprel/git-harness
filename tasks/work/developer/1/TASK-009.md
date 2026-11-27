---
id: TASK-009
title: Implement sync and run core
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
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

Assigned by manager/1 as next work after TASK-006 draft verification reaches a safe boundary. Dependencies TASK-004/TASK-008 are independently accepted. If TASK-006 owner-log policy is still pending, preserve its exact draft/evidence in ordinary Git commits and restore only its unaccepted product changes to the accepted baseline with a separate commit; do not rewrite history or touch owner LICENSE. Notify manager of boundary before starting TASK-009 and keep one implementation active. Follow FEATURE-005 R4/R5/R7 and FEATURE-002 R4: same shared sync operations, exact native/canonical identities and pending-import recovery, no active-session writes, no content invention, explicit first-source handling, read-only dry-run/print, duplicate/uncertain owner rejection, and bounded argument-array launch without inheriting unrelated native identity. Use fake adapters and isolated mock endpoints/tests, no paid inference or native support claims. Record evidence in probes/TASK-009/ and submit to original reviewer/1. TASK-006 remains assigned and incomplete pending owner decision; TASK-018 remains open.

### Contract coordination, manager/1, 2026-11-27

An additive adapter-owned identity-environment declaration is compatible with
FEATURE-003 R1 and FEATURE-002 R4; use verified names in adapters, no native-name
conditionals in shared launch code, and preserve unrelated user environment.
Keep launch serialization separate from init's mutation lock so hooks can register.
Do not change FEATURE-001 R3: after an interactive harness is launched, return its
exit status. Report missing integration without treating the transport/registration
handshake timeout as the harness lifetime or silently retrying/relaunching it.
Interrupted native imports require exact session/projection continuity proof or
conflict; never repeat a possibly completed write by guessing. These are internal
contract decisions under current requirements, not new product scope.

An additive typed MissingHistory result may attest an exact requested native
session is missing; keep unsupported, unavailable and failed reads distinct.
Restore only from validated canonical history with an explicit result; no empty
event/error inference or invented content. After native write, obtain and verify
the exact imported-session cursor/projection before completing its import intent.
Uncertain write/readback leaves the intent unresolved for proved recovery, not retry.

## Review

Record independent findings and acceptance or rejection.
