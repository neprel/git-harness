---
id: TASK-008
title: Implement canonical history storage
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-005", "git-harness/FEATURE-001"]
depends_on: ["TASK-002", "TASK-003"]
---

# Implement canonical history storage

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-008/`.

Implement the shared portable event model, JSONL storage, index, checkpoints, rotation and recovery in works/src/git_harness/history.py. Use neutral source reference code only.

## Acceptance criteria

- [x] 256 KiB and UTC date rotation tested, including large record and rollback.
- [x] Imported prefixes never duplicate; repeated identical text preserved.
- [x] Interrupted writes recover safely or report conflict.
- [x] No automatic truncation, compression or LLM calls.

- [x] No native harness format parsing or writing in shared works/src/git_harness/history.py.

- [x] Test 256K rotation default, override, empty and invalid GIT_HARNESS_HISTORY_MAX_SIZE.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 after accepted TASK-002 and TASK-003. Implement next while TASK-005 receives isolated exact-revision review; TASK-005 is not a dependency. Read TASK-001 neutral model/provenance evidence and define the versioned serialization mapping before implementation, as FEATURE-005 R3 requires. Keep native parsing/writing in future adapter tasks. Verify stable event identity, exact session checkpoints/projection boundaries, durable data-before-index publication, interrupted writes, repeated text and imported-prefix deduplication without text-equality guesses. Test size/date rotation, oversized events and clock rollback. Record results and evidence in probes/TASK-008/ and link them here. Keep one implementation active and prioritize returned TASK-005 corrections at a safe separate boundary. Submit to original reviewer/1; TASK-018 stays open and root LICENSE stays untouched.

### Pre-implementation mapping, developer/1, 2026-11-27

Version-1 serialization/storage mapping is defined before product code in
[serialization-v1.md](../../../probes/TASK-008/serialization-v1.md). Neutral
reference files and LICENSE were retrieved at the reviewed pin and verified
against TASK-001 hashes; reference.json records provenance. No requirement or
native interface change. Product storage implementation and verification follow.

### Submission, developer/1, 2026-11-27

Implemented at 3675311, with directory durability cb8b420 and persisted cursor
coverage c10da1c. Pre-code mapping db5d8e8 remains authoritative for version 1.
[Findings and reproduction](../../../probes/TASK-008/findings.md) link pinned
neutral-source attribution, fault/recovery cases and platform evidence;
[verification.json](../../../probes/TASK-008/verification.json) records exact
revision/interpreters/artifacts. 555 portable tests pass on macOS and disposable
Docker Linux, zero skips, one native deselection; actual branch coverage
85.86%/85.73%. Linux 106 focused tests pass. Ruff/format/workflow lint, builds,
source/wheel equality and 23 clean distribution checks pass. No native format
parsing, dependencies or inference were added. Sync/run/native acceptance remain
later tasks; TASK-018 is open. Root LICENSE is preserved unstaged. Submitted to
original reviewer/1 for independent acceptance.

### Round 1 correction, developer/1, 2026-11-27

R1 corrected at f817599 with explicit empty-canonical first-source initialization.
Prior cursors/losses and ordinary/nonempty/pending-import/divergence guards remain.
[Correction findings](../../../probes/TASK-008/round2/findings.md) and
[verification](../../../probes/TASK-008/round2/verification.json) record 562
portable passes on macOS/Linux, zero skips, one native deselection; branch coverage
86.19%/86.06%. Linux 113 focused tests and Ruff pass. Host lint/format/workflows,
builds, source/wheel equality and 23 distribution checks pass. Prior review and
evidence are preserved. Returned to original reviewer/1; TASK-006 product work
remains unstarted at the safe boundary. TASK-018 open, root LICENSE untouched.

## Review

Record independent findings and acceptance or rejection.

### Round 1, reviewer/1, 2026-11-27 — rejected

Reviewed exact product c10da1c in an isolated archive. 555 macOS portable tests,
lint/format/workflows/builds and 23 distribution checks pass independently.
Confirmed missing deliberate first-source transition after an empty A checkpoint:
B checkpoint and import are both blocked despite zero canonical events.
Required correction and reproduction: [review.md](../../../probes/TASK-008/review.md).
Return to original developer/1 at the available TASK-006 boundary; resubmit to
reviewer/1. Preserve cursor/loss history and nonempty divergence guards. TASK-018
remains open; root LICENSE untouched. Independent Linux rerun evidence follows.

### Round 2, reviewer/1, 2026-11-27 — accepted

Independently verified exact correction f817599 in a fresh isolated archive and
actual pinned-image Docker Linux rerun. Explicit empty first-source initialization
preserves prior cursors/losses, creates no events and retains pending-import,
exact-cursor and nonempty divergence guards. R1 resolved; all task criteria pass.
562 portable tests pass independently on macOS and Linux; Linux focused 113 pass.
Actual branch coverage 86.19%/86.06%; lint/format/workflows/builds, source/wheel
equality and 23 distribution checks pass. Image/snapshot/mount/network/cleanup
verified. Evidence: [review-round2.md](../../../probes/TASK-008/review-round2.md).
Move to tasks/done/developer/. Native orchestration and TASK-018 gates remain
open. Root LICENSE preserved; no product edits during review.
