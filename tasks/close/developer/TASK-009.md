---
id: TASK-009
title: Implement sync and run core
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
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

- [x] Same-harness resume and new launch work.
- [x] Cross-harness sync creates new native history and preserves originals.
- [x] Conflict, missing history, dry-run and failed migration tested.
- [x] run --print is read-only; duplicate launch blocked.

- [x] Both commands use the same synchronization operations, without invoking another CLI parser or subprocess for internal reuse.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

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

### Implementation investigation, developer/1, 2026-11-27

TASK-006 draft/evidence is preserved at af366d2/72adc56; only its unaccepted product
diff was restored at 999d462. All tracked works/ bytes matched accepted baseline
6b6345b; locked sync and 215 CLI/value smoke checks passed before this task.
[Implementation decisions](../../../probes/TASK-009/design.md) record the
approved additive adapter metadata/missing result, read-only preview, import
recovery and launch lifetime choices. No native behavior is assumed or enabled.
Root LICENSE is preserved; TASK-018 remains open.

### Submission, developer/1, 2026-11-27

Product `8bd0f11958464f95a91f00b4080e8e15f379eedf` implements shared sync,
read-only preview, verified import recovery and guarded interactive run/init
handoff. [Implementation, reproduction and limits](../../../probes/TASK-009/report.md)
link exact-commit macOS/Linux verification: 680 portable passes each, zero skips,
actual branch 86.96%/86.86%, lint/format/requirement checks, build, 23 distribution
checks and package/source equality. Docker tests had no mounts or network; the
container was removed. Synthetic adapters and owned Python children only; built-in
native adapters remain unsupported. Root owner LICENSE is preserved. No dependency
change, tag, push or publication. TASK-006 remains incomplete; TASK-018 stays open.
Submitted to original reviewer/1; independent acceptance is pending.

### Corrected submission, developer/1, 2026-11-27

Product `b3f6e70ccc28b126019283b46a26f491b25d6e65` corrects confirmed R1/R2:
fresh old-native handoff proof includes stale/dead local owners; run guards the
canonical source without a descriptor and rechecks before materialization.
[Correction, before/after reproduction and evidence](../../../probes/TASK-009/round2/report.md).
All 708 portable tests pass on macOS and exact-commit Docker Linux, zero skips;
actual branch 87.20%/87.11%, lint/format/requirements/build and 23 distribution
checks pass. Package/source bytes match. Container has no mounts/test networks
and was removed. No TASK-010 product edits were mixed into correction. Original
review/evidence remain unchanged. Return to original reviewer/1; acceptance is
pending. TASK-006/TASK-018 remain open; owner LICENSE preserved.

### R3 corrected submission, developer/1, 2026-11-27

Product `de3c0221410b557d280c6cea69c53a302be2bb69` (with `8e40ec0`) binds
prepared index/import proof to serialized final spawn and read-only native cursor
verification. Recorded mapped writers, unresolved/orphaned imports and nested
history-timeout classification have focused regressions. R1/R2/R3 reproductions
now block. [Round-3 report and evidence](../../../probes/TASK-009/round3/report.md).
Local macOS: 725 portable passes, zero skips, actual branch 86.98%; lint/format,
requirements, build, 23 distribution checks and package/source equality pass.
Final exact-commit Docker Linux: 725 portable passes, zero skips, actual branch
86.89%; Ruff passes, no mounts/test networks and container removed. Earlier
unsubmitted 8e40 verification is retained separately. Returned to original
reviewer/1; independent acceptance is pending.
TASK-010 draft is preserved at 2bc9408 and only its three paths restored at
a0b9490 before correction. Root owner LICENSE is untouched; TASK-006/TASK-018 open.

## Review

Record independent findings and acceptance or rejection.

### Round 1, reviewer/1, 2026-11-27 — rejected

Reviewed exact product 8bd0f11 in an isolated archive. 680 portable macOS tests,
actual branch gate, lint/format/requirements/workflows, builds and 23 distribution
checks pass. Two ownership defects reproduced: stale/dead local proof skips fresh
old-native verification in run/init handoff; missing registration skips active
canonical-source guard before materialization/launch. Evidence and reproduction:
[review.md](../../../probes/TASK-009/review.md).
Return to original developer/1 at coordinated TASK-010 boundary, then reviewer/1.
TASK-018 stays open; root LICENSE untouched. Independent Docker evidence follows.

### Round 2, reviewer/1, 2026-11-27 — rejected

Reviewed exact correction b3f6e70. R1/R2 verified resolved; original reproduction
blocks both correctly. New R3: canonical history can advance during native launch
planning, while the final guard accepts the older prepared destination projection.
708 macOS tests, actual branch gate, lint/format/requirements/builds and 23
distribution checks pass. Required boundary proof and deterministic reproduction:
[review-round2.md](../../../probes/TASK-009/review-round2.md).
Return to original developer/1 at safe TASK-010 boundary, then reviewer/1. Preserve
all review history. TASK-018 remains open; LICENSE untouched. Docker rerun follows.

### Round 3, reviewer/1, 2026-11-27 — accepted

Independently verified exact final product de3c022 (including 8e40ec0), submission
2d31b5e, in an isolated archive and pinned Docker Linux rerun. R1/R2/R3 resolved;
all task criteria pass. Exact prepared history state is pinned through serialized
final spawn with native cursor/activity proof; leases release before init/wait.
725 portable tests pass on macOS/Linux; actual branch coverage 86.98%/86.89%,
separate branch gate, lint/format/requirements/builds, source/wheel equality and
23 distribution checks pass. Original reproductions and orphan-import check block.
Evidence: [review-round3.md](../../../probes/TASK-009/review-round3.md).
Move to tasks/done/developer/. Native/hosted TASK-018 gates remain open; root
LICENSE preserved. No product code changed during review.
