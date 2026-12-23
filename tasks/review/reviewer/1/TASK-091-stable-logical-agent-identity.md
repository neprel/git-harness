---
id: TASK-091
title: Preserve logical agent identity across runtime transitions
priority: 1
points: 8
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-021
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-004", "git-harness/FEATURE-006", "git-harness/FEATURE-009", "git-harness/FEATURE-012"]
depends_on: ["TASK-090"]
---
# Objective
Preserve logical agent identity across runtime transitions under approved CHANGE-021.

## Scope
Use the approved packet at e7c64ae3554f2a2016c5cb6b8f27f34d7ac4f558, recorded owner approval and linked TASK-090 findings. Preserve all unaffected contracts and use existing mechanisms. No new framework/daemon/registry, owner-profile mutation, live owner history copies, paid inference, PR or qualification branch. Native verification uses approved isolated profiles/mocks.

## Acceptance criteria
- [ ] Keep an existing valid agent_id across restart, harness/root/SID changes and copied-descriptor handoff; create it once for a new descriptor, without a new reset/rename command.
- [ ] Use one private generation in existing ownership proof/receipts for true transitions; idempotent same-runtime calls reuse it. Keep PID/birth/boot/harness/SID/profile checks, no public field or new registry.
- [ ] Propagate captured generation through workers/fingerprints, pending bindings, original callbacks/cleanup and native receipts; same-process A-B-A cannot revive an old action or stop successor workers.
- [ ] Atomic publication/recovery distinguishes committed private generations even with identical public descriptor bytes; preserve previous history locators and safe legacy handling without label-only adoption.
- [ ] Affected Core/adapter/worker/configuration controls pass, including realistic concurrency/crash/legacy negatives; update concise affected guides. Integrated Native/release gates belong to TASK-095.

## Progress
Ready for independent component review. Exact source `4f285127a6fb68f833361512baaa529aa48e573e`, parent public `e2a6686855cf60c0b06642887298abde195bb338`; 31 owned works/ paths (11 runtime/resource, 16 test, four guide paths), no root README/workflow/version/dependency/package change. The public ID persists; private generation is compared/captured through current owners, native receipts, worker equivalence/stop and source bindings. Idempotent registration reuses it. An unchanged public descriptor is not rewritten: atomic private-record replacement commits its generation. Legacy receipts remain readable but cannot borrow a successor's generation.

Verification PASS on the pinned source: full unmodified `tests/unit/` **6738 passed, four opt-in cases deselected** (`--no-cov`, 122.37s); affected eight-module plus real-worker lifecycle group **289 passed** (7.40s); lifecycle/adapter/worker-shutdown group **193 passed** (8.15s), proportionally reused. New meaningful controls cover same-process/SID ABA, old captured refresh/finalizer refusal, pre/post-private-commit interruption, pending-candidate generation reuse, concurrent idempotence, legacy migration/replay, copied descriptor/no authority, malformed generation and real worker predecessor/successor handoff. Existing adapter/fixture tests now expect stable labels plus changed generations; no native input, model or admission guard was relaxed. Ruff lint/format 25 affected Python files, `report_ci --requirements`, four guide link-target/fence checks and source diff/parity PASS. Initial broad failures were obsolete TEST label/public-commit expectations, corrected with generation assertions; no unresolved failure.

No coding-client Native execution, owner-profile/history mutation, new registry/public field/CLI flag, branch/PR/push or release operation. Changed native properties and full coverage/fresh packages/both-OS CI remain TASK-095. Four existing native fixture expectations/waits were aligned; those cases were not executed here. Mind: recalled NORM-001, TASK-090 identity feasibility and saved-config/runtime identity; captured the identical-public-bytes commit and generation lesson in [shared developer note](../../../../agents/developer/.notes/saved-config-runtime-identity.md), explicitly scoped to Python component evidence. Existing shared note remains local; it was not newly imported into Git.

## Estimation
Developer/1 proposes **8 points**, initial manager **8** preserved. Approved CHANGE-021 requires one private generation through Core publication/recovery, native receipts, worker fingerprints/cleanup and legacy admission while public identity stays stable. Main uncertainty is same-process A–B–A and byte-identical descriptor commit/recovery, not generating an ID. Owning crash/concurrency/legacy controls span these existing boundaries without adding a registry; TASK-095 owns integrated qualification. Comparables: completed TASK-077 (8, identity-safe persistent definitions/worker association) and TASK-087 (8, coupled native owner/history/tmux boundaries). Both are broader compositions than a single adapter patch; this is similarly coupled but bounded by the approved mechanism.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **8 points**. 8 matches the coupled generation/publication/receipt/worker migration and ABA/crash uncertainty, comparable to077/087; no registry or extra verification scope is assumed. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Initial submission via review/.unassigned, intended reviewer/1. Review exact `e2a66868..4f285127` (31 paths) against approved CHANGE-021. Inspect private-generation equality/receipt propagation, worker association, same-public-byte atomic commit, legacy and pending/current source selection; reuse adequate exact-source checks above. Existing Native fixture policy assertions changed without new cases/input changes. All AC component evidence is ready; integrated actual Native/package/coverage/release qualification is explicitly TASK-095. Corrections return directly to original reviewer. No self-acceptance or final release claim.

## Review
Pending deliverable.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.
