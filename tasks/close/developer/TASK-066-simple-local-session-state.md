---
id: TASK-066
title: Simplify local session identity and lifecycle state
priority: 1
points: 8
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-002#R2", "git-harness/FEATURE-002#R3", "git-harness/FEATURE-002#R4", "git-harness/FEATURE-003#R5", "git-harness/FEATURE-009#R1", "git-harness/FEATURE-001#R6", "git-harness/FEATURE-003#R6", "git-harness/FEATURE-004#R3", "git-harness/FEATURE-004#R4"]
depends_on: ["TASK-061"]
---

# Objective

Simplify local session identity and lifecycle state. Implement only the exact owner-approved CHANGE-017 contract and this deliverable.

## Scope

Document minimal ignored local serialization and recovery before changing code;
retain usable existing native history bindings and public descriptor fields.
Replace activation-specific interfaces and redundant proof ledgers with direct
native session/root query and PID/create_time/boot checks. Remove hidden helper
attestation and polling after registration. Verify concurrent init/run/stop,
crash between local/descriptor writes, copied/stale PID state, delayed callbacks,
OpenCode root/descendant switching and explicit manual GC. Do not lose history or
repair genuinely ambiguous active writers by deletion. Native-dependent claims
wait for actual mock-backed verification; portable tests cover deterministic races.

## Acceptance criteria
- [x] Document the minimal ignored local serialization/recovery mapping before code changes; retain public descriptor fields, saved native IDs and usable local history bindings without canonical JSONL/Git rewriting.
- [x] Use PID/process-create-time/boot and direct selected native root/session observations; replace activation enrollment, redundant ownership proof ledgers and hidden helper attestation without adding another registry.
- [x] Current-session waiting does not busy-poll after registration; concurrent init/run/stop and interrupted publication preserve coherent data and do not adopt unknown active writers.
- [x] Observed same-process changed root/SID retires the original workers and gets a fresh label; same-SID reload and OpenCode descendant views preserve the correct owner; delayed callbacks cannot touch successors.
- [x] Focused regressions prove stale/copied process state, PID reuse, root switching, ordinary manual cleanup/GC and actual error outcomes; changed native-mode claims wait for scoped native proof and independent acceptance.

## Execution

2026-12-18 manager created this canonical queued task after direct owner approval of independently PASSed CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. This task is not claimed or started.

## Review request

Reviewer/2 independently reviews the submitted exact source revision, affected requirements and appropriate functional evidence. Do not implement or perform redundant native runs merely to duplicate accepted evidence. Changes invalidate affected prior approvals.

## Review

### Reviewer/2 independent review — ACCEPT (2026-12-18)

Reviewer: `reviewer/2`. Candidate: exact 141-file + 4-removal packet `442d60574d8790d51d8b527cbb78c7aa55eb5c87e404224c6c30714efc3302ce` under approved `CHANGE-017` plus owner `FEATURE-002` R3 manual-init clarification. Evidence: [reviewer-2/verification.json](../../../probes/TASK-066-simple-local-session-state/reviewer-2/verification.json), [SUBMISSION.md](../../../probes/TASK-066-simple-local-session-state/SUBMISSION.md), [TEST-CONTRACT-MAPPING.md](../../../probes/TASK-066-simple-local-session-state/TEST-CONTRACT-MAPPING.md).

**Integrity & scope checks (PASS):**
- 141/141 live files match `packet/source-hashes.json` and `packet/sources/`; 113/113 runtime files match `packet/runtime-source-hashes.json` (exact set); 4/4 deleted paths (`activation.py`, `activation_harness.py`, `activation_run_program.py`, `test_activation.py`) are absent; 140/140 evidence files, 4/4 requirement hashes, 5/5 manifests, and recomputed `packet_sha256` match verbatim.
- Root `LICENSE`, `works/pyproject.toml`, `works/uv.lock`, `.github/workflows/`, and protected `TASK-059` source8 non-import AST remain unchanged.

**Design, contract & AC1–AC5 verification (PASS):**
- **Minimal local state & legacy bindings**: `DESIGN.md` predates edits; `local_state.py` + `session.py` implement coherent v2 `owners.json` local-before-public publication with `previous` recovery slot and legacy `owners.json`/`activation-intent.json` source-binding reads without rewriting canonical JSONL/Git history. Workers consolidate into one exclusive `UUID.pid` with read-only legacy compatibility.
- **No enrollment / GUARD / lifetime polling**: `activation.py` and enrollment protocol removed (`harnesses/base.py`); `GUARD` removed from `invocation.py` and Codex/Claude/Antigravity helpers (direct `-I -B -m` entries); `launch.interactive()`, `antigravity/foreground.py`, `codex/launch.py`, and `claude/supervisor.py` replace post-registration polling with blocking child waits. Pi single-request correlation confirmed transport-only; retained Darwin primitives (`tmux.py` `_darwin_tty` pgid/tdev/tpgid and `codex/runtime.py` Darwin FD/flock pending `TASK-068`) are narrowly documented and use `psutil.create_time` for birth.
- **Owner manual-init clarification**: Verified `commands/init.py:99` (`descriptor_only=bool(args.session and not args.hook)`) and `session.py:699-702` save descriptor-only manual init with `entry=None` (no fabricated PID/boot/owner/receipt/binding), `check` reports unknown/exit 5, live/uncertain/active-candidate replacement guards remain enforced, and hooks/managed startup still require live process identity.
- **Same-process root/SID, A-B-A & B/C fixes**: Verified `session.py:736-809` label retention on reload and fresh-label + original-worker retirement on observed SID/root transitions and A-B-A returns; OpenCode `witness.py` direct `{"operation":"current"}` query; Codex B fixed at all 4 `HistoryStore` sites (`codex/launch.py:65,90,200,314`); OpenCode C fixed in `opencode/registration.py:main()` (`suppress(OSError, GitHarnessError)` returning 1 without uncaught second `BrokenPipeError` or retry).
- **Independent replays**: 25 core/adapter suites **815 PASS** (`commands/init.py` 100%, `invocation.py` 91%, `launch.py` 87%, `local_state.py` 85%); 5 unchanged public manual-init cases + synchronization + 20 synthetic cross-harness routes **82 PASS**; OpenCode TS 14-case mock-Solid/fake-helper Bun probe **PASS** (explicitly bounded to callback logic, not real Solid or native acceptance); `ruff check src tests scripts`, 139-file `ruff format --check`, and `report_ci.py --requirements` **PASS**.
- **Full portable receipts verified on disk**: `full-portable-stage24.xml` (**5,965 PASS**, 20 Native deselected, 0 failures/errors/skips) and `full-coverage-stage24.json` (**90.7848% combined**, **92.8956% line**, **85.3319% branch** >= 85%).
- **Boundaries**: Zero native client calls, zero owner configuration changes, zero reviewer product edits. Later `TASK-068`/`TASK-070` native gates remain required for live native and real-Solid qualification.

**Verdict: ACCEPT** — transitioning `TASK-066` to `tasks/done/developer/TASK-066-simple-local-session-state.md` for `manager/1` closure.

## Decisions

Estimate and dependency definitions match the approved full-release plan. Only canonical close/ tasks satisfy dependencies; do not bypass blocked work. Use uv and existing approved test tooling. Native clients run only in isolated Linux Docker or hosted macOS with local mocks, never the owner's installed clients/profiles or paid inference. Preserve Git history, original failed evidence, licenses and unrelated owner files. No unapproved dependencies, transports, CLI options, new workflows or scope expansion. Report material gaps before changing the contract.


### Developer/1 claim and inventory start — 2026-12-18

TASK-061 close/developer verified, manager explicitly authorized claim after063 submission. Begin inventory/design before source changes. Complete112runtime baseline preserved under probes/TASK-066-simple-local-session-state/baseline-source with SHA manifest matching063 inspected source. TASK063 audit argv/Codex suppliedEnvironment/OpenCode error-reply sites remain untouched pending independent disposition and manager assignment; A/B/C not automatically folded into066. No Native/owner config/dependency work.


### Manager assignment of verified TASK-063 helper defects — 2026-12-18

Independent review accepted two minimal ordinary-correctness cases within this helper/local-state refactor. (B) Codex _empty_final_sync/finalize must construct HistoryStore from the supplied captured Environment, not ambient defaults; inspect read-only snapshot constructor sites as well and preserve the actual passed target/receipt. Verify divergent supplied512K versus ambient64K settings deterministically; do not blindly change unrelated constructors without a caller argument. (C) If OpenCode registration.main cannot report an error because its synthetic/native bridge is closed, finish nonzero without a second uncaught BrokenPipe, mutation retry or lost original cleanup. If the activation helper is removed, preserve this behavior at its replacement boundary rather than patching dead code. Add focused regressions and trace these cases in the submitted evidence. Original8points retained; report material unexpected effort rather than silently expanding scope. Background argv defect A is separate TASK-072; avoid duplicate implementation/shared-file conflicts.


### Developer/1 read-only checkpoint / sequencing handoff — 2026-12-18

Before any066 product edits, manager proposed TASK-072 first to isolate its processes.py mutation. Current066 work is inventory/design only: probes/TASK-066-simple-local-session-state/DESIGN.md records serialization/recovery, legacy history-binding mapping, original worker cleanup, direct OpenCode root query and source/test order. Complete112runtime baseline preserved and hashed. No066 product source/test edits exist. Audited A/B/C source bytes remain unchanged; manager now explicitly includes B/C in066, A is canonical072. Developer agrees manager may return066 to rolequeue and assign072; worker will not move/claim a second personal task before manager coordination. Resume066 from this checkpoint after072 submission/review boundaries. Preserve actual usable former-source bindings without retaining whole enrollment machinery.


2026-12-18 developer/1 agreed to the manager sequencing checkpoint: inventory/DESIGN.md and112baseline retained, zero product/test edits. Manager returns066 to role queue while072 is completed first, preventing overlapping processes.py changes. This is agreed sequencing, not a new technical dependency, cancellation or estimate change. Resume066 after personal072 submission/review boundaries permit. Explicit B/C scope remains authorized.


2026-12-18 manager resumes066 as sole personal assignment after agreed checkpoint and independently accepted/closed072. Shared processes.py review is complete; no further generic approval is required. Implement approved017 minimal state/identity/lifecycle scope and explicit B/C corrections, preserving captured native bindings, history integrity, original-worker cleanup and proven Codex route until068 gate. Use existing approved tools and scoped functional tests; no Native experiment outside a concrete reviewed test scope.


### Manager technical boundary clarification — 2026-12-18

Developer identified two existing Darwin primitives not represented by psutil: tmux recipient foreground process-group observation and the proven Codex managed-route SID-file descriptor/flock association. Retain only these operation-critical existing interface uses where necessary for FEATURE-003 R3 safe recipient submission and FEATURE-007 R1's preserve-proven-route contingency. This is not permission to retain binary attestation, enrollment, raw process-birth parsing or adversarial repeated filesystem proofs. Use psutil.create_time consistently for birth; do not adopt a new /bin/ps product dependency merely to remove the existing OS interface cosmetically.

Record exact retained helpers/fields and why normal OS/process APIs available here do not replace their function. Preserve their existing behavior and scoped portable regression proof without claiming fresh Darwin native acceptance. TASK-068 may remove a managed-route-specific primitive only after its ordinary Codex both-OS gate passes; any other replacement must preserve actual foreground/writer correctness under approved contracts. No new requirement, native test mode, dependency or old proof-ledger authority is introduced. Independent reviewer/2 checks this bounded distinction in TASK-066.


### Developer/1 implementation checkpoint — 2026-12-18

Source refactor remains in progress; no review packet or acceptance claim. Updated DESIGN.md and TEST-CONTRACT-MAPPING.md under probes/TASK-066-simple-local-session-state describe ordinary publication, source bindings, worker consolidation, blocking child waits and bounded retained OS primitives. Manager explicitly confirmed grouped public-outcome replacement rather than 1:1 private activation test migration; immutable baseline-tests and manifests preserve the originals. Latest collection succeeds: 5974 portable tests selected, 20 Native tests deselected. Intermediate evidence: ordinary-birth-stage2.xml125P, consolidated-workers-stage2.xml89P, codex-wait-stage2.xml139P, ordinary-io-cold-stage4.xml63P, direct-root-io-stage2.xml58P, retained-contexts-stage2.xml29P. These are scoped/intermediate receipts, not aggregate qualification. Earlier failed/interrupted receipts remain preserved. No Native client invocations, owner config changes, new dependencies, fleet sessions or LICENSE edits. Remaining groups include supervisor/plugin adaptation, invocation regressions and full portable85% coverage/Ruff. Original8points retained; material effort reported to manager without fabricated hours.


### Pending public init contract clarification — 2026-12-18

Developer identified a material compatibility ambiguity: approved017 FEATURE-002 R3 says bind SID/native process and fail missing essential identity, but existing test_registration.py::test_builtins_explicit_init_and_unknown_check expects initial explicit SID-only manual init to save a descriptor and check unknown without native PID. This is public behavior, not a retired enrollment test. Manager verified the existing case and asked owner one bounded question. Recommended clarification preserves fresh descriptor-only manual init with unknown availability/no live-owner or callback authority, while native hook/run registration still requires actual process identity and existing live/uncertain replacement guards remain. Alternative is fail every unbound init before writing. No answer inferred yet; do not change affected behavior/assertions or approved requirement bytes until owner decides. Continue independent ordinary state/worker/direct-root regressions; preserve this blocked boundary in evidence.


### Existing Bun fixture boundary — 2026-12-18

Developer verified Bun/Node already available without installation. Manager permits a bounded pytest-driven subprocess fixture using that existing Bun runtime to execute unchanged registration.ts against fake native metadata/spawn and an owned temporary Unix listener. This reuses existing language/runtime and subprocess-fake test techniques; it is not a replacement test framework, new dependency, native client launch or authorization to change CI provisioning. Use generated private HOME/config/temp paths and no package auto-install/download, real providers or owner/native profiles.

If solid-js reactivity is mocked, evidence proves callback/control-flow behavior only, not real Solid scheduling or OpenCode integration. Preserve that limit and the later TASK-068/070 actual native gates. Prefer an already available real Solid runtime only if usable without new installs/tool substitution; lack of it does not justify a dependency. Keep Python-only portable suite independent of Bun. Put Bun-dependent component proof in the existing toolkit/native-test boundary or scoped probe pending070 integration, not as an implicit new portable requirement or a silently skipped required test. No new job/workflow/setup command. Record exact command, source bytes, mocked boundaries and results; reviewer/2 independently verifies sufficiency. Owner manual-init clarification remains separately pending; unrelated work continues.


### Developer/1 independent checkpoint — stage21, 2026-12-18

Owner manual SID-only init choice remains pending; no public CLI assertion was changed and no review submission is made. Exactly five genuine public cases are listed in probes/TASK-066-simple-local-session-state/pending-public-init-stage21.json. Two other path-forwarding setup failures were corrected within manager-authorized runtime fixture scope: a saved offline descriptor is adopted by an actual owned Python PID/create_time, then the child exits before launch checking; the alias case uses actual test-process identity. All four selected-path tests PASS (stage20).

Independent stage17 portable subset:5943PASS,27deselected (20Native and7 explicitly excluded pending cases),90.678254% combined line/branch coverage. This is not a whole-default-suite PASS. Immutable stage17-source and stage17-runtime-source-hashes anchor that result. Later malformed-state fixes have scoped150PASS and89PASS receipts; final-independent-stage21.xml covers final local-state/native-context/path fixtures. stage21-runtime-source-hashes.json anchors current113 runtime files. Ruff check and format check PASS for139 changed Python files (ruff-stage20.log). No unrelated full scan repeated while blocked.

The existing-Bun resource probe now has14 callback cases; resource-verification-in-progress.json carries exact bytes/command/mocks. Mock Solid proves callback control flow only, not real Solid scheduling or actual Native acceptance. Stage17 emitted81 SQLite ResourceWarnings from unchanged Antigravity history/test connection scopes; no suppression or unrelated history-lifecycle expansion was made. Full final portable coverage and exact review packet remain pending owner decision. LICENSE SHA256 remains fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341. Original8points retained; no fabricated time or acceptance.


### Owner resolved manual init boundary — 2026-12-18

Owner: "preserving existing behavior". Preserve existing ordinary manual explicit-SID init success with saved descriptor/no native PID, check unknown/exit5, no fabricated RuntimeOwner/callback/live-worker or delivery authority, and unchanged existing live/uncertain replacement guards. Hooks and managed startup still require actual process/session identity. This supersedes the earlier pending question/hold, not other public checks. Current and approved017 FEATURE-002 R3 are clarified directly with one additional scenario, preserving approved snapshot/history and original8points. Implement this compatibility boundary with the five retained genuine public cases; do not bulk-rewrite them to expect failure. Run the affected five first, then the full existing portable suite and exact packet qualification once ready; native claims remain later gates.


### Developer/1 final implementation submission — 2026-12-18

Owner clarification implemented within original8points; no further approval hop. Exact packet442d60574d8790d51d8b527cbb78c7aa55eb5c87e404224c6c30714efc3302ce under probes/TASK-066-simple-local-session-state/packet/packet.json records141 changed files,4 explicit deletions,113 runtime hashes and frozen sources. Baseline112 + accepted072 overlay and original tests remain immutable. SUBMISSION.md maps every criterion, explicit063 B/C and retired private tests to functional evidence; no self-review or closure.

Final full default portable suite5965PASS,20Native deselected, zero extra deselections/skips/failures/errors,90.784751% combined coverage (line92.895587%,branch85.331943%); full-portable-stage24.xml/.log and full-coverage-stage24.json/.xml. Ruff all src/tests/scripts PASS and139 changed Python format PASS. Five original public CLI cases pass unchanged, expanded65 manual/local/context cases PASS. Exact TS mock-Solid/fake-helper callback proof14cases; real Solid/Native qualification remains later gated.81 unchanged Antigravity SQLite ResourceWarnings are recorded, no suppression/scope expansion. LICENSE unchanged; no Native client, owner config, dependency, Git history or release changes.

Independent reviewer must verify the exact packet and boundaries; task moves atomically without overwrite to global review/.unassigned per protocol. Checkboxes represent developer completion/evidence, not reviewer acceptance.


2026-12-18 manager routed exact442d6057 to original reviewer/2. Added metadata references for already assigned captured defaults, unbound helpers/diagnostics and worker identity/lifecycle criteria (no scope/estimate change). Review approved017 plus owner manual-init clarification, retained Darwin operation-critical interfaces, B/C, publication/legacy bindings and retired-test behavior mapping. Default portable result is5965PASS with90.784751% combined and85.331943% branch coverage; do not label combined coverage as branch coverage or mock-Solid unit execution as actual native proof. No later-task semantics/ordinary Codex route change is accepted here. Hold submitted141 files while review proceeds.


### Manager closure — 2026-12-18

Close TASK-066 after independent reviewer/2 ACCEPT of exact442d6057 (141files/4removals/113runtime). Approved017 plus owner manual-init clarification, ordinary publication/legacy bindings, worker/PID/boot/callback behavior, helper/wait simplification, B/C and bounded Darwin interfaces independently verified. Original8point estimate and all earlier failures/baselines retained. This is portable/core implementation acceptance, not actual native/real-Solid or ordinary Codex queue qualification;068/070 remain required. Full release61points:29closed,32remaining. This closes065/067 prerequisite066;067 is assigned next as the priority1 critical-path task.
