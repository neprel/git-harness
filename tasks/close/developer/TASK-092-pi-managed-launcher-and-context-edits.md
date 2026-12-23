---
id: TASK-092
title: Support managed Pi launch and valid no-content context edits
priority: 1
points: 5
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness/FEATURE-003", "git-harness/FEATURE-005"]
depends_on: ["TASK-090"]
---
# Objective
Support managed Pi launch and valid no-content context edits under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [x] Ordinary run supports direct declared npm entry and the verified managed installer wrapper without user PATH/env workarounds; preserve wrapper Node/PATH/install-root/extension/resume choices.
- [x] Validate the bounded wrapper recipe/layout/pointer/package and actual resulting runtime independently; unknown inputs get precise refusal, no arbitrary shell resolver, install/version allowlist or preflight execution.
- [x] Decode valid context_edit records for null edits of earlier empty assistant error content; preserve physical prefix, selected branch, canonical content, provenance and idempotent cursors with explicit omission/loss accounting.
- [x] Invalid links/targets/replacements or semantic nonempty edits produce precise refusal without private content, Native file rewrites, cursor resets or invented SIDs.
- [x] Synthetic owning launcher/history controls and adequate isolated changed-property verification pass; document support/limits. Never copy owner history into tests/probes or run against the owner profile.

## Progress
Ready for independent component review. Exact source `b5374d6558aa4ee19f367ed17b40710bc4d3aa07` atop accepted TASK-091 candidate `b2a99be1`; eight owned works/ paths (two Pi modules, three owning test modules, one synthetic shell fixture, two guide additions). TASK-091 receipt correction was completed and independently accepted before resuming this implementation; its code/tasks were not changed by TASK-092.

Managed launch keeps the direct declared npm route. The narrow alternate checks the known shell recipe as data, bounded version pointer and selected package entry, then forwards argv to that wrapper so its Node/PATH/install-root behavior remains effective. Actual Node/package/parent/UID/cwd/profile/extension verification is unchanged and independent. Relative PATH is evaluated from the selected launch cwd, without rewriting the child's environment. Unknown recipe/selection inputs refuse by named precondition; no preflight execution, arbitrary shell parser, release/hash allowlist, install search or profile initialization.

The codec validates null context edits of earlier empty assistant error content, including ancestry and selected compaction retention. It accounts for the no-content control through `pi.empty_error_context_edit`, preserving physical cursor/prefix and canonical events. Semantic replacements/nonempty targets/invalid links and unknown kinds refuse by named content-free errors. No native or canonical history repair/rewrite.

Verification PASS: full unmodified **11 Pi unit modules, 555 passed in 6.85s** (`--no-cov`, no deselections); five-file Ruff lint/format; shell fixture `sh -n`; requirements check; two affected guide link-target/fence checks; source diff/parity. Synthetic subprocess controls execute only the disposable shell recipe and Python Node stand-in, proving actual argv/environment dispatch with managed versus PATH Node, symlink and nested/relative paths, exact profile/registration/resume and no preflight subprocess. Tree controls cover unsupported replacements/targets/parents, compaction/inactive branch, prefix mutation and repeated checkpoint/resume; synthetic native projection files remain byte-preserved by reads. Existing native-verifier/protocol controls are included in the 555, not bypassed.

No actual coding-client Native/model call, owner profile/history read or mutation, dependency/workflow/version/package/release/PR/branch/push operation. Real Pi changed-property qualification, packages, full coverage and both-OS release gates remain TASK-095. Mind: applied NORM-001 and TASK-090 Pi structural/causal findings; capture none, approved narrow mapping and owning code/tests are the current evidence, with no new general mechanism or raw owner fixture.

## Estimation
Developer/1 proposes **5 points**, initial manager **5** preserved. Two reproduced Pi compatibility predicates have a narrow approved mapping: exact managed-wrapper dispatch preserving actual Node/profile/environment, and null context edits of empty error content preserving tree/cursor/provenance. Uncertainty is bounded recipe drift and prefix/branch validation; arbitrary shell resolution and semantic content edits remain excluded. Verify with synthetic launcher/codec positives and refusal controls, with changed real Native properties integrated in TASK-095. Comparables: completed TASK-075 (5, native startup/preflight and verified process association) and TASK-078 (5, captured-origin lifecycle ordering). This reuses existing adapter/codec mechanisms rather than introducing general history editing.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **5 points**. 5 matches two bounded adapter compatibility predicates with established source causes and owning branch/cursor/launcher controls, comparable to075/078; arbitrary shell interpretation and semantic edits remain excluded. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Normal initial review/.unassigned, intended reviewer/1. Inspect exact `b2a99be1..b5374d65` eight-path component delta against approved CHANGE-021: finite recipe selection/faithful wrapper argv and unchanged runtime identity verification, then precise typed no-content edit mapping/selected branch/prefix/cursor/loss bounds. Review synthetic dispatch and refusal controls; reuse adequate 555-module evidence. No owner history is a test fixture and no actual Native qualification is claimed. Corrections return directly to original reviewer; integrated qualification belongs to TASK-095.

## Review
Reviewer/1 **ACCEPT — component scope**, 2026-12-23; exact b5374d6558aa4ee19f367ed17b40710bc4d3aa07 atop accepted091b2a99be1. Inspected all eight changed paths against approved021 FEATURE-003 R5/FEATURE-005 R3 and all five task criteria; live/pinned bytes agree. No blocker or nonblocking finding.

Launcher: direct declared npm route remains; managed alternate recognizes only the bounded known shell recipe/layout/pointer and selected declared package entry without preflight execution. Original wrapper is executed as argv with explicit extension/resume, retaining managed/PATH Node, profile/install-root/target semantics. Existing independent actual-native identity checks remain unchanged. Synthetic real subprocess controls test dispatch/argv/environment, symlink/relative-cwd behavior and refusal of changed recipe/package/pointer/escape rather than merely mirroring return values.

History: context_edit requires valid typed ID/time/earlier same-branch target, null replacement and exactly empty assistant error content. Selected compaction retention is checked; semantic edits/unsupported targets/links/unknown kinds refuse without content. Physical prefix/cursor/provenance and prior canonical events remain intact, explicit omission is idempotent, and inactive physical tail cannot select a new branch. Owning storage control proves repeated checkpoint leaves source bytes unchanged and adds no duplicate events/losses.

Reused adequate exact-source555 Pi unit passes/no deselections, Ruff5, shell syntax/requirements and affected-guide checks; inspected the positives/negatives and unchanged runtime-verifier boundary, no duplicate test or Native replay. Actual Pi managed first-run/resume/both-OS Native, fresh packages/full coverage and release qualification remain mandatory095; this verdict grants no unexecuted qualification credit. Concise docs accurately state the bounded support/refusal behavior. Mind: applied090 causal compatibility and strict no-content mapping lessons; evidence already lives in source/tests/task, no duplicate capture. Ready for manager closure; component review stopped.


## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.

## Closure
Manager closed successfully on 2026-12-23 after independent reviewer/1 ACCEPT at 696ab18e of exact source b5374d65. All five component criteria pass; no findings/debt. Managed wrapper and supported no-content context edits are accepted within stated synthetic/owning evidence. Actual Native/both-OS, coverage, fresh packages and release remain mandatory TASK-095; no owner-history mutation or publication claimed. TASK-093 remains the current developer assignment.
