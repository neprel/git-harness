---
id: TASK-062
title: Keep Antigravity owned Python diagnostics out of the native TUI
priority: 2
points: 2
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-006#R3"]
depends_on: []
---

# Objective

Apply the existing target-local Python diagnostic boundary to the separately executed Antigravity foreground helper.

## Scope

Reviewer/2 audit item 4: antigravity/foreground.py main calls supervise directly and prints Git Harness diagnostics to inherited stderr. Reuse run_with_diagnostics at the verified target boundary, including configured path names. Preserve native file descriptors, terminal behavior, native exit status, command errors and cleanup. Do not add logging infrastructure or redirect native fd2.

## Acceptance criteria
- [x] Antigravity helper Python warnings/diagnostics append to the selected runtime diagnostics.log, retaining prior content and existing permissions.
- [x] Native TUI I/O and result/cleanup semantics remain intact, including diagnostic-write failure behavior.
- [x] Focused existing-style isolated helper tests pass; independent reviewer accepts exact implementation and affected regressions.

## Execution

2026-12-18 manager source inspection confirms the missing helper diagnostic wrapper; existing approved contract already covers interactive owned Python diagnostics.

## Review request

Reviewer/2 checks target selection, diagnostic failure behavior and native I/O boundary. Do not implement during review.

## Review

### Reviewer/2 independent review — ACCEPT (2026-12-18)

Reviewer: `reviewer/2`. Candidate: exact 2-file packet `a1099a546bdcc60a9312917e5f3894901c977addd7e24c1bc1cb9f08dc765a7a` under approved `CHANGE-017` (`FEATURE-003#R6`, `FEATURE-006#R3`). Evidence: [reviewer-2/verification.json](../../../probes/TASK-062-antigravity-owned-diagnostics/reviewer-2/verification.json).

**Integrity & scope checks (PASS):**
- 2/2 live files match `source-hashes.json`, `frozen-source2/`, and `baseline-source + source.patch`; 18/18 evidence files match `evidence-hashes.json` and recomputed `packet_sha256`.
- Scoped strictly to `works/src/git_harness/harnesses/antigravity/foreground.py` + `works/tests/unit/test_antigravity_foreground.py`. `TASK-060`'s 10 files, `TASK-061`'s 4 files, and root `LICENSE` remain untouched.

**Design & AC1–AC3 verification (PASS):**
- `foreground.main()` hoists the existing `os.environ.get(runtime.REGISTRATION) != str(target)` handoff check (previously inside `supervise()`) before opening `diagnostics.log`, preventing spurious directory/log creation on mismatched target selection, then wraps unchanged `supervise()` in shared `run_with_diagnostics()` and handles `DiagnosticFileError` identically to `codex/launch.py` and `claude/launch.py`. Bounded ordinary correctness only — no extra attestation, no new logging infrastructure, `supervise`/`finalize` and native fd2/stdout inheritance unchanged.
- Independent replays: `test_antigravity_foreground`, `test_diagnostics`, `test_antigravity_integration`, and `test_run_command` **199 PASS** with `--cov-reset` branch coverage **90.76%** (`foreground.py` 91%, 100% on changed lines; `diagnostics.py` 91%); 2-file `ruff check` and `ruff format --check` **PASS**.
- Developer receipts verified on disk: `baseline.xml` (6F/6), `helper.xml` (38P), `affected.xml` (649P initial coverage-command history retained), `affected-corrected.xml` (650P), `foreground-coverage-corrected.json` (90.66%).
- Boundaries: zero native client calls, zero owner configuration changes, zero reviewer product edits; warning deduplication stays in `TASK-069` and state simplification in `TASK-066`.

**Verdict: ACCEPT** — transitioning `TASK-062` to `tasks/done/developer/TASK-062-antigravity-owned-diagnostics.md` for `manager/1` closure.

## Decisions

Queued after TASK-059 frozen runtime experiment and higher-priority configuration/metadata corrections. No new CLI switch, environment variable, native mode, owner mutation or host harness invocation.


2026-12-18 reviewer/2 confirmed independent review availability after TASK-059 and submission through the task review queue. No reviewer product edits; queued tasks remain inactive.


### Owner-approved activation reconciliation — 2026-12-18

Owner approved exact CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. The previous queue hold pending scope approval is lifted. Points, worker/reviewer and historical audit/review records remain unchanged. Approved replacement contracts govern this task; old preservation instructions do not reinstate mechanisms explicitly removed by017. Frozen TASK-059 evidence remains immutable, while authorized future working-source changes are outside its qualification.

Keep this two-point task on the Antigravity Python diagnostic boundary and native I/O/finalization behavior. Warning deduplication across command/helper scopes is explicitly owned by TASK-069, not an implicit expansion of TASK-062. Native helper waiting/state simplification is coordinated through TASK-066/069.


### Developer/1 claim — 2026-12-18

Claim after TASK-061 formal global review submission, as manager authorized. CHANGE-017 approved; depends_on empty. Scope remains shared Python diagnostics wrapper and focused helper regression; no warning-deduplication/state/native scope.


### Developer/1 formal review submission — 2026-12-18

Exact two-file packet `a1099a546bdcc60a9312917e5f3894901c977addd7e24c1bc1cb9f08dc765a7a` under probes/TASK-062-antigravity-owned-diagnostics; see REPORT.md, verification.json, source-hashes.json, frozen-source2 and source.patch. Runtime scope only foreground.py; tests only test_antigravity_foreground.py.

The verified absolute selected Target is checked against existing registration handoff before diagnostic open, then existing run_with_diagnostics wraps unchanged supervise. Initial DiagnosticFileError names the failed path before native spawn. Python warnings/finalization diagnostics append to the selected runtime log, including configured directories/filenames or explicit file target; native descriptors stay inherited. supervise/finalize/receipt/child/sync/stop logic unchanged.

AC1/AC2 worker evidence: default/custom/explicit target append+inode+mode checks, Python stderr separation from actual rawfd2/native stdout, zero/nonzero result; initial open failure/no spawn; later write/flush failure retains cleanup and native nonzero; original final-sync failure logs/stops original owner; changed target refuses before file creation. AC3 worker checks: all Antigravity unit suites +shared diagnostics+run integration650 PASS, foreground branch-aware90.6593% >=85%, whole-projectRuff PASS/two-fileformat PASS. Baseline six expected failures reproduced isolated in-memory without working-source mutation. Initial649 behavioralPASS with inherited fullprojectcoverage34.04% threshold failure retained; corrected pytest-cov --cov-reset selects actual affectedmodule and passes threshold. Independent acceptance pending.

TASK-061 acceptedsource4 unchanged, root LICENSE same. No Native/owner configuration/dependencies/release or TASK-066/069 work. No live-client qualification claim. Submit globalreview for original reviewer/2; no self-review/closure.


2026-12-18 manager routed exacta1099a54 to original reviewer/2. Review diagnostic boundary, selected-target validation scope, append/write failure handling and preserved native fd2/exit/finalization; reject unnecessary new ownership/attestation gates under017. No native duplication or owner configuration work.


### Manager closure — 2026-12-18

Close TASK-062 after independent reviewer/2 ACCEPT of exact2-file packeta1099a54. Existing selected-target validation, Python diagnostic wrapper and native I/O/finalization boundary verified; no extra attestation added. Original failure/coverage-command evidence preserved. Points2 unchanged; approved full release59points now has16closed and43remaining. This does not qualify native Antigravity or final release behavior; TASK-069/070 retain their assigned scope.
