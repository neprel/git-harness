---
id: TASK-063
title: Validate remaining independent audit findings and propose minimal corrections
priority: 2
points: 3
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-001#R6", "git-harness/FEATURE-003#R6", "git-harness/FEATURE-006#R1", "git-harness/FEATURE-006#R4", "git-harness/FEATURE-011#R8"]
depends_on: []
---

# Objective

Separate reproducible defects from unsupported claims in reviewer/2 audit items 3 and 5–10; return minimal correction proposals before additional implementation.

## Scope

Use bounded source inspection and deterministic existing test tooling, without native clients or source implementation:

- Item 3: config sends required trust/nested setup information through diagnostics.warn without an active stream. Reconcile FEATURE-006 required instructions with FEATURE-003 quiet warnings. The approved choice is concise required setup results on normal stdout unless quiet, with successful stderr empty; TASK-065 implements it. Verify traceability, do not reopen the owner choice or restore ordinary warnings.
- Item 5: reproduce background argv roundtripping. Separated '--message -b' is not a valid argparse example; valid equals forms remain intact. Check accepted clustered flags such as -bv/-vb and interpreter -b without spawning workers.
- Item 6: establish which polling is necessary before registration/receipt and whether post-registration polling or exit lock contention has an observable defect. Preserve late registration and cleanup authority; propose no new timing threshold.
- Item 7: test ignore rules in their actual per-directory .gitignore context, both root and configured nested targets; do not infer a failure solely from a leading slash.
- Item 8: inspect existing native ALL acceptance/manifests: CI already runs Antigravity in Linux and macOS acceptance loops. An omitted separate version-matrix entry alone does not justify a redundant job.
- Item 9: distinguish unused defaults, captured Environment propagation, operation budgets, broken pipes and actual stderr behavior with concrete callers/counterexamples. Do not blanket-remove timeouts or change history enablement.
- Item 10: distinguish obsolete platform restriction messages from truthful historical test evidence. Propose editorial corrections without broadening supported modes.

## Acceptance criteria
- [x] Each remaining claim has a reproducible counterexample or a precise unconfirmed/not-a-defect disposition linked to source or retained evidence.
- [x] Config output conflict and any substantial behavior change are reported to the owner before implementation.
- [x] Proposed fixes preserve existing CLI, ownership, delivery and history behavior; no duplicate work with TASK-058/059 or TASK-060/061/062.
- [x] Reviewer independently checks conclusions; manager receives concrete follow-up scope only for confirmed gaps.

## Execution

2026-12-18 manager triage records reviewer/2 report at HEAD d878d73e. This task authorizes verification/proposals only, not implementing the entire audit as stated.

## Review request

Reviewer/2 checks corrected examples and factual dispositions against actual contracts and evidence, without editing implementation or duplicating native execution.

## Review

### Reviewer/2 independent review — ACCEPT (2026-12-18)

Reviewer: `reviewer/2`. Candidate: exact 17-file verification packet `d98cbd2e0bd9c38d68fb83df383024acbe801977aae077228525142510737ac3` under approved `CHANGE-017`. Evidence: [reviewer-2/verification.json](../../../probes/TASK-063-remaining-audit-validation/reviewer-2/verification.json), [REPORT.md](../../../probes/TASK-063-remaining-audit-validation/REPORT.md).

**Integrity & boundary checks (PASS):**
- 17/17 evidence files match `evidence-hashes.json` and recomputed `packet_sha256`; original audit preserved unchanged; zero product, test-suite, CI, or owner-config edits (`TASK-060`/`061`/`062` accepted files and root `LICENSE` intact).

**Independent validation of items 3 and 5–10 (PASS):**
- Verified all dispositions directly against `works/src/` and `.github/workflows/ci.yml`:
  - **Item 3**: Confirmed; already owner-resolved under `CHANGE-017` (`TASK-065` stdout setup results, `TASK-069` warning deduplication).
  - **Item 5 (Follow-up A)**: Confirmed clustered `-bv`/`-vb` survives exact-token filtering (`timer.py:73`, `watcher.py:572`, `processes.py:846`) and interpreter `python -b` is stripped, while `--message=-b` / `--name=--background` survive and separated `--message -b` is invalid argparse.
  - **Item 6**: Confirmed post-registration `0.01s` polling and zero-budget exit lock contention behavior; already scoped to `TASK-066`/`069` without overclaiming owner latency or permanent conflict.
  - **Item 7**: Confirmed not a defect across 4 isolated Git repo contexts (root/nested x default/custom names); no blanket ignore rewrite.
  - **Item 8**: Confirmed `native-linux` and `native-macos` both provision `all` and run Antigravity; no redundant `native-versions` job.
  - **Item 9 (Follow-ups B & C)**: Confirmed B (`codex/launch.py:207,321` ignore supplied `environment` when constructing `HistoryStore`; non-blocking note that read-only `.snapshot()` calls at lines 64, 89 also omit `request.environment`) and C (`opencode/registration.py:271-272` unguarded `pipe.write()` in `except` lets a second `BrokenPipeError` escape). Confirmed `history_enabled=False` is an unused declaration only, OpenCode `run(pipe)` env and 5/2/5 internal lifecycle caps are not proven defects, `cli.main` synchronous `BrokenPipeError` is already caught, and Codex essential-field stderr messages are actual errors.
  - **Item 10**: Confirmed editorial drift vs truthful historical cohort evidence; scoped to `TASK-071` and affected `TASK-066`/`068`/`069` edits without broadening support.
- Independent replay: `probes/TASK-063-remaining-audit-validation/test_audit.py` **27 PASS** (0.40s), Ruff check and format **PASS**; developer `existing.xml` (417P) and `probe-final.xml` (27P) receipts verified on disk. Zero native calls or spawned workers.

**Verdict: ACCEPT** — transitioning `TASK-063` to `tasks/done/developer/TASK-063-remaining-audit-validation.md` for `manager/1` closure and follow-up assignment (A as minimal bounded fix; B/C coordinated into `TASK-066`).

## Decisions

Queued after TASK-059 runtime experiment and accepted fixes TASK-060/061/062. No artificial dependency links; preserve audit and historical review records. Do not attribute owner's latency or startup failure to these candidates without evidence. No additional CI workflow, process, dependency or research framework.


2026-12-18 reviewer/2 confirmed independent review availability after TASK-059 and submission through the task review queue. No reviewer product edits; queued tasks remain inactive.
Reviewer corrected the background examples: separated --message -b is invalid argparse input; clustered -bv/-vb and interpreter python -b remain the concrete cases to verify. For config setup output, reviewer proposes A: concise required native-trust/nested instructions on stdout during non-quiet config, nonfatal warnings suppressed; B: verbose-only notices with a specification reconciliation. A is the recommended proposal, not owner approval or implementation authorization; preserve empty default stderr. Manager must report material contract changes before implementation.


### Owner-approved activation reconciliation — 2026-12-18

Owner approved exact CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. The previous queue hold pending scope approval is lifted. Points, worker/reviewer and historical audit/review records remain unchanged. Approved replacement contracts govern this task; old preservation instructions do not reinstate mechanisms explicitly removed by017. Frozen TASK-059 evidence remains immutable, while authorized future working-source changes are outside its qualification.

This remains bounded verification/proposals, with concrete public-behavior cases feeding TASK-070. Owner approved required config setup stdout in TASK-065 and field-warning deduplication in TASK-069; those choices are resolved. Actual polling/state removal belongs to TASK-066. Do not duplicate those implementations. Report any additionally confirmed CLI/environment/default defect with minimal correction scope so manager assigns it under the existing approved public contract; do not silently add features or soften tests.


### Developer/1 claim — 2026-12-18

Claim after TASK-062 formal review submission, under manager sequence authorization and approved CHANGE-017. Scope is bounded verification/proposals only, no product implementation or Native clients. Resolved config-output/polling follow-ups remain TASK-065/066/069.


### Developer/1 formal verification submission — 2026-12-18

Exact probe/evidence packet `d98cbd2e0bd9c38d68fb83df383024acbe801977aae077228525142510737ac3` under probes/TASK-063-remaining-audit-validation. REPORT.md gives dispositions for every item3,5–10; original audit copied byte-for-byte from manager's exact supplied path with identity/hash. reference-source-hashes.json identifies inspected source/contracts/workflows, not a changed-source candidate. No product/test-suite/CI implementation.

AC1 worker evidence:27 deterministic new probe cases PASS +417 existing affected tests PASS. Valid equals message/name preserved; separateddashmessage rejected by parser. Confirmed clusteredbackground/interpreterflag counterexamples; correct per-directoryignore in root/nested default/custom contexts; actual ALL native acceptance on bothOS includesAgy. Polling/source observations and fakeexit-lock contention preserve original17/warning, do not claim ownerlatency/permanentconflict. Item9 split into actual suppliedEnvironment omission in2Codexconstructors, OpenCode double-brokenpipe, unconfirmedOpenCodeenv mismatch, contextualinternalbudgets and actualessentialerrorstderr (not ordinarywarnings). Item10 distinguishes false runtime platform text/doc drift from truthful historiccohort evidence.

AC2 resolved configstdout ownerchoice traceable to approved017/TASK065; no new implementation. Minimal extra corrections sentmanager through native messaging before any implementation: background token/cluster/interpreter handling including shared guard;2CodexsuppliedEnvironment constructors;OpenCode failed-error-reply termination. No blanket timeout/default/history-policy changes. AC3 no overlap implementation with058–062; accepted060/061/062sources unchanged, rootLICENSEsame; frozenresearch untouched. Nativecalls0/newprobe workers0/ownerconfig0/workflow0. TemporaryGitfixture contexts are isolated, not workspace mutations. NewprobeRuff/format PASS. AC4 independent reviewer/2 decision pending; manager receives exact followup scope in REPORT.

Submit globalreview for originalreviewer2 to independently check examples/dispositions, no worker self-review/closure. Other eligible tasks remain separate.


2026-12-18 manager routed exactd98cbd2e bounded audit to original reviewer/2. Independently validate each disposition and A/B/C counterexamples; do not implement fixes or reopen already approved setup/warning decisions. Manager will assign minimal correction scope after verified findings, with any estimate change explicit. Current066 may perform inventory/design, with audited source mutations held until review reconciliation.


### Manager closure and follow-up assignment — 2026-12-18

Close TASK-063 research/verification after independent reviewer/2 ACCEPTd98cbd2e. A/B/C are verified defects; other audit dispositions remain bounded and do not certify a fix or owner-failure cause. Allocate TASK-072(2points) for background argument roundtrip. Explicitly assign captured Codex Environment (including checking snapshot callers) and nonzero OpenCode closed error-pipe termination to the existing TASK-066 helper/state refactor, retaining its original8point estimate. No new requirements, broad timeout changes, extra CI jobs or ignore rewrite. TASK-070 gains072 as a required functional correction before integrated acceptance. Original59point plan is preserved; added2point defect correction makes61total,19closed,42remaining.
