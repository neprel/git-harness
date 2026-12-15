# TASK050 local readiness — R1 correction required

Reviewer/1, 2026-12-13. Exact uncommitted candidate base17ad76368c5a0460e7fd9a6dab6a4101214813c1, approved11 existing paths, canonical44009c835b18c02b1b046a68ecfd0b22875c70921a3e9bbe762c461f70a910a9b0c. **LOCAL READINESS: CHANGES REQUESTED**, one concrete test defect; task remains WORK, no formal acceptance or transition. No reviewer tests, Native, source/index/owner/CI/publication action.

## R1 — cold SessionStart negative is never executed

works/tests/unit/test_codex_configuration.py:93–114 parameterizes event over SessionStart/SessionEnd, but its timeout-check loop at97 binds the SAME event name and finishes with SessionEnd. Therefore command selection100 and input103 always use SessionEnd for BOTH parameter cases. The else assertion114 for hook registration refusal is unreachable. Two green parameter IDs in focused202 XML do not demonstrate a cold installed SessionStart refusal. This is definite Python variable binding visible statically; no test rerun was required to establish it. It does not show a product defect or negate actual positive owned SessionStart evidence.

Required minimal correction: use a different loop variable for timeout inventory, preserving the event parameter through command/payload selection and its event-specific assertion. Keep both parameter cases, legacy code5/no-output/no-target-write requirements and the existing timeout checks. Rerun the existing configuration unit home (plus normal focused lint as appropriate), record exact updated one-file/440 hashes and preserve original202/native source scopes. No product/Native fixture change, new test framework, full suite or repeat Native run is warranted solely for this test-name correction. Existing actual Native product bytes remain valid; a new exact local readiness receipt must identify the corrected test snapshot. Manager coordinates implementation/source window.

## Other reviewed scope: no concrete blocker found

Owned callback path is structurally bounded to known app-server/remote immediate-helper routing, process snapshot/UID/entry/cwd/home checks and final stable snapshots; recognized callbacks return0 silently without reading current descriptors, requesting Native RPC, enrolling/registering, syncing/stopping or borrowing cleanup authority. No second installed_invocation/package rehash/proof protocol/public mode/environment variable introduced. Unknown/unrecognized contexts retain legacy guarded behavior. Original owning-helper receipts/finalization remain unchanged.

Codex helper validates original arguments/routing before using existing run_with_diagnostics around unchanged run. Diagnostic open failure precedes child launch, shared deferred I/O/exit/signal/cleanup semantics retained. Existing shared tests plus actual exec/PTY parameterization verify append to target-derived file while direct/native child fd2 stays PTY. No shared diagnostic implementation changed. Native diagnostic facts record3871 additional-field warnings in three diagnostic files and no such Python warning in five terminal captures. Warning data is preserved, not suppressed.

Selective configuration code changes only explanatory messages; merge/installed version-origin-resource guard behavior stays. Native private unsupported fixture_user_setting→supported description preserves the unrelated-field assertion, rather than adding product filtering. Actual main return observer retains installed guard/exec parent and stores only sticky event exit codes in existing executed-hooks.json; a nonzero result cannot be erased by later0. Actual current run reports managed Start0/End0 and Start0 after first turn, provider8/0rejections, five original exits[0,0,5,0,0], no forced/remaining Native. Original callback/history/queue/import/receipt/cleanup oracles retained. Normal startup consent/browser review happens in private fixture UI without model requests, product auto-trust or injected trust DB. Parse-error and wrong inventory fail; no extra deadline/process/artifact.

Actual zero-turn source WAS SAVED: source_absent/fresh_sid/warning_recorded=false; new_owner/same_registration/no_inference=true. Correct same-SID resume; no all-true requirement. Older absent-branch published evidence remains separately source-qualified, not relabeled. Installed112 and all executed changed sources match; only nonexecuted docs/configuration.md clarification followed the passing Native run. No hosted Mac qualification or new release/package artifact claimed.

Diagnosis retains unknown original owner inner exception, actual controlled mode mismatch, Python exec warning escape and failed fixture setup history. Missing event was not code5 proof; later invalid fixture parser and ANSI consent matcher failures are explicitly qualified. Final Native1P34.58s is latest0.177.4/LinuxARM/network-none/audit with closed owned containers. Docs accurately require normal hook trust, conditional future verified update+config, no owner live-state repair/replay/restart, and do not treat private1.0.2-version candidate as newly published1.0.2.

## Verification performed

All440 disk hashes and canonical digest match09c835; delta is exactly approved11, other429 unchanged. All23 safe upstream evidence hashes verified; focused XML202 cases has zero failures/errors/skips, subject to R1's effective-coverage caveat. Root LICENSE unchanged, shared index empty. No unrelated/spec/product/version/dependency/workflow changes, public feature expansion or self-review. Relevant contracts FEATURE007R1/R2, FEATURE006R1/R3/R6 and FEATURE003R6 inspected; no new owner decision required for this bounded correction. Published1.0.2 evidence remains historical.


## R1 correction recheck — local readiness PASS

New4407fffca18, only timeout-loop variable renamed; other439 files and original23 evidence unchanged. R1 resolved using exact static/AST/source-hash and existing11-unit XML/lint evidence. [Narrow recheck](R1-RECHECK.md), [verification](R1-recheck-verification.json). Earlier09c835 CHANGES REQUESTED verdict above is historical; current local readiness PASS applies to7fffca18. WORK/no formal acceptance; no Native/full repetition or source/owner action by reviewer.


## Packaging-only local readiness — PASS2a55e961

Only three exact1.0.3 version lines changed from R1; prior11 functional files unchanged. All440 disk hashes, original23/R1seven/version11 evidence hashes,198-unit XML/29distribution result,112 runtime files per archive/resources/two sdist docs and preserved1.0.2 pair independently verified. [Packaging-only review](VERSION-LOCAL-READINESS.md), [verification](version-local-verification.json). No tests/build/Native repeated, no formal acceptance/transition/publication; actual1.0.3 hostedbothOS remains pending.


## Narrow diagnostic local readiness — PASS25f05cc9

Exact3 test-only diagnostic delta inspected; all440/source437 unchanged/runtime112/sharedschema boundaries and original74 XML/safe10+prior23/7/11/76 hashes independently verified. Receipts rethrow original errors and retain assertions; fixed marker/seen/code values use existing failure_observation/record_failure, original rejection unchanged, no privacy data exported. [Narrow review](DIAGNOSTIC-LOCAL-READINESS.md), [verification](diagnostic-local-verification.json). This is diagnostic readiness ONLY; actual hosted10P2F1cancel remains BLOCKED, no newNative/test/CI/source/owner action or formal acceptance.


2026-12-13 reviewer/1 subsequent observer/precondition scope: LOCAL READINESS PASS at440159eb826, basec97. Exact4 test-only delta and evidence independently verified; no concrete findings. See [scoped review](OBSERVER-LOCAL-READINESS.md) and [verification](observer-local-verification.json). Historical Mac cause UNKNOWN; prior hosted packets remain blocked. WORK/no formal acceptance. Earlier R1 finding/resolution and later scoped reviews remain intact.


Subsequent exact3 hook-error review at4401d260b71/basecf9: CHANGES REQUESTED H1 incomplete-object/array payload export and H2 partially redacted quoted credential with spaces. See [review](HOOK-ERROR-LOCAL-READINESS.md), [actual-path counterexamples](hook-error-privacy-counterexamples.json). Other local scopes/history remain intact; historic Mac cause UNKNOWN, hosted BLOCKED, task WORK/no transition.


Same-reviewer H1/H2 recheck at440f4382fd6/basecf9: LOCAL READINESS PASS, both concrete findings resolved via actual collector/exporter/persisted-output recheck;162P/300prior+5new hashes verified, controller unchanged. [Resolution](HOOK-ERROR-H1H2-RECHECK.md). Original rejected review/counterexamples remain unchanged. Historical Mac cause UNKNOWN, prior hosted BLOCKED; task WORK/no acceptance/transition.


CSI narrow recheck at4401731b2f8/base156bf910: LOCAL READINESS PASS. Exact2 collector/unit scope, bounded verified-detail forward padding and separate complete candidate preference verified through actual collector/exporter;180P/5new+374prior hashes,other438/View AST/drain/H1H2/oracles unchanged. [Review](HOOK-ERROR-CSI-LOCAL-READINESS.md). Actual Mac cause UNKNOWN, previous hosted BLOCKED; task WORK/no formal acceptance/transition.
