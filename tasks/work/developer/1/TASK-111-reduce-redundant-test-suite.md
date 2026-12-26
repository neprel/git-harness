---
id: TASK-111
title: Reduce redundant tests while preserving observable coverage
priority: 1
points: 8
estimate_status: agreed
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
- [ ]Bounded before/after family plan identifies retained observable requirements, duplicates/parameter products removed and unique failures retained; no parallel inventory/report system.
- [ ]Redundant tests/cases are actually deleted or simplified; retained tests target public behavior and meaningful failures rather than source/body mirroring.
- [ ]Existing coherent regression, branch coverage, Native/package guarantees remain; any material gate change receives separate explicit disposition before implementation.
- [ ]Report actual collected expanded cases, test-function count and comparable execution duration before/after using existing pytest/reports; explain changed scope without claiming Native or CI evidence from collection.
- [ ]Reviewer verifies the reduction preserves meaningful independent oracles; no accepted110 implementation or elapsed test migration is re-estimated.

## Progress
Implemented first bounded test-only consolidation; product source remains byte-identical to accepted b54379de and coverage configuration is unchanged. Removed the35-case per-client extracted runner retention matrix; actual main now covers acceptance/cycle success/failure, excluded suites, interruptions, observer failures and existing evidence without replacement. Filesystem socket/FIFO/symlink handling and real owned signal controls remain. Replaced the six unused activity permutations in launch preview with one forbidden-probe/unchanged-bytes control. Removed Pi's literal parser-invocation inventory and duplicate compile-only test; actual SEED/resumed/busy consumer, reload/process and CLI tests remain.

Reduced independent parameter products rather than hiding checks in loops: retain all19 progress schema/phase cases with representative outer error/INT/TERM mappings, both OS/client entry paths, all four PTY drain endings and each wait-status category; advisory metadata and shared-server flags no longer cross every unrelated case. Cleanup projection now pairs typed/boundary fields in four realistic reports instead of applying each scalar to every field. HTTP queue negatives retain redirect/auth/server groups and all exact receipt, lost/partial, target, process and import guards. Unique Native receiving/history/package gates are unchanged and unexecuted.

Frozen comparison: accepted product b54379de, tests62664dde, coherent7848 collected/7816P/32Native-deselected,204.40s default coverage on local macOS ARM64/Python3.13; actualbranch5554/6534=85.00153045607591%. Same AST counting method over frozen tracked tests gives2776 test functions (284 Python test/support files), replacing the historical approximate inventory. Current count is2772 functions. Full0cfdf6af run collected7698 (7666P/32Native-deselected),150 fewer expanded cases; actual branch5554/6534=85.00153045607591%, and comparison of executed product branch edges with110 shows zero removed/added edges. That run took208.98s including an extra JSON coverage report; it establishes no speed improvement. Final exact-default-command timing follows the assertion correction below.

Affected checks:422P runner/Codex progress/gate/common launch;409P actual progress/Pi consumer/Codex+OC APIs;160P owning Codex launch/selection/real descendant-sibling handoff. These are no-coverage functional scopes, not coverage acceptance. All changed files pass Ruff. Reviewer found one TEST regression in consolidation: dict equality accepted integer1/0 for bool fields and float signed exits. Restore exact bool identity/int types in the four-report test, without restoring the Cartesian product; all four corrected cases pass. Next: final exact-default coherent run on the corrected revision, then normal component handoff. No product repair, Native case, package, CI or new selection/exclusion authority follows.110 remains closed; no active Native handles or owner/shared-index mutation.

Mind: recalled task111's retained-oracle plan and NORM001/QUALITY; bounded role/project note-name search had no test-reduction hit. Capture: none; the standard Python equality/type issue is recorded with its correction here, without a duplicate knowledge/report artifact.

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

Developer/1 proposes **8 points** in ONE TASK111/remaining108 batch, retaining initial manager8. The bounded three-family reduction crosses entrypoint/process/transport and history failure oracles; uncertainty is separating genuinely duplicate products from unique behavior while retaining the very narrow85% branch margin and comparable measurements. Completed [TASK-086](../../../close/developer/TASK-086-reduce-macos-python-ci-matrix.md) (3 points) is a smaller fixed matrix reduction with retained gates; completed [TASK-052](../../../close/developer/TASK-052-simple-compatible-hooks.md) (5 points) simplified five consumer contracts with configuration and lifecycle compatibility.111 is broader in oracle consolidation and coherent verification, so8 is proportional. No accepted110 migration, elapsed diagnostics, new product feature or exhaustive all-test audit is included. One reviewer response agrees/counters; implementation still requires110 closure and manager activation.

Reviewer/1 agrees **8 points** in the ONE TASK111/remaining108 response, 2026-12-26. The three proposed families are bounded, but consolidation crosses actual entry/signal/private-retention, selected-recipient/process races and distinct transport/import failure oracles. Completed086 (3) is a substantially narrower fixed matrix reduction; completed052 (5) is a useful simplification comparison, while111 must reconcile independent oracles across layers and preserve the existing tight branch gate with comparable before/after evidence. Eight is proportional to that uncertainty and verification. No independently useful split has been demonstrated beyond the already bounded families; do not turn the work into an exhaustive census, abstraction or extra acceptance stage. Accepted110 work and elapsed migration/diagnostics are excluded. Preserve the stated meaningful failures and existing thresholds/Native/package contracts; a number authorizes no waiver. Estimate agreement is not implementation or reduction acceptance. Manager verifies scope/dependency and activates under the existing owner instruction.

## Review request
Pending normal first submission with actual before/after results and retained observable/failure mapping.

## Review
Pending.

## Decisions
Preserve110 scope/authority and current candidate data. No fleet hold or new per-test permission loop. Owner's test-minimization intent does not itself waive approved coverage/native/package contracts. Manager resolves actual conflicts and delivery placement from a reviewable plan; no extra final gate is created preemptively.

## Manager activation
Manager verifies agreed1118/1088, completed110 and the actual fixed product baseline; bounded test-only simplification is authorized now. This implements existing NORM001/FEATURE011 and owner optimization intent, not a new product behavior or coverage waiver. Prior queued/planning statements are superseded by this activation; agreed8 excludes all accepted110 work. Product changes, native fixture/provider method changes, new dependencies or material required-oracle reductions require concrete disposition rather than scope drift. Routine duplicate removal/causal test correction within the three families needs no per-case grant.
