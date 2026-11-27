---
id: TASK-008
title: Implement canonical history storage
role: developer
review_role: reviewer
developer: developer/1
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

- [ ] 256 KiB and UTC date rotation tested, including large record and rollback.
- [ ] Imported prefixes never duplicate; repeated identical text preserved.
- [ ] Interrupted writes recover safely or report conflict.
- [ ] No automatic truncation, compression or LLM calls.

- [ ] No native harness format parsing or writing in shared works/src/git_harness/history.py.

- [ ] Test 256K rotation default, override, empty and invalid GIT_HARNESS_HISTORY_MAX_SIZE.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 after accepted TASK-002 and TASK-003. Implement next while TASK-005 receives isolated exact-revision review; TASK-005 is not a dependency. Read TASK-001 neutral model/provenance evidence and define the versioned serialization mapping before implementation, as FEATURE-005 R3 requires. Keep native parsing/writing in future adapter tasks. Verify stable event identity, exact session checkpoints/projection boundaries, durable data-before-index publication, interrupted writes, repeated text and imported-prefix deduplication without text-equality guesses. Test size/date rotation, oversized events and clock rollback. Record results and evidence in probes/TASK-008/ and link them here. Keep one implementation active and prioritize returned TASK-005 corrections at a safe separate boundary. Submit to original reviewer/1; TASK-018 stays open and root LICENSE stays untouched.

### Pre-implementation mapping, developer/1, 2026-11-27

Version-1 serialization/storage mapping is defined before product code in
[serialization-v1.md](../../../../probes/TASK-008/serialization-v1.md). Neutral
reference files and LICENSE were retrieved at the reviewed pin and verified
against TASK-001 hashes; reference.json records provenance. No requirement or
native interface change. Product storage implementation and verification follow.

## Review

Record independent findings and acceptance or rejection.
