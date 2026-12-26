---
id: TASK-111
title: Reduce redundant tests while preserving observable coverage
priority: 1
points: 8
estimate_status: agreed
outcome: completed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness/FEATURE-011"]
depends_on: ["TASK-110"]
---
# Objective
Substantially reduce redundant expanded test cases and maintenance cost without weakening required product behavior or qualification.

## Scope
Bounded implementation of the owner's optimization direction, with aggressive test-minimization intent relayed by supervisor/1: aggressively optimize/truncate the approximately7700-case suite. NORM001 and FEATURE011 already require sufficient observable tests rather than implementation mirroring. This is separate from completed110: its accepted implementation/migration/coherent baseline is not counted again here.

At a safe checkpoint propose a bounded set of test families to reduce: duplicate behavior repeated across layers, redundant parameter cross-products, exact private structure/AST/body assertions and obsolete tests beyond those already retired by110. Favor one common behavior proof plus only owning format/transport-specific differences. Inspect the existing native-suite/gate/progress/launch clusters first; do not create a new audit framework, test abstraction or dependency merely to reduce visible count.

Preserve independent wrong-recipient, partial/unknown submission, data loss/duplication, import/recovery, actual process/cleanup, native receiving/history and package/privacy regressions where they prove distinct required behavior. Keep existing85% branch/four portable cells/seven protected jobs/required Native suites and release gates. Report a concrete conflict with those contracts to manager; no silent threshold reduction, coverage exclusion, skip/xfail, selection trick or metric gaming. Count reduction is an outcome, not an arbitrary numeric test limit.

## Acceptance criteria
- [x]Bounded before/after family plan identifies retained observable requirements, duplicates/parameter products removed and unique failures retained; no parallel inventory/report system.
- [x]Redundant tests/cases are actually deleted or simplified; retained tests target public behavior and meaningful failures rather than source/body mirroring.
- [x]Existing coherent regression, branch coverage, Native/package guarantees remain; any material gate change receives separate explicit disposition before implementation.
- [x]Report actual collected expanded cases, test-function count and comparable execution duration before/after using existing pytest/reports; explain changed scope without claiming Native or CI evidence from collection.
- [x]Reviewer verifies the reduction preserves meaningful independent oracles; no accepted110 implementation or elapsed test migration is re-estimated.

## Progress
Completed the bounded three-family reduction at TEST ccf564fac4b032e14a06cd45fd1498af3f944aa0 (initial consolidation0cfdf6af). Product source remains byte-identical to accepted b54379de; coverage configuration, selection, Native fixture/provider nodes and package gates are unchanged. This does not claim the entire approximately7700-case suite was aggressively reduced or that the remainder is irreducible.

Removed the35-case per-client extracted runner retention matrix in favor of actual main controls, including acceptance/cycle success/failure, excluded suites, interruptions, observer errors and existing evidence. Retained real owned signal/tempdir/primary/privacy and filesystem-copy controls. Replaced six unused launch-activity permutations with one forbidden-probe/unchanged-bytes control. Removed Pi literal parser/compile inventories while retaining actual message/busy/reload/receiving consumers. Independent progress/schema, PTY endings/status, advisory metadata/flags and HTTP refusal classes are paired instead of multiplied; receipt/recipient/import/process/OS failures remain distinct. No checks moved into hidden loops.

Final exact-default `uv run --locked pytest -q` on ccf564fa passes **7666 tests**,32 Native deselected,86 warnings,**208.77s**, macOS ARM64/Python3.13. Frozen62664 baseline:7816P/32D,204.40s. Current run is4.37s slower; no runtime improvement is demonstrated. The earlier0cfdf full run (208.98s with extra JSON reporting) is intermediate evidence only. Final actual product branch coverage is **5554/6534=85.00153045607591%**, combined90.20%; executed product branch edges are exactly equal to110 (zero removed/added). Final logs/coverage export remain `/tmp/task111-final-coherent.txt` and `/tmp/task111-final-coverage.json`; Git holds the actual test changes. The JSON export ran after the timed default command.

Actual collected count:7848→7698,150 fewer expanded cases. Same AST test-definition counting over tracked Python tests/support:2776→2772 functions;284 files unchanged. Nine-file current pytest collection confirms968 cases; table below identifies the disjoint family reductions. No threshold/denominator/exclusion/skip/xfail/gate change. Global Ruff and403-file format check pass. Affected422/409/160P functional checks are scoped supporting evidence, not a second coverage gate.

One reviewer finding during affected discussion: dictionary equality lost exact boolean/integer type oracles. ccf564fa restores valid bool identities and signed-exit int types in the four-report test;4 focusedP/Ruff and reviewer affected correction confirmation close that specific issue. It does not require the old Cartesian product and does not constitute formal111 acceptance.

Limits: only the recorded bounded families were reduced; four functions and1.91% of the whole suite were removed, with no demonstrated speed gain. Actual Native receiving/history, bothOS, packages, CI and release readiness remain108, unexecuted and unclaimed here. No product repair/new audit/framework/dependency/Native action or shared-index mutation.110 remains closed. No active owned Native handles.

Mind: recalled the settled retained-oracle plan, NORM001 and QUALITY; bounded role/project note-name search had no reduction hit. Capture: none; the standard Python equality/type issue and correction are retained here without a duplicate knowledge/report artifact. Ready for normal independent component review; stop111 implementation after committed submission unless a concrete finding is returned.

### Measured reduction

Current nine-file collection is968 cases versus1118 from frozen62664 parameter rows; whole-suite collected count independently confirms150 removed. No rows moved into hidden loops. Function counts use the same AST definition count before/after, including Native/support test functions.

| Family (disjoint file groups) | Expanded cases before → after | Functions before → after |
| --- | --- | --- |
| Runner/progress/gate/Pi consumer (`codex_native_gate`, `native_failure_retention`, `codex_progress`, `native_incomplete_report`, `pi_native_suite`) | 737 →606 | 175 →171 |
| Launch (`launch`, `codex_owned_launch`) | 180 →171 | 77 →77 |
| Advisory/HTTP outcomes (`codex_api`, `opencode_api`) | 201 →191 | 68 →68 |
| Entire suite | 7848 →7698 | 2776 →2772 |

This removes13.42% of the bounded families and1.91% of whole-suite expanded cases. It is a bounded reduction, not a claim that the rest of the suite is irreducible. Required Native nodes, gates, source denominator and configuration are unchanged. Counts do not prove Native/package execution or faster runtime.

### Bounded family reductions proposed for implementation

| Family | Remove or consolidate | Independent oracles retained |
| --- | --- | --- |
| Native runner, progress and retention gates | Repeated source/AST/body shape assertions and equivalent report-shape parameter products already covered by actual entrypoint controls. | Actual installed/module entry dispatch, main→pytest→temporary-directory retention ordering, primary exception/status/streams, both supported signal-report shapes, handler restoration, private/public exclusion and success-no-copy. Actual OS differences remain separate. |
| Launch and selected-recipient controls | Remaining generation/receipt implementation mirrors and repeated wrapper assertions for the same child/selection outcome. | Actual child, descendant and sibling association; changed SID/endpoint/PID-birth before write; selection CAS/interleaving; exact created-worker cleanup, Native nonzero and unknown startup. Keep owning transport distinctions rather than substitute a common mock. |
| Parameter products around input and outcomes | Equivalent absent/malformed/advisory mode/version combinations that reach the same validated consumer outcome. Retain one representative per distinct parser or semantic failure, plus required valid cases. | Essential protocol/config validation, wrong target, partial/lost versus completed submission, unknown import creation/readback, copied-ID mutation, tools/branches/content/provenance, locks/fsync and privacy. Do not combine failure classes merely because their exit code matches. |

Use existing tests/helpers and pytest/coverage reports; no new audit framework, dependencies or broad source census. During authorized implementation report each family's removed expanded cases and function count, plus the coherent total. The existing supervisor inventory2770 functions/220files/1302 parametrize decorators is historical and is not asserted as the current function baseline. Obtain comparable before/after function counts through the same existing counting method at the frozen revisions. Compare runtime with the same default coverage command/environment and selection; the earlier187.93s no-coverage failure run is not comparable to204.40s. Report actual results rather than promise a numeric case or speed target.

The85% branch margin is only0.00153 percentage points. No concrete contract conflict is demonstrated yet, but deleting a unique exercised behavior can breach the gate: consolidate that behavior into a retained meaningful case or report the conflict, never alter the denominator or add branch-mirroring tests for a percentage. Native receiving/history, four portable cells, seven jobs and fresh package/privacy oracles remain required even where unit wrappers are redundant. This planning record executes none of those checks and adds no108 gate.

## Estimation
Initial manager8: cross-layer redundancy/parameter reduction while preserving independent behavior/coverage and classifying gate conflicts. Comparable110 test migration is only an uncertainty reference, not completed work to charge twice; choose completed test simplification comparables if available. The proposal and single reviewer response below settle8; no estimate vote remains pending. No hours/LOC-based estimate or unbounded all-test audit.

Developer/1 proposes **8 points** in ONE TASK111/remaining108 batch, retaining initial manager8. The bounded three-family reduction crosses entrypoint/process/transport and history failure oracles; uncertainty is separating genuinely duplicate products from unique behavior while retaining the very narrow85% branch margin and comparable measurements. Completed [TASK-086](../../close/developer/TASK-086-reduce-macos-python-ci-matrix.md) (3 points) is a smaller fixed matrix reduction with retained gates; completed [TASK-052](../../close/developer/TASK-052-simple-compatible-hooks.md) (5 points) simplified five consumer contracts with configuration and lifecycle compatibility.111 is broader in oracle consolidation and coherent verification, so8 is proportional. No accepted110 migration, elapsed diagnostics, new product feature or exhaustive all-test audit is included. One reviewer response agrees/counters; implementation still requires110 closure and manager activation.

Reviewer/1 agrees **8 points** in the ONE TASK111/remaining108 response, 2026-12-26. The three proposed families are bounded, but consolidation crosses actual entry/signal/private-retention, selected-recipient/process races and distinct transport/import failure oracles. Completed086 (3) is a substantially narrower fixed matrix reduction; completed052 (5) is a useful simplification comparison, while111 must reconcile independent oracles across layers and preserve the existing tight branch gate with comparable before/after evidence. Eight is proportional to that uncertainty and verification. No independently useful split has been demonstrated beyond the already bounded families; do not turn the work into an exhaustive census, abstraction or extra acceptance stage. Accepted110 work and elapsed migration/diagnostics are excluded. Preserve the stated meaningful failures and existing thresholds/Native/package contracts; a number authorizes no waiver. Estimate agreement is not implementation or reduction acceptance. Manager verifies scope/dependency and activates under the existing owner instruction.

## Review request
First submission for independent review of TEST ccf564fa against frozen62664, fixed product b54379de. Verify the three-family removals and retained actual runner/signal, recipient/process/CAS, typed/privacy/partial/unknown/import and OS-specific oracles; counts and limitations are above. Required local coherent/branch/static checks pass. The affected typed-oracle finding is corrected; formal acceptance and Native/package/release qualification are not self-declared. Remaining reviewer criterion is intentionally unchecked until independent review.

## Review
Reviewer/1 **ACCEPT**, 2026-12-26, exact TEST ccf564fac4b032e14a06cd45fd1498af3f944aa0 against frozen 62664dde; product remains b54379de. All five bounded criteria pass. No remaining blocker or nonblocking finding in this task. Dependency110 is closed and the agreed 8-point scope is unchanged; no accepted110 work is re-estimated.

Independently reviewed all nine changed test files across the three agreed families. Actual main/tempdir/primary/privacy/signal/handler-restoration controls replace the removed per-client extracted retention matrix; retained endpoint/filesystem cases cover their distinct failure behavior. Forbidden-probe plus unchanged bytes is stronger than the unused launch-activity result permutations. Progress schema cases, OS/client entry paths, PTY endings/statuses, required transport/config/receipt identities, recipient/process/selection races, partial/lost/completed outcomes and import/recovery remain distinct. The changes remove redundant products rather than hiding cases in loops, changing selection or introducing helpers/frameworks. Source/coverage/workflow and Native/provider/package nodes are unchanged. Exact boolean/integer cleanup projection assertions were restored at ccf564fa; that affected finding is closed.

Independently checked tracked AST counts: 284 Python files remain, 2776→2772 test functions; exactly nine test files changed. Reused adequate before/after family collection evidence: 1118→968 expanded cases (150 removed, 13.42%); coherent whole-suite 7848→7698 (1.91%). Final existing log confirms 7666 PASS/32 Native deselected/86 warnings/208.77s. Final coverage JSON independently confirms 5554/6534 actual branches=85.00153045607591%, combined90.20%; reused the worker's same-executed-edge comparison with zero lost/added product edges. No threshold, denominator, exclusion or required gate changed. Equal coverage alone is not the oracle-preservation argument; the retained failure/consumer checks above provide it. No redundant full-suite replay was needed.

The same default command took 208.77s versus 204.40s; no speedup is established. Acceptance covers the bounded 13.42% family reduction and maintenance simplification, not completion of an aggressive whole-suite reduction or proof the remainder is irreducible. Actual Native receiving/history/responsiveness, bothOS, packages, CI and final readiness remain108. No Native execution or qualification is inferred from collection, synthetic tests or this verdict.

Mind: recalled the settled family plan, task quality/NORM001 and prior affected typed-oracle check. No new reusable failure or owner correction arose in the final review; the standard equality/type defect remains recorded with its correction, with no duplicate note artifact needed.

## Decisions
Preserve110 scope/authority and current candidate data. No fleet hold or new per-test permission loop. Owner's test-minimization intent does not itself waive approved coverage/native/package contracts. Manager resolves actual conflicts and delivery placement from a reviewable plan; no extra final gate is created preemptively.

## Manager activation
Manager verifies agreed1118/1088, completed110 and the actual fixed product baseline; bounded test-only simplification is authorized now. This implements existing NORM001/FEATURE011 and owner optimization intent, not a new product behavior or coverage waiver. Prior queued/planning statements are superseded by this activation; agreed8 excludes all accepted110 work. Product changes, native fixture/provider method changes, new dependencies or material required-oracle reductions require concrete disposition rather than scope drift. Routine duplicate removal/causal test correction within the three families needs no per-case grant.

## Manager routing
First formal reduction review to original reviewer/1. Verified fixed115 product-source files/coverage configuration againstb54379de and offered test revisionccf564fa. Four worker criteria are checked; the fifth reviewer-verification criterion is correctly left for independent review. Assess bounded retained independent oracles, real case/function delta, exact branch-edge equivalence and honest no-speedup/limited whole-suite result. The1.91% global reduction is not represented as fulfillment of a broad aggressive whole-suite reduction. No Native/package/CI qualification or new product requirement follows.

## Manager closure
Completed the bounded three-family111 outcome after independent ACCEPTf3e696ce. Exact TESTccf564fa versus62664, fixed product/configb54379de, coherent7666P/32Native-deselected and identical5554/6534 executed branch edges verify the scoped result. No unresolved blocker/debt. Actual reduction is150 expanded cases (13.42% scoped/1.91% whole) and4 functions; runtime208.77s versus204.40s demonstrates no speedup. This does not resolve an unbounded whole-suite aggressive-reduction ambition or establish irreducibility. No additional audit/production edit is automatically authorized or promised. Existing meaningful oracles/gates remain, and accepted110 work is not charged again. Broader test reduction is a limitation to report, not a fabricated completed result or a new release gate. TASK108 now owns remaining integration; no Native/package/CI/release claim at closure.
