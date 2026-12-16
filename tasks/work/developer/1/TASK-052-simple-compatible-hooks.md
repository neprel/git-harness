---
id: TASK-052
title: Simplify hook invocations for all harnesses and preserve compatible contracts
priority: 1
points: 5
worker: developer/1
reviewer: reviewer/1
change: CHANGE-013
specs: ["git-harness/FEATURE-006#R1", "git-harness/FEATURE-006#R3", "git-harness/FEATURE-006#R6", "git-harness/FEATURE-003#R6", "git-harness/FEATURE-011#R5", "git-harness/FEATURE-011#R7"]
depends_on: ["TASK-050"]
---

# Objective

Implement the explicit owner decisions in CHANGE-013 for all five harnesses:
simple direct callback commands, no package version/hash admission, and backward
compatible supported hook contracts across package/native contract evolution.

## Scope

Follow the proposed complete contracts in CHANGE-013. Current stage is requirement
review/source-impact analysis ONLY; no implementation until manager records
independent requirement verification and grants the bounded source list.
Reuse current CLI/module entry points, common invocation mechanics and adapter
packages. Remove hidden package-bound checks on generated callback paths; keep
unrelated private owned-launch helper validation and actual lifecycle identity.
Native plugin/extension behavior remains in its existing resources. Owner will
manually delete old integrations and run config; do not implement migration or
rewrite owner files. No startup timeout change, new transport/public framework/
process/dependency, release/version change or speculative compatibility registry.
Coordinate with TASK-051 before modifying shared Codex registration/launch/error
files. Preserve its evidence and the released TASK-050 source/evidence.

## Acceptance criteria
- [x] Independently verified owner-approved CHANGE-013 and manager bounded implementation grant are recorded before code edits.
- [ ] All five generated hook/callback command paths use a simple direct installed invocation, without inline programs or package version/hash/path binding checks; package upgrades at the same entry-point location do not invalidate them.
- [ ] Previously supported and newer compatible hook payloads work under the same essential-data/lifecycle contract; optional field changes warn and continue, essential missing data gives a clear operation error.
- [ ] Selective config merge, stable command recognition, installed entry points, native trust and original ownership/delivery/history/stdout/lifecycle behavior pass meaningful existing-home controls and required isolated latest-client mock acceptance.
- [ ] Documentation explains the new behavior and owner-managed reset; no old-inline migration, new framework or unrelated behavior change is introduced. Independent final acceptance covers exact source and evidence.

## Execution

Developer/1 claimed TASK-052 under task-solve on2026-12-15 after independent requirement PASS and manager verified approved CHANGE-013 revision27436c12bf8f553770f0f3ed2b4f319d150f643a/ordinary grant. Baseline HEAD `27436c12bf8f553770f0f3ed2b4f319d150f643a`; source-only inventory and Native direct-command evidence proposal remain in TASK051 probe. Implement only approved ordinary source/fixture scope; TASK051 error/timeout work stays separate. No Native/CI/build/index/commit/push/publication/owner action.

Developer/1 ordinary implementation and granted fixture-source readiness: canonical440 `3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c`, base/approved CHANGE013 revision27436c12. Exact49 existing paths,16 runtime/9 granted Native fixture sources; no actual Native execution. [Results/requirements/limits](../../../../probes/TASK-052-simple-compatible-hooks/ORDINARY-RESULTS.md), source/patch/scope-proof/checks/style/emitted10callbacks and20 safe evidence hashes persisted.949 focused existing-home tests PASS21.42s/XML19.211s;47 Python lint/format/whitespace clean. Five real disposable installed-copy tests execute unchanged generated callbacks before/after version+package-byte update; Codex/Pi essential-data refusal qualified separately from positive controlled parent/handler logic. Hidden Pi render/Claude current-version hook gates removed; private launch files/GUARD/default guarded body and Codex authority checks unchanged by byte/AST proof. Compatible optional hook fields warn without values; essential missing data retains refusal marker. Native exact direct commands remain unmodified; old inline maincounter/11 observer component cases retired under explicit grant, all user-visible functional/marker/exit/history/owner predicates retained, unobserved exits UNKNOWN and completed!=0. Existing distributions preserved but NOT current-runtime-qualified; no build/distribution-run/Native/CI/index/commit/push/pub/owner action. TASK051 error/budget work remains separate. WORK/local readiness only; request manager-routed same-reviewer bounded ordinary-phase review before later gates.

Developer/1 R1/R2 correction readiness under manager grants: canonical440 `fc3dfab8290b4960e3894bb2644e3d4b0e1509d4bd23a78cdc31c3f94a5fa495`, nine changed paths against rejected3bb33d0e,49 against approved base27436c12. R1 validates essential Codex event type before membership; actual emitted malformed controls refuse5 without traceback/state mutation. R2 uses configured-interpreter samefile ownership only in three configuration adapters/common invocation helper; real aliases accepted, unrelated echo/custom-python commands preserved, foreign MCP refused without writes. No runtime interpreter/package gate; Antigravity runtime and9Native fixture files unchanged from rejected freeze. Exact fourR1/fiveR2 reviewer replays PASS; final968 focused tests PASS19.96s/XML19.488s,47 Python lint/format and diff check PASS. [Correction results](../../../../probes/TASK-052-simple-compatible-hooks/R1-R2-RESULTS.md), [new exact packet](../../../../probes/TASK-052-simple-compatible-hooks/r1r2-evidence-hashes.json). Original20packet/counterexamples and failed intermediate runs retained; LICENSE preserved/index empty. Request manager route SAME reviewer R1/R2 closure and nine-path scope recheck. WORK/local readiness only; no formal transition/acceptance, Native/build/CI/index/commit/push/publication/owner action. TASK051 remains separate.

Developer/1 ONE manager-granted combined full portable run PASS at canonical440 `c9391b2fd83e65841a3962993233c995fc6c0da66cad87b913940ebcfc38d439`; all440 before/after verified. 5779 tests, zeroF/E/skips; default branch coverage/85% gate retained, total90.94%/branch85.74%, XML131.918s. All-tree ruff check/format345 and report_ci --requirements PASS; same-receipt report PASS. [Full results](../../../../probes/TASK-052-simple-compatible-hooks/PORTABLE-FULL-RESULTS.md), [receipts/hashes](../../../../probes/TASK-052-simple-compatible-hooks/portable-full-evidence-hashes.json). No source fix/repeat or Native/hostedCI/build/version/index/commit/push/publication/owner action. LICENSE/index preserved; WORK/no transition. Manager sequences remaining candidate/Native/hosted/package/final acceptance gates.

Developer/1 manager-granted candidate1.0.4 ready: canonical440 `454b6b655c74e06e0942532ffb82f1dabce468777a8655cb1a56a5703fb85ce7`, exactlythree metadata records differ fromc939, dependencies/all other source unchanged. uv build PASS/actual distribution verifier29checks PASS/focused98P/XML14.905s/init lint+format+diff PASS. Wheel/sdist+both clean installed112 runtime bytes exact;12docs/metadata/licenses/resources/entrypoints verified. Accepted1.0.3 pair preserved separately, all72 prior distfiles unchanged; newpair exact hashes in [candidate results](../../../../probes/TASK-052-simple-compatible-hooks/CANDIDATE-RESULTS.md) and [14-file packet](../../../../probes/TASK-052-simple-compatible-hooks/candidate-evidence-hashes.json). All440after verified/LICENSE/index preserved. No fullportable repeat/Native/model/hostedCI/commit/index/push/tag/pub/owner action; WORK/no transition. Request same reviewer bounded package/candidate readiness; later hosted/final acceptance gates remain.

Developer/1 authorized source commit `292a634129cea9510084a2effa2290e027b3da59` from27436c12 contains EXACT54 reviewed works paths (05249+closed051two+threeversionrecords), derived independently from baseblobdiff and verified union without changing accepted manifests. Staged54/committed54/all440 commit+worktree hashes verified canonical454b6b65; index empty after. [Commit receipt](../../../../probes/TASK-052-simple-compatible-hooks/source-commit.json), [closed index window](../../../../probes/TASK-052-simple-compatible-hooks/source-index-window.json), [log](../../../../probes/TASK-052-simple-compatible-hooks/source-commit.log). Newpackage894bd8e8/024544fb and all72 historical artifact files preserved; root LICENSE unchanged. No metadata/owner staging, push/CI/tag/pub/Native. Manager sequences metadata commit and single push/hosted gates. WORK/no transition.

## Review request

## Review

Reviewer/1 **CANDIDATE LOCAL READINESS PASS** on2026-12-16 at440 `454b6b655c74e06e0942532ffb82f1dabce468777a8655cb1a56a5703fb85ce7`. Exact3version-only records versus5779P combinedc939; remaining437files/dependencies unchanged. All440/patch/14candidate+9portable hashes independently verified;5779JUnit0F/E/skips, total90.9375%/branch85.7390% unchangedgate, full345Ruff/map; candidate98P and29distributionchecks verified. Actual wheel326792B894bd8e8/sdist337782B024544fb both112runtime exact;12sdistdocs+5source/notices andwheelversion/entrypoint/licenses exact. Two clean-install112-byte proofs inspected, not repeated; temporarypathsabsent. All72priorartifacts mapped to originalinventory and verified, accepted1.0.3ca2/f271 preserved. Prior13reviewerfiles unchanged/LICENSE/index preserved. [Candidate review](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/CANDIDATE-READINESS.md), [independent verification](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/candidate-readiness-verification.json). WORK/localonly; no broadrepeat/Native/build/install/CI/source/index/commit/pub/owneraction byreviewer. Manager sequences hosted/finalgates; directnative verdict to manager.


Reviewer/1 R1/R2 RESOLVED — ORDINARY LOCAL READINESS PASS at440 `fc3dfab8290b4960e3894bb2644e3d4b0e1509d4bd23a78cdc31c3f94a5fa495` /baseapproved27436c12. No new concrete finding in exact9-path correction; other431files/union49/runtime16 scope unchanged. All440/patch/25new+20original+10reviewer hashes/968XML0F/E/skips/47style verified; failed967P1F intermediate retained. Independently replayed exact4R1 events:5/fixedstderr/emptystdout/no trace/state; exact5R2 originals now preserved or foreignMCP refusesexistingcode2/no writes. Three real alias/noop controls pass; candidateexecution trapped. Config-only samefile against selected interpreter has no package/version/hash/basename gate. Agy runtime bytes and9Nativefixtures unchanged; structural no-config parser independently never callsfilter. Prior10actualcommands/privateGUARD/argv/authority/functionaloracle and authorized observer-retirement proofs retained; CodexPi negative-proof limits/unknownexits/completed!=0 remain. [Closure/readiness](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/R1-R2-RECHECK.md), [verification](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/r1r2-recheck-verification.json), [independent replays](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/r1r2-independent-replays.json). Prior R1/R2 rejectedrecords immutable at3bb; no duplicateunaffectedsuite. WORK/localonly; oldpackages preserved NOT current-runtime-qualified. No Native/build/CI/source/index/commit/pub/owner action or formaltransition; final via developerrelay.

Reviewer/1 SUPPLEMENTARY ORDINARY REVIEW: CHANGES REQUESTED R1+R2, sameheldfreeze `3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c`. R2(P2) confirmed by five actual private configuration controls: direct matchers ignore executable/argv0, so unrelated /bin/echo commands carrying -I -B -m module text are wrongly owned. Codex/Claude user hooks removed, Claude echo-MCP overwritten, Agy Stop removed and Agy status delegated-original truncated. Violates existing F006R1/R6 selective preservation. [Bounded addendum](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ORDINARY-SELECTIVE-MERGE-ADDENDUM.md), [exact before/after cases](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-selective-merge-counterexamples.json), [combined current verdict](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-review-summary.json). Correct owning-adapter executable recognition and existing-home negatives while preserving legitimate reconfiguration/idempotence/relocation; no runtime package pin/fingerprint/registry/old-inline migration or newframework requested. Prior R1 remains outstanding; prior7reviewer files immutable. All prior positive scope/949receipts/privatehelper/oracle-retirement qualifications retained. No echo/callback/Native execution in these five config controls; WORK/localonly,no source/index/build/CI/pub/owner action. Final for developerrelay must include BOTH findings.

Reviewer/1 ORDINARY LOCAL READINESS CHANGES REQUESTED at exact440 `3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c` /baseapproved27436c12. R1(P2): codex/registration.py377 hashes unvalidated hook_event_name in set membership; actual emitted direct module with [] or{} returns1/uncaughtTypeError/traceback/no refusal marker, versus missing/unknown controls5/fixedrefusal. No files/Native/owner state touched. Require minimal closed type-safe essential-input refusal and existing-home negative regressions, separate correction freeze; no newframework/broad/Native/build gate. [Finding and whole ordinary-scope assessment](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ORDINARY-READINESS.md), [actual command counterexamples](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-negative-counterexamples.json), [exact verification](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-local-verification.json). Other49path/16runtime/9fixture scope reviewed: all440/patch/20hashes/949XML0F/E/skips/lint verified, all10actualemissions independently match; GUARD/defaultprivatebody/3privatefiles/8Codexauthority AST unchanged,Claudeonlyversionpredicate removed. Approved inlinecounter retirement accepted: exactly4observer-specific Native assertions/11componentcases removed, all userfunctionaloracles retained, exitsunknown/completed!=0; no oldcounter/newobserver demanded. Codex/Pi installed-upgrade refusal limits honored, olddist unchanged but NOT new-runtime-qualified. No other concrete finding. WORK/localonly; no reviewer product/currentcontract/source/index/Native/build/CI/pub/owner action or task transition; final for developerrelay.

Reviewer/1 REQUIREMENT REVIEW PASS (2026-12-15), independent CHANGE-013 draft-only review against direct owner decisions/base7f34bbe3a577287cc72425e1553ad3b749108b4a. No material findings or unresolved product decision. All5 direct callbacks/no inline or hidden package-fingerprint admission/stable supported contracts/manual reset-no oldinline migration/KISS-SOLID align; actual runtime/session/target/receipt/native trust/stdio/history/internal-format protections remain. Current3contracts equal base, scenario absent at base, Gherkin/feasibility inspected; no source/current/draft edits/tests/Native/CI/pub or task transition. [Requirements verdict](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/REQUIREMENTS-REVIEW.md), [exact hashes/base/diffs](../../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/requirements-verification.json). Canonical five-file draft SHA256 `dea34accb9b161bedf7c659af5d79afa3edbad3d60fcb5fb8ccc3d796e18ae59`. Exact reviewed file SHA256:

- CHANGE.md: `8a43984a6962574bd9ab83569b9e2038ed8d185c71b3a59cafcd2ae2b1866a1b`.
- git-harness/FEATURE-003.md: `2d3019315e94f63e3a5d8c419bb9d6d64d16c6bdd53ce424ca475ea3ddaad9a9`.
- git-harness/FEATURE-006.md: `8937098b751e637501839bd7f1d65a133d3f6722471fdebf73508bcc1bb4055b`.
- git-harness/FEATURE-011.md: `4164c2e1ecf4521dbd3e2440033577c7227c327b5510d0a983f55afc87dc3ff7`.
- git-harness/scenarios/FEATURE-006-compatible-hooks.feature: `99a798066d53a15b035938afe03e96cd144ebf37e51dfa333fc49e952c23b04e`.

PASS applies only to these bytes. Manager records accepted/approved revision and bounded implementation source grant; no repeated owner confirmation or implementation authorization is supplied by reviewer. TASK052 stays in its current queue, points5/AC boxes unchanged; AC1 also needs the future manager grant. Private helper scope exclusion never exempts a hidden check reached from the hook path. Existing developer relay carries actionable final.

## Decisions

Manager allocated TASK-052 for the owner's explicit all-harness decisions; five
points initially. TASK-051 remains separate bounded startup diagnosis. The owner
will manually remove old hooks before using the new release. No code/migration
for old inline-script compatibility is required. Keep KISS/SOLID by reusing the
existing interfaces; no method/process/principle duplication in role files.


### Manager requirement review request

Reviewer/1 independently verify CHANGE-013 complete three-file replacements and
Gherkin examples against the owner's explicit decisions/clarifications. Check all
five command/plugin callback paths, removal of hidden package-bound hook gates,
stable supported contracts, manual reset/no migration and preserved functional
lifecycle behavior. Current approval is owner-direct decisions; report any draft
material expansion or ambiguity before implementation, not speculative extras.
Review only; do not edit proposed/current contracts or product source. Persist
concise findings/verdict in this task Review with exact draft hashes. No Native,
CI or release. Manager will record accepted revision and bounded source grant.


### Manager approved revision and ordinary implementation grant

Approved CHANGE-013 revision: 27436c12bf8f553770f0f3ed2b4f319d150f643a. Manager verified all5 reviewed draft hashes
and independent REQUIREMENT REVIEW PASS/no findings. Owner directly authorized
the stated all-harness/simple-hook/compatibility/manual-reset semantics.

Developer/1 may now claim this task and implement ordinary phase in15 existing
runtime paths from TASK051 ALL-HARNESS-HOOK-IMPACT.md: invocation.py and
commands/config.py; Codex configuration/registration; Claude configuration/hooks/
channel_server/managed; OpenCode configuration/registration; Pi configuration/
registration/launch/native; Antigravity configuration. Changes in managed/launch/
native are limited to callback-reachable package gates. Preserve unrelated
private-helper GUARD/argv and actual owner/session/executable validation. Use
small direct module-entry glue and existing interfaces. No new public dispatcher,
framework/process/dependency/migration/worker-GC or startup-timeout change.

Necessary existing unit/integration callback/configuration/invocation/ownership
homes, scripts/verify_distribution.py and works/docs/configuration.md/cli.md may
be updated coherently. Replace obsolete pin expectations with meaningful package
upgrade/contract controls, not blanket test deletion. Focused tests/lint and exact
source freeze precede review. Native fixture adaptation requires a concrete
minimum proposal before edits and must execute config's actual direct command,
not restore inline observer code; no unproved exit0 from CLOSE completed.
No Native/model/CI/build/index/commit/push/release or owner-state action yet.
TASK051's error explanation/timeout work stays separate and ungranted.


### Manager bounded Native fixture source adaptation grant

Reviewed NATIVE-DIRECT-CALLBACK-EVIDENCE.md: authorize source adaptation only,
not Native execution. Existing Codex capsule/controller may remove inline
main-counter injection and its specific receipt assertions/labels so the exact
config-emitted direct command runs unchanged. Keep actual first mocked turn,
three hook-error marker checks, five view exits and all user-visible config,
registration/owner, delivery/queue, history/import/resume and cleanup predicates.
Unobserved individual callback exits remain unknown; Native CLOSE completed is
not exit0. Ordinary real installed-entry controls separately prove their own
statuses/contracts, not Native child receipts. Preserve historical proof scope.

Also permit only configured-invocation call-site substitutions in these existing
Native fixtures: cycle_profiles.py, cycle_controller.py, pi/capsule.py,
claude/channel_capsule.py, claude/import_capsule.py and claude/capsule.py. Core
private owned-launch invocation stays guarded; no change to these fixtures'
functional assertions, mock providers, quotas, isolation or timing controls.
Existing affected progress/fixture unit controls are already within the ordinary
grant. No exporter/public schema/logging/tracing expansion, subscriber, proxy,
wrapper, process or compatibility registry. No Native/model/CI/build/release yet.
Source freeze must clearly distinguish these changed instrumentation mechanics
from actual user-behavior acceptance and avoid invented native callback receipts.


### Manager source-list correction: Antigravity signature consumer

Approve the concrete ANTIGRAVITY-SIGNATURE-IMPACT.md finding: add only existing
harnesses/antigravity/runtime.py to the ordinary source grant. Its effective
status command recognition must accept the new direct callback signature using
the same owning-adapter command parsing/recognition as configuration, without
requiring the obsolete inline marker. Preserve enabled/settings, actual native
process/SID/owner/view and all other runtime checks. No marker-as-comment trick,
old-inline migration, package version/hash fallback or new registry/framework.
Existing related Antigravity ordinary negative/positive controls remain within
the granted test scope. This closes an overlooked affected consumer of the
approved behavior, not a new requirement. No Native execution/release granted.


### Manager fixture source-list correction: Claude hook-child sampler

Approve only existing tests/native/claude/channel_controller.py for the concrete
CLAUDE-NATIVE-SAMPLE-IMPACT.md consumer. Match the real new direct Claude hook
argv instead of an inline comment; keep the same read-only sampler, exact child
PID/birth/parent/time observations and all functional assertions/thresholds.
No wrapper/new observer/process, timing change or extra trace. Corresponding
existing ordinary fixture controls may use the same new argv shape. No Native
execution/CI/build/publication or unrelated file change is authorized.


### Manager ordinary implementation readiness review request

Route reviewer/1 exact freeze3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c/base27436c12 against approvedCHANGE013. Review ORDINARY-RESULTS/source/patch/proof/checks/style/emitted/twenty evidence hashes, exact49 paths/16runtime/9 Native fixture source changes and949 focused controls. Inspect all10 emitted callback invocations/actual installed module entries, same-location update controls and explicit Codex/Pi negative-input proof limits; no upgrade proof overclaim. Check Pi/Claude hidden gate removal, unchanged unrelated private helper GUARD/argv and actual lifecycle identity/stdio/receipts. Verify exact configured direct commands run in planned Native fixtures, intentional retirement only of inline-counter mechanics/eleven associated component cases; original user functional oracles remain, unknown individual Native exits not fabricated. No migration/framework/new processes/dependencies/public dispatcher or timeout/GC/Task051 error changes. Existing1.0.3 artifacts remain historical/unqualified for changed runtime. Review source/tests/docs and evidence independently; no Native/build/CI/source/index/publication action. Task WORK/local readiness only; persist findings/verdict in existing probe/task for developer relay.


### Manager pending correction grant: malformed essential Codex event type

Reviewer found list/object hook_event_name reaches set membership and escapes as
TypeError/traceback1 from the actual direct entry instead of controlled refusal5.
This is an essential-data error-handling defect under the approved contract.
Keep current3bb33d0e freeze while the independent review completes; do not modify
its source mid-review. Once that review has finished/persisted its verdict,
developer/1 may fix only Codex registration event-type handling before set
membership and add meaningful malformed-type regressions in existing actual
emitted-entry/Codex registration test homes. No package guard or schema framework.
Retain normal supported events, optional-field tolerance, original statuses and
no state mutation on malformed input. Broader review findings require separate
bounded sequencing; no Native/CI/build/source commit/publication granted.


### Manager correction grant: ordinary review R1/R2

Independent review completed CHANGES REQUESTED at3bb33d0e. R1's conditional
minimal Codex event-type correction is now active. Authorize R2 only in existing
Codex/Claude/Antigravity configuration ownership recognizers and necessary
existing config/invocation regression homes: distinguish the actual configured
executable/entry command from unrelated user commands with coincident module
arguments. Reuse the existing invocation context and normal quoting, preserving
unrelated hooks/MCP/status delegation and repeated config. Do not add a runtime
package-origin/version/hash check, fallback registry or old-inline migration.

Add meaningful actual merge regressions for the five demonstrated reviewer
counterexamples and preserve copied-install upgrade/contract controls. Keep all
original rejected freeze/evidence/counterexamples immutable; record new correction
packet and exact source, focused controls/lint. Return to same reviewer for R1/R2
closure and changed-scope recheck. No Native/build/CI/index/commit/publication or
owner-state action; no blanket source expansion or old test oracle weakening.


### Manager R2 implementation detail: configuration ownership only

Approve the small shared samefile predicate in existing invocation.py for
Codex/Claude/Antigravity configuration ownership matching, in addition to the
three granted configuration files and existing controls. Compare a candidate
with the configured interpreter, allow real aliases, never execute candidates
or check package version/origin/hash. Add the explicit string check before
shlex parsing so malformed user values cannot cause stdin reads.

The proposal's additional requirement that Antigravity runtime parser compare
against today's interpreter without ConfigureRequest is NOT granted: that would
add a new interpreter-installation admission dependency, beyond the concrete
selective-merge defect. Keep runtime's new structural callback parser and existing
captured native process/session/view checks; apply the executable-ownership
predicate only where config has the actual selected invocation. A tiny private
argument/helper separation is enough; no new provenance field, callback gate,
registry, wrapper or compatibility mechanism. Include alias, foreign executable,
missing/unverified candidate and the five actual reviewer merge controls while
preserving the same-location update and runtime contracts. Return exact R1/R2
correction freeze for same reviewer; no Native/build/CI/publication.


### Manager R1/R2 correction readiness review request

Route same reviewer/1 closure of R1/R2 and exact nine-path delta at freeze
fc3dfab8290b4960e3894bb2644e3d4b0e1509d4bd23a78cdc31c3f94a5fa495.
Review R1-R2-RESULTS.md/r1r2 source/proof/checks/25-file evidence packet and968
focused controls, original four malformed-event/five selective-merge replays.
Verify config-only samefile ownership against selected interpreter, real aliases,
foreign hook/status preservation/MCP no-write refusal and no runtime current-
interpreter gate. Antigravity runtime and nine Native fixtures must remain
unchanged versus3bb; all approved callback/upgrade/functional scope remains.
Preserve original rejected20-file packet and failed intermediate evidence. No
Native/build/CI/source/index/commit/publication; task WORK/local readiness only.
Persist exact findings/verdict in task/probe and finish for existing developer relay.


### Owner conditional release authorization

Owner explicitly instructed: release the version once the improvement is ready
and verified. This authorizes the next unused1.0.x patch through the existing
release workflow after approved CHANGE013 implementation, independent final
acceptance, required portable/latest-native Linux/macOS mock gates and exact
package/build verification. No repeat owner publication confirmation is needed.
Manager coordinates version selection, exact reviewed source/tag, normal Trusted
Publishing, actual PyPI byte/provenance and isolated install verification. No
account/workflow/new transport changes or owner-local tool/config/session edits.
The owner will manually remove the old generated hooks and reconfigure after
release. Current verification holds remain; this is not permission to bypass
findings, invent readiness or publish an unqualified snapshot.


### Manager combined verification sequencing

Same reviewer resolved R1/R2 and accepted ordinaryfc3d scope. Hold its49 files
unchanged while developer implements Task051's separate two-file error-message
correction and obtains independent review. Then one standard full portable suite
will verify the combined candidate before Native/package/release sequencing.
Old private-helper byte-equality proof remains historical; Task051 may change
only post-cleanup failure explanation, not private GUARD/argv/ownership/lifecycle.
No extra broad run before that bounded correction; no timeout change authorized.


### Manager combined full portable verification grant

Task051 formally accepted/manager-closed; manager verified all440 combinedc939 source hashes. Authorize developer/1 ONE standard full portable run with current configured branch coverage and JUnit/coverage reports using the existing CI command, plus full-tree existing ruff check/format and report_ci.py --requirements. Run from works with existing uv locked tooling; default excludes Native and uses ordinary isolated test fixtures. Preserve exact source/freeze and previous packets, capture commands/results/first failure. No source fix/repeat after failure without concrete bounded sequencing; no coverage relaxation/timeout changes, Native/model/owner clients/CI/build/version/source commit/index/push/publication yet. On pass report exact combined source and evidence for manager sequencing of candidate metadata and required hosted checks.


### Manager candidate metadata and distribution qualification grant

One combined standard portable run passed5779 tests atc939, unchanged coverage
gate plus full-tree style/map; manager verified all9 receipt hashes. Fresh PyPI
project JSON reports latest1.0.3 and no1.0.4 release. Owner authorized publication
once ready/verified. Select next unused candidate1.0.4.

Authorize only version metadata in works/pyproject.toml, the local-project uv.lock
record and src/git_harness/__init__.py; preserve all dependency resolutions and
other source bytes. Preserve current accepted1.0.3 wheel/sdist in a distinct
prior-artifact directory without overwriting other retained pairs; only new1.0.4
pair should remain in verifier input root. Build via existing uv tooling and run
existing verify_distribution.py checks, exact installed/runtime/resources/docs/
entrypoint comparisons and focused existing invocation/config metadata controls.
Do not repeat full portable suite for only these version records; actual hosted
portable/Native gates still follow before release. Record exact new source,
changed paths, artifact bytes/hashes, all checks and old-pair preservation for
same reviewer package/candidate readiness. No Native/model/CI/index/source commit/
push/tag/publication or owner-local install/config/session change yet. Report
build/check failure before fixes/repeats; no dependency update/new tooling.


### Manager candidate/package readiness review request

Route same reviewer/1 bounded candidate1.0.4 review at canonical440454b6b655c74e06e0942532ffb82f1dabce468777a8655cb1a56a5703fb85ce7: only three version records differ from reviewed/testedc939, dependency resolutions and runtime behavior otherwise unchanged. Review CANDIDATE-RESULTS/source/patch/proofs/checks/fourteen hashes,29 distribution checks/98 focused metadata controls, both archive/clean-install112-runtime comparisons and docs/resources/entrypoint evidence. Fresh wheel326792B894bd8e8 and sdist337782B024544fb; accepted1.0.3 and all72 prior artifact files preserved. Reconcile the already-run5779 portable receipt atc939 and its deliberate version-only qualification limit; no repeat broad suite or Native. Existing requirement/ordinary R1/R2/Task051 independent verdicts remain scoped to their bytes. Task WORK/candidate readiness only; no source/index/commit/Native/CI/tag/publication action. Persist exact verdict/findings; manager will sequence code commit and hosted verification after PASS.


### Manager combined source commit window

Same reviewer candidate1.0.4 PASS454b6b65 received; manager verified all440 current source hashes/index empty. Authorize developer/1 stage/commit exactly the reviewed54 combined works paths in candidate-source.json: Task05249 + independently accepted/closed Task051 two +three version records, no other source. Recheck staged paths/blob hashes, preserve dependency resolutions/package bytes and owner overlays; persist exact source commit receipt/release index window. No task/spec/probe/owner metadata staging, push/CI/tag/publication or extra Native execution. Manager then commits selected methodology/task/evidence metadata and pushes once for existing hosted CI. Those required gates include isolated latest Native Linux Docker/macOS mock tests; no local Native rerun is needed first. Current contracts remain governed by approved activeCHANGE013 until application preconditions.


### Manager hosted integration sequencing

Reviewed combined candidate1.0.4 source committed292a6341, exact54 works paths and canonical440454b6b65; index released/clean product. Manager records only approved-change/task/probe metadata then normal main push triggers existing13-job CI. Same reviewer will own one standard watch, first-material-failure relay and terminal exact-source/artifact assessment. This is the required actual latest-harness Linux Docker/macOS mock verification; no extra local Native preflight, new workflow or duplicated dispatch. No paid inference/owner-client work, automatic retries, source weakening, tag/publication before final accepted gates. Task051 remains closed; Task052 WORK until Native/integrated evidence and independent final acceptance. CHANGE013 stays approved active until application preconditions are met.
