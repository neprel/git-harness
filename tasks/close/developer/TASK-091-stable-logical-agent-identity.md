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
- [x] Keep an existing valid agent_id across restart, harness/root/SID changes and copied-descriptor handoff; create it once for a new descriptor, without a new reset/rename command.
- [x] Use one private generation in existing ownership proof/receipts for true transitions; idempotent same-runtime calls reuse it. Keep PID/birth/boot/harness/SID/profile checks, no public field or new registry.
- [x] Propagate captured generation through workers/fingerprints, pending bindings, original callbacks/cleanup and native receipts; same-process A-B-A cannot revive an old action or stop successor workers.
- [x] Atomic publication/recovery distinguishes committed private generations even with identical public descriptor bytes; preserve previous history locators and safe legacy handling without label-only adoption.
- [x] Affected Core/adapter/worker/configuration controls pass, including realistic concurrency/crash/legacy negatives; update concise affected guides. Integrated Native/release gates belong to TASK-095.

## Progress
B1 correction ready for direct affected re-review. Exact source `b2a99be1c0c2903c9d9ebcef7cddaed6a58503e6` atop `4f285127` changes eight receipt-consumer/test paths (36 net works/ paths vs public `e2a66868`). OpenCode now retains the exact locked RegistrationReceipt.owner and refuses a changed fresh readback. Narrow analogous audit fixed initial Claude channel publication and Antigravity original-checkpoint capture; neither may obtain its original generation from a post-lock successor lookup. Pi, Codex and Claude owned-launch consumers already preserve the committed receipt. No additional registry/locks/native wait/default/worker/history relaxation.

Three owning Python interleavings were RED at the original candidate, then GREEN after correction: identical descriptor, native PID/birth and SID, with a real Core same-SID generation transition between register and receipt consumption. Final full unmodified four affected suites **152 passed in 5.75s** (`--no-cov`); eight-file Ruff lint/format, diff and live/source parity PASS. Antigravity bridge positive also asserts the forwarded generation. Prior `4f285127` **6738 unit passes/four opt-in deselections**, 289 owning/real-worker and 193 lifecycle/shutdown passes remain reused only for unchanged scope; they are not claimed rerun on this correction. Native/package/full coverage/release qualification remains TASK-095.

TASK-092 was only at baseline/read-only preparation when B1 arrived; no Pi launcher/history implementation or shared-doc delta exists yet. No owner files/history, shared index, workflow/version/package/Native/branch/PR/push changes. Mind: original-receipt/ABA lesson extended in [shared developer note](../../../agents/developer/.notes/saved-config-runtime-identity.md): matching logical/public bytes after lock release is not proof of the originally committed owner. Private shared note not imported into Git.

## Estimation
Developer/1 proposes **8 points**, initial manager **8** preserved. Approved CHANGE-021 requires one private generation through Core publication/recovery, native receipts, worker fingerprints/cleanup and legacy admission while public identity stays stable. Main uncertainty is same-process A–B–A and byte-identical descriptor commit/recovery, not generating an ID. Owning crash/concurrency/legacy controls span these existing boundaries without adding a registry; TASK-095 owns integrated qualification. Comparables: completed TASK-077 (8, identity-safe persistent definitions/worker association) and TASK-087 (8, coupled native owner/history/tmux boundaries). Both are broader compositions than a single adapter patch; this is similarly coupled but bounded by the approved mechanism.

Original developer proposal belongs to one TASK-091–095 batch; reviewer agreement is recorded below. This is not product acceptance or implementation activation. Mind: reused NORM-001, approved packet/research and completed comparison outcomes; capture none, planning application only.

Reviewer/1 agrees, 2026-12-23: **8 points**. 8 matches the coupled generation/publication/receipt/worker migration and ABA/crash uncertainty, comparable to077/087; no registry or extra verification scope is assumed. Proposal4b81a4e2 and approved021 scope reviewed in one response; initial manager points retained. No counter, added obligation or implementation approval. Manager verifies the full committed batch before continuation.

## Review request
Direct correction to original reviewer/1. Inspect exact `4f285127..b2a99be1` eight-path receipt delta, the OpenCode interleaving and analogous Claude/Antigravity controls. Preserve original reviewed component scope/negative controls and agreed eight points; no full Native/package replay is requested. B1 developer response: exact locked receipt preserved, current successor readback refuses instead of being relabeled; the analogous consumers use the same original-owner boundary. Independent affected verdict pending, no self-acceptance.

## Review
Reviewer/1 **CHANGES REQUIRED**, 2026-12-23; exact source4f285127a6fb68f833361512baaa529aa48e573e vs publice2a66868. Reviewed all31 changed paths, generation/publication/worker/native-receipt flows and meaningful owning tests/docs; live parity verified before the independent control. Existing6738unit/289/193 owning evidence reused within component scope; Native/packages/coverage remain095, not new component gates.

**B1 — BLOCKER / PRODUCT, AC3; CHANGE021 FEATURE-002 R3 and FEATURE-003 R5.** OpenCode registration.py:211–231 calls register without return_receipt, releases the mutation lock, then obtains registered_owner(target,data) and emits that newly read owner as the original receipt. A legal same-process/same-SID generation transition between those calls leaves identical descriptor bytes; process/SID/current-root checks still pass, so the original helper captures the successor generation. This violates the captured-original/no-adoption rule even though ordinary sequential stale-receipt tests pass. Plugin-local queue ordering does not make the Core registration/readback pair atomic across independent callers/reloaded plugin instances.

Independent Python-only control reused tests.unit.test_opencode_registration.bridge/native_witness: wrap service.register, call real register for A1, perform one real same-SID register with retired_owner=A1 after its lock releases, then return the original descriptor. bridge.execute() succeeds and its emitted receipt.owner equals A2 rather than A1. Command PYTHONPATH=. uv run pytest -q -o addopts= -p tests.conftest TEMP/test_receipt_race.py: **1 failed**, assertion original operation adopted successor generation (10.90s). The scratch control is /var/folders/_c/9qkspkfn7pl3m133nn9666g40000gn/T/review091-tfngbj2n/test_receipt_race.py; all data/processes are existing synthetic Python fixture inputs, no coding-client/Native execution or product edit. Initial external scratch invocation lacked PYTHONPATH and failed plugin import before collection; corrected invocation above is the causal result.

Minimum correction: request and preserve the RegistrationReceipt.owner committed by this exact register call (as already done for Pi/Codex/Claude owned launches), revalidate it against current ownership when returning, and refuse changed ownership instead of relabeling the receipt. Add the owning interleaving negative with identical descriptor/PID/SID; preserve idempotent reload/ABA/cleanup behavior. Check affected receipt consumers for the same post-lock adoption, without a new ledger/lock-held native wait or unrelated redesign. Direct correction to reviewer/1; affected re-review only. No historical Native race occurrence or successor-worker termination is claimed from this control.

No other concrete blocker established. Mind: applied original-owner/ABA and same-public-bytes publication lessons; this material finding is recorded here, no redundant inventory/proof artifact. Return to developer/1 for the narrow correction; no product/release acceptance.


### B1 affected re-review and final component verdict
Reviewer/1 **ACCEPT**, 2026-12-23; exact correction b2a99be1c0c2903c9d9ebcef7cddaed6a58503e6 atop4f285127. B1 resolved: OpenCode retains committed RegistrationReceipt.owner, verifies current descriptor/owner after native root observation and refuses successor readback. Initial Claude channel publication also compares exact committed owner; Antigravity forwards it into capture, which refuses any different current generation. These changes preserve the original receipt instead of adopting a successor; no new ledger or callback-held native wait.

Inspected all eight correction paths and live/pinned byte parity, three meaningful identical-descriptor/PID/SID interleaving negatives and Antigravity bridge positive. Reused adequate exact-correction full affected152P/Ruff8 evidence, with earlier6738unit/289/193 controls limited to unchanged scope. No additional test/Native replay needed. Original initial review scope stands; all five component criteria now pass, no remaining blocker/nonblocking finding. Stable public identity, private-generation/ABA/worker/callback and atomic-publication/legacy properties are component-qualified. Actual changed Native behavior, packages, branch coverage and integrated release gates remain required TASK-095; this ACCEPT grants none of that unexecuted credit.

Mind: original committed receipt must cross the lock boundary intact; developer shared role lesson already updated. Preserved original B1/causal evidence and corrected-source history; no duplicate proof artifact or product edit. Ready for manager closure; component review stopped.

## Decisions
Owner approved CHANGE-021 on 2026-12-23; no product changes preceded approval. Research TASK-090 is separate from the implementation estimate. Existing seven-job policy/three-final-source-green/build-only/privacy/review gates remain.

## Closure
Manager closed successfully on 2026-12-23 after reviewer/1 ACCEPT at 9cb071fc of exact corrected source b2a99be1 (original4f285127). All component criteria pass; B1 ownership-receipt race resolved with deterministic regressions, no remaining findings/debt. Full Native/coverage/fresh packaging/release remains mandatory TASK-095; no publication or current-spec application claimed. TASK-093 dependency is now satisfied; TASK-092 remains the current developer assignment.
