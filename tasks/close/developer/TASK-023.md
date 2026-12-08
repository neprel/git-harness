---
id: TASK-023
title: Implement optional exact activation ownership contract
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-006", "CHANGE-004"]
depends_on: ["TASK-003", "TASK-004", "TASK-005", "TASK-009", "TASK-022"]
---

# Implement optional exact activation ownership contract

## Authorization and objective

Owner approved reviewed CHANGE-004 with “confirm, go”. Implement the neutral
shared foundation in works/ under the [approved contract](../../../specs/archive/CHANGE-004-activation-ownership/CHANGE.md).
TASK-022 original negative assessments/revisions/readiness are preserved.
One active implementation. TASK-011/012/013/014 remain incomplete at preserved
checkpoints; they are not dependencies of this neutral foundation.

## Acceptance criteria

- Add optional typed activation/enrollment/verification interfaces with exact
  BoundOwner/transaction/target/responder identity and explicit unknown default.
  Keep all native mechanics in adapters; no common client names/native paths.
- Preserve current behavior for adapters without this optional capability and
  reject unsupported/manual/unproved enrollment. Do not enable built-in native
  capabilities using fixture labels, supplied PID or synthetic test results.
- Implement final Core label enrollment, bounded durable intent and exact
  predecessor/successor descriptor plus owner-entry digest compare-and-publish,
  two-file commit, same-binding repeated init, challenged acknowledgements,
  crash recovery, committed retirement and positive-retired/dead abort exactly
  as specified. Unknown retains/blocking intent; no guessed repair/relabeling.
- Permit same-process replacement only through the approved old-revoked/new-
  current path, with no live or uncertain predecessor triggers. Competing current
  views, distinct live process, reload/state loss or endpoint loss do not pass.
- Preserve explicit user stop with verified workers even when native proof is
  unknown. Automatic cleanup uses only immutable captured owner binding and
  fresh matching proof; stale callbacks never acquire a newer label or signal
  another owner's worker. No added native-path deletion authority.
- Implement bounded read-only check consistency (maximum two attempts/one total
  budget; no runtime file/lock creation or repair), no mixed descriptor/proof,
  specified null/unknown/exit5 and no-valid-snapshot error behavior.
- Trigger creation has a current-binding observation point under target lock;
  later deliveries retain fresh exact expected-owner checks. This task extends
  no native admission authority and does not weaken uncertain/no-retry behavior.
- Preserve independent logical-writer/known-writer/history/launch exclusions.
  View revocation never establishes exclusive writer inactivity.
- Meaningfully test deterministic native-transition and stale-callback races,
  wrong/replayed binding, intent CAS conflicts, partial proof staging, crash at
  each durable boundary, duplicate init, terminal retirement/abort, unknown gates,
  explicit user cleanup and read-only snapshot changes. Stateful test adapters
  are neutral contract tests, not actual native support evidence.
- Run appropriate focused/full locked portable checks on macOS and disposable
  Docker Linux, lint/build/distribution checks. Record exact source/image/module
  identity and commands; preserve existing audit/isolation requirements for any
  native work, which is not needed for this foundation task.

## Execution and review

Record concise results and link evidence in probes/TASK-023/. No new dependencies,
client pins, user session access, paid inference, publication or unrelated edits.
Preserve root LICENSE. Do not edit current specs or archive CHANGE-004; manager
synchronizes only after related independent task acceptance.

Return to original reviewer/1 for independent contract/implementation review.
Acceptance verifies only this common foundation; actual native provenance,
enrollment/recovery/races/resource gates remain mandatory in subsequent native
integration scopes. Report concrete contradictions promptly and continue
independent authorized work; no new owner approval is needed for routine choices
that implement the already approved contract.

### Verified execution, developer/1

Producta07b4e109293552b6cb6ccfa63842d2ae56b3f75 (foundationc397a3d, bounded
legacy handoff76e82d0, final stop-race/user-stop correctiona07b4e1). All five
dependencies verified in done/. Optional typed contract, durable exact-entry CAS/
enrollment/recovery, immutable callback and worker binding, user-stop split,
trigger gate/read-only snapshots and independent writer retention implemented.
Legacy/default native capabilities remain unchanged and unsupported.

1378 portable tests pass on macOS3.12.13 and Docker LinuxARM3.12.12; no skips,
one deliberate native deselection. Actual branch85.6304%/85.8262%; Ruff/format,
build and29 installed checks pass.106 focused tests pass. Wheel11 modules and
sdist12 source/doc files match exact final bytes. [Evidence, commands and qualified limits](../../../probes/TASK-023/findings.md),
[verification](../../../probes/TASK-023/verification.json),
[product contract](../../../works/docs/activation-ownership.md).

No native client/inference/user session access, dependency/pin/current-spec or
built-in capability changes. All executor checks/containers ended. Root LICENSE
remains owner-modified and unstaged. This verifies only the conditional neutral
foundation; actual native proof gates and incomplete tasks remain unchanged.
Submitted to original reviewer/1 for independent review; no own acceptance.
Evidence checkpoint: bb9ee93a374ac18393aab1ca5af9fbf7da655530.
Review location: tasks/review/reviewer/1/TASK-023.md.

### Independent review, reviewer/1, round 1

Correction required at exacta07b4e1. R1 P2: blocking metadata open/read allows a
FIFO at activation-intent.json or owners.json to hang recovery/check beyond the
requested budget. Reproduced on Python3.12/3.13 with private0600 FIFOs;50ms calls
need external1s kill/reap. [Concrete evidence and required correction](../../../probes/TASK-023/review.md).
Independent1378 portable tests/Ruff pass, actual branch85.6303837%; existing
tests miss R1. Submitted source/lock hashes and Linux provenance checked;
independent Linux/build/distribution deferred until correction. Return to
original developer/1 and original reviewer/1 after exact corrected submission.
No current-spec/native-support acceptance; owner LICENSE preserved.

### Round1 R1 correction, developer/1

All findings4386ce5 read; R1 confirmed and separately corrected at
fa02ee4b4afa121df84473245f84a5708a3c2956. Private owner/intent reads now use
nonblocking descriptor-bound regular/size validation before parsing, without
the unsafe preliminary owner read. Public JSON loader rejects nonregular opened
objects too. Valid legacy plain maps remain supported; files are never repaired.

Five real FIFO/descriptor-substitution/legacy regressions pass under external
child guards with complete cleanup. Original reviewer reproduction no longer
hangs; original failures preserved.123 focused/1383 full macOS+LinuxARM pass,
actual branch85.6025/85.7981%, Ruff/format/build/29 installed checks pass.
[Correction and exact evidence](../../../probes/TASK-023/findings.md),
[verification](../../../probes/TASK-023/correction-r1/verification.json).
No native/capability/common-contract/pin/dependency changes; all executor checks
and containers ended. Root LICENSE remains owner-modified/unstaged. Returned to original reviewer/1; independent acceptance remains required.
Correction evidence checkpoint: 656d13f2980ea604f94189f4bba601dade73e94e.

### Independent review, reviewer/1, round 2

R1 verified resolved atfa02ee4; real FIFO/open-substitution/legacy regressions
and original reproduction pass without kills. New R2 P1 requires correction:
missing current activation entry downgrades to legacy logical-offline guard,
allowing B/new label while same process's retained A enrollment remains unknown.
Intact-entry control correctly refuses; removing only that entry makes it pass.
[Concrete reproduction and independent results](../../../probes/TASK-023/review-round2/review.md).
Independent1383 macOS/LinuxARM passes and Ruff, actual branch85.6025/85.7981%;
Linux container removed/no native clients. Build/distribution deferred for R2.
Return to original developer/1, preserve original reviewer/history; no contract
relaxation/guessed proof repair or native-support approval. LICENSE preserved.


### Round2 R2 correction, developer/1

All round2 findings3b34ebd read; R1 remains resolved. R2 confirmed and corrected
at c9fedd342973fe65fc2dd915c53df9fe45643b79: missing exact activation entry or
unprovable optional predecessor metadata blocks replacement and launch before
logical probes. Ledger identity detects loss only; no guessed reconstruction.
Exact pending-intent restaging/legacy migration remain supported; new labels
avoid retained identities. Original reproduction refuses/preserves descriptor.

166 focused/1405 full macOS+LinuxARM pass, no skips/one intentional native
deselection, actual branch85.7972/85.9907%; lint/format/workflows/build/29dist
and11wheel/12sdist byte comparisons pass. [Correction, commands and limits](../../../probes/TASK-023/correction-r2/README.md),
[exact verification](../../../probes/TASK-023/correction-r2/verification.json).
No native invocations/capability/pin/dependency/current-spec changes; all own
checks/container ended. Root LICENSE preserved unstaged. Return to original
reviewer/1 (verified restarted thread01a220e2-cf30-7a21-bd3d-cc2b16bdf087),
with all history preserved. Independent acceptance remains required.

R2 evidence checkpoint44a7ba323d7776525ea87c46e27886756bfefb4b.
Corrected submission: tasks/review/reviewer/1/TASK-023.md.

### Independent review, reviewer/1, round 3

Restarted reviewer thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087` inspected exact
`c9fedd3`/evidence `44a7ba3`. R1 remains resolved; R2 registration/launch
correction verified, original reproduction refuses/preserves descriptor. R3 P1:
optional adapter with lost activation/ledger but retained legacy owner can
publish a worker and accept delivery while check reports unknown; no fresh
activation verification occurs. Missing binding falls through None==None.
[Concrete evidence and routine correction](../../../probes/TASK-023/review-round3/review.md).
Independent1405 macOS/LinuxARM tests and Ruff/format pass; suites miss R3.
Build/distribution deferred. Return to original developer/1 and original
reviewer/1 after correction. No product/native/spec changes or owner approval
request; prior findings and LICENSE preserved.


### Round3 R3 correction, developer/1

Formal2570e52 R3 confirmed. Productd87f5644b6f6529267c44810bf2019c545954fe7
adds required optional binding refusal to existing shared require_current.
Three regressions verify missing/stripped enrollment cannot initialize/publish
workers or deliver; check unknown, no send/probe, no descriptor/proof change.
Existing legacy/user-stop behavior remains tested. Unchanged reproduction now
stops with typed worker refusal; regressions separately verify delivery.

151 focused/1408 full macOS3.12.13+LinuxARM3.12.12 pass; no skips/one intentional
native deselection, branch85.8469/86.0402%. Lint/format/workflows/build/29dist,
11wheel/12sdist exact byte comparisons pass. [Correction, commands and limits](../../../probes/TASK-023/correction-r3/README.md),
[exact verification](../../../probes/TASK-023/correction-r3/verification.json).
All own checks/container ended; native0/no caps/pins/deps/current-spec changes.
Owner LICENSE untouched/unstaged; original evidence preserved. Return to original
reviewer/1 thread01a220e2-cf30-7a21-bd3d-cc2b16bdf087, pending independent review.

R3 evidence checkpointc17a74f414f872059d00940e36683a89f2a6be68.
Corrected submission: tasks/review/reviewer/1/TASK-023.md.

### Independent acceptance, reviewer/1, round 4

Accepted exact `d87f5644b6f6529267c44810bf2019c545954fe7` / evidence `c17a74f`.
Reviewer thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`. R1/R2 remain fixed;
R3 required-binding guard and worker/delivery loss regressions verified. Original
reproductions now refuse safely; supported legacy and explicit user stop pass.
Independent1408 macOS3.13/LinuxARM3.12 portable tests, Ruff/format/workflow lint,
build/29 distribution checks and11wheel/12sdist source-byte comparisons pass.
[Acceptance, criteria and evidence](../../../probes/TASK-023/review-round4/review.md).
Only the neutral foundation is accepted; native adapters, admission/provenance/
platform proof and TASK-018 remain incomplete. No native run/product/spec edit;
owner LICENSE preserved. All earlier findings and history retained.
