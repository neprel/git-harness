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
- [x] All five generated hook/callback command paths use a simple direct installed invocation, without inline programs or package version/hash/path binding checks; package upgrades at the same entry-point location do not invalidate them.
- [x] Previously supported and newer compatible hook payloads work under the same essential-data/lifecycle contract; optional field changes warn and continue, essential missing data gives a clear operation error.
- [x] Selective config merge, stable command recognition, installed entry points, native trust and original ownership/delivery/history/stdout/lifecycle behavior pass meaningful existing-home controls and required isolated latest-client mock acceptance.
- [x] Documentation explains the new behavior and owner-managed reset; no old-inline migration, new framework or unrelated behavior change is introduced. Independent final acceptance covers exact source and evidence.

## Execution

Developer/1 claimed TASK-052 under task-solve on2026-12-15 after independent requirement PASS and manager verified approved CHANGE-013 revision27436c12bf8f553770f0f3ed2b4f319d150f643a/ordinary grant. Baseline HEAD `27436c12bf8f553770f0f3ed2b4f319d150f643a`; source-only inventory and Native direct-command evidence proposal remain in TASK051 probe. Implement only approved ordinary source/fixture scope; TASK051 error/timeout work stays separate. No Native/CI/build/index/commit/push/publication/owner action.

Developer/1 ordinary implementation and granted fixture-source readiness: canonical440 `3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c`, base/approved CHANGE013 revision27436c12. Exact49 existing paths,16 runtime/9 granted Native fixture sources; no actual Native execution. [Results/requirements/limits](../../../probes/TASK-052-simple-compatible-hooks/ORDINARY-RESULTS.md), source/patch/scope-proof/checks/style/emitted10callbacks and20 safe evidence hashes persisted.949 focused existing-home tests PASS21.42s/XML19.211s;47 Python lint/format/whitespace clean. Five real disposable installed-copy tests execute unchanged generated callbacks before/after version+package-byte update; Codex/Pi essential-data refusal qualified separately from positive controlled parent/handler logic. Hidden Pi render/Claude current-version hook gates removed; private launch files/GUARD/default guarded body and Codex authority checks unchanged by byte/AST proof. Compatible optional hook fields warn without values; essential missing data retains refusal marker. Native exact direct commands remain unmodified; old inline maincounter/11 observer component cases retired under explicit grant, all user-visible functional/marker/exit/history/owner predicates retained, unobserved exits UNKNOWN and completed!=0. Existing distributions preserved but NOT current-runtime-qualified; no build/distribution-run/Native/CI/index/commit/push/pub/owner action. TASK051 error/budget work remains separate. WORK/local readiness only; request manager-routed same-reviewer bounded ordinary-phase review before later gates.

Developer/1 R1/R2 correction readiness under manager grants: canonical440 `fc3dfab8290b4960e3894bb2644e3d4b0e1509d4bd23a78cdc31c3f94a5fa495`, nine changed paths against rejected3bb33d0e,49 against approved base27436c12. R1 validates essential Codex event type before membership; actual emitted malformed controls refuse5 without traceback/state mutation. R2 uses configured-interpreter samefile ownership only in three configuration adapters/common invocation helper; real aliases accepted, unrelated echo/custom-python commands preserved, foreign MCP refused without writes. No runtime interpreter/package gate; Antigravity runtime and9Native fixture files unchanged from rejected freeze. Exact fourR1/fiveR2 reviewer replays PASS; final968 focused tests PASS19.96s/XML19.488s,47 Python lint/format and diff check PASS. [Correction results](../../../probes/TASK-052-simple-compatible-hooks/R1-R2-RESULTS.md), [new exact packet](../../../probes/TASK-052-simple-compatible-hooks/r1r2-evidence-hashes.json). Original20packet/counterexamples and failed intermediate runs retained; LICENSE preserved/index empty. Request manager route SAME reviewer R1/R2 closure and nine-path scope recheck. WORK/local readiness only; no formal transition/acceptance, Native/build/CI/index/commit/push/publication/owner action. TASK051 remains separate.

Developer/1 ONE manager-granted combined full portable run PASS at canonical440 `c9391b2fd83e65841a3962993233c995fc6c0da66cad87b913940ebcfc38d439`; all440 before/after verified. 5779 tests, zeroF/E/skips; default branch coverage/85% gate retained, total90.94%/branch85.74%, XML131.918s. All-tree ruff check/format345 and report_ci --requirements PASS; same-receipt report PASS. [Full results](../../../probes/TASK-052-simple-compatible-hooks/PORTABLE-FULL-RESULTS.md), [receipts/hashes](../../../probes/TASK-052-simple-compatible-hooks/portable-full-evidence-hashes.json). No source fix/repeat or Native/hostedCI/build/version/index/commit/push/publication/owner action. LICENSE/index preserved; WORK/no transition. Manager sequences remaining candidate/Native/hosted/package/final acceptance gates.

Developer/1 manager-granted candidate1.0.4 ready: canonical440 `454b6b655c74e06e0942532ffb82f1dabce468777a8655cb1a56a5703fb85ce7`, exactlythree metadata records differ fromc939, dependencies/all other source unchanged. uv build PASS/actual distribution verifier29checks PASS/focused98P/XML14.905s/init lint+format+diff PASS. Wheel/sdist+both clean installed112 runtime bytes exact;12docs/metadata/licenses/resources/entrypoints verified. Accepted1.0.3 pair preserved separately, all72 prior distfiles unchanged; newpair exact hashes in [candidate results](../../../probes/TASK-052-simple-compatible-hooks/CANDIDATE-RESULTS.md) and [14-file packet](../../../probes/TASK-052-simple-compatible-hooks/candidate-evidence-hashes.json). All440after verified/LICENSE/index preserved. No fullportable repeat/Native/model/hostedCI/commit/index/push/tag/pub/owner action; WORK/no transition. Request same reviewer bounded package/candidate readiness; later hosted/final acceptance gates remain.

Developer/1 authorized source commit `292a634129cea9510084a2effa2290e027b3da59` from27436c12 contains EXACT54 reviewed works paths (05249+closed051two+threeversionrecords), derived independently from baseblobdiff and verified union without changing accepted manifests. Staged54/committed54/all440 commit+worktree hashes verified canonical454b6b65; index empty after. [Commit receipt](../../../probes/TASK-052-simple-compatible-hooks/source-commit.json), [closed index window](../../../probes/TASK-052-simple-compatible-hooks/source-index-window.json), [log](../../../probes/TASK-052-simple-compatible-hooks/source-commit.log). Newpackage894bd8e8/024544fb and all72 historical artifact files preserved; root LICENSE unchanged. No metadata/owner staging, push/CI/tag/pub/Native. Manager sequences metadata commit and single push/hosted gates. WORK/no transition.

Developer/1 manager-granted ONE frozen454b diagnostic Codex composition PASS: isolatedLinuxARM64/latestCodex0.178.0/image runtime112 exact. JUnit1P/XML35.377s/container0; original SHUT_RD oneattempt UNCERTAIN/native with actual independenttwo-pending proof completed, sixmain/twotitle/eightHTTP/0unknown and fiveviewexits0,0,5,0,0; noforced/remainingNativecleanup. [Bounded results](../../../probes/TASK-052-simple-compatible-hooks/codex-diagnostic/RESULTS.md), [10-file safe packet](../../../probes/TASK-052-simple-compatible-hooks/codex-diagnostic/evidence-hashes.json). Existing tests/mocks/isolation/audit unchanged; persistentPRIVATEraw logs unexported. Normalcleanup/containerremoved; all440/index/LICENSE/package preserved. Separatelatestresolution/environment—not currenthosted equivalence, cause/phase or proofpollgenerallybounded. No sourceedit/retry/CIcancel/dispatch/tag/pub/owneraction.

Developer/1 manager-granted ONE ordinary cleanup diagnosis invocation:3 controls PASS (expected hazard reproduced), actual unchanged Claudeordinary/import/Pi held handlers + real OfflineProvider context. On synthetic failure-before-file-release, genericEvent set/actual non-daemonhandlerjoin entered/contextstillwaiting; testownerfinally releases, originalerroridentity and complete thread/connectioncleanup verified. [Proof/minimum3capsule-finally proposal](../../../probes/TASK-052-simple-compatible-hooks/ordinary-barrier-control/RESULTS.md), [6-file packet](../../../probes/TASK-052-simple-compatible-hooks/ordinary-barrier-control/evidence-hashes.json). Source440454b unchanged; no fix/Native/dependency/timeout/workflow/CIcancel/retry/pub/owner action. Currenthostedcase/causeUNKNOWN; proposal awaitsboundedgrant.

Developer/1 bounded fixture-cleanup correction ready for independent review: canonical440 `6928a1d00b2f24cdb73499c2ed6f37e77b214fab620f9a6eb981c9ed004fa5ca`, exact5paths vs454b: three capsule first-finally release lines+two existing regression homes. All other435 files unchanged; product/controllers/genericprovider/deps/timeouts/workflows/package bytes untouched.153focusedP2.46s/XML2.214s/fivefilelintformatdiffPASS; six actualfinally success/error controls prove release before facts/asserts/contextcleanup and originalerroridentity. [Results](../../../probes/TASK-052-simple-compatible-hooks/barrier-cleanup-correction/RESULTS.md), [10-file packet](../../../probes/TASK-052-simple-compatible-hooks/barrier-cleanup-correction/evidence-hashes.json). First149P4F testexpectation run retained; originaldiagnosis/candidatepackets unchanged. Currenthostedcase/causeUNKNOWN/noNativeclaim; no newNative/build/fullsuite/CIcancel/retry/commit/index/push/tag/pub/owneraction. WORK/no transition; manager routes independent correction review.

Developer/1 authorized five-path correction commit `3ec83a308a342a4d6f8fe89abc1205874212fb9e` fromb7b31f80ffaca52b5c183db4b2f0c859700f6f65; staged+committed exact5 reviewed tests, all440commit+worktree hashes verified canonical6928a1d0, index released/empty. [Commit receipt](../../../probes/TASK-052-simple-compatible-hooks/barrier-cleanup-correction/source-commit.json), [closed index window](../../../probes/TASK-052-simple-compatible-hooks/barrier-cleanup-correction/index-window.json). Product/runtime/packages/LICENSE unchanged; no metadata/owner staging/push/Native/build/version/pub. Manager sequences selected safe metadata and replacement hosted CI; oldCIstallcause remainsUNKNOWN.

Developer/1 ONE Agycheckpoint diagnostic at6928/latestLinuxARM64Agy1.5.32 ended INCOMPLETE/diagnostic-ownedSIGINT stop (exit2, no completed test), after concrete read-only predicate proof: seed-primary retained; verifiedStop/nativecompletedreply/idle originalcheckpoint but probeUNKNOWN. runtime.current numeric1 gives current-ID integration disabled/changed; actual fixturestatusredirect appends2tokens, making managedargs4 vsrequired2. No config/runtimepatch performed. [Facts/minimumfixture-only proposal](../../../probes/TASK-052-simple-compatible-hooks/antigravity-diagnostic/RESULTS.md), [safe19filepacket](../../../probes/TASK-052-simple-compatible-hooks/antigravity-diagnostic/evidence-hashes.json). Private raw retained/unexported; container removed/all440/packages/LICENSE/index unchanged. Old1.5.31/replacementphasecause not independently proven. Proposal: leave config-emittedstatuscommand exact/removefixturestderrappend only; no runtimeguardweakening/wrapper/timeout. No edit/retry/CIcancel/dispatch/pub/owneraction.

Developer/1 minimal Agyfixture correction ready: canonical440 `58290b4e2fd612ad618bb545e67c6d7db8da5ff93bdc5eade06f6a98369263d2`, exact2testpaths vs6928; onlyNativecontroller change removesstderrappend+deadsettingsread/rewrite/comment, restbyteexact3ec. Actualfixtureconfigure→realconfigadapter→actualruntimecurrent/probe control preserves generatedsettingsbytes/managedStop/userdelegate and IDLE recognition; oldredirectnegative stillrejected/UNKNOWN, productguardsunchanged.289focusedP11.49s/XML11.292s/twofilelintformatdiffPASS. [Results](../../../probes/TASK-052-simple-compatible-hooks/antigravity-command-correction/RESULTS.md), [7-file packet](../../../probes/TASK-052-simple-compatible-hooks/antigravity-command-correction/evidence-hashes.json). Other438files/packages/LICENSE/index preserved; diagnostic19packetunchanged/rawprivateunexported. NoNative/CIaction/build/fullsuite/commit/push/pub/owneraction. WORK/no transition; request same independent reviewer readiness. Hostedcausality/latestdifference limits retained.

Developer/1 authorized exact-two-test Agy correction commit `85c5afde1d33f1cf63f89958dbff2a5c46c70861` from3ec83a308a342a4d6f8fe89abc1205874212fb9e; staged2/committed2/all440commit+worktree verified canonical58290b4e, indexwindowclosed/empty. [Commit receipt](../../../probes/TASK-052-simple-compatible-hooks/antigravity-command-correction/source-commit.json), [index window](../../../probes/TASK-052-simple-compatible-hooks/antigravity-command-correction/index-window.json). Product/runtime/packages/LICENSE preserved; no task/probe/owner staging/push/Native/build/version/pub. Manager sequences replacement hosted proof; local-versus-hosted cause limits unchanged. WORK/no transition.

Developer/1 FINAL FORMAL SUBMISSION: exact source85c5afde1d33f1cf63f89958dbff2a5c46c70861/canonical44058290b4e2fd612ad618bb545e67c6d7db8da5ff93bdc5eade06f6a98369263d2;57 changed product paths versus approved base27436c12. Required hostedCI49775640083 attempt1 ALL13 jobs PASS,12 original ZIPs/22 complete zeroF/E/skips reports independently verified. Six final-source portable matrices5774Linux/5786Mac, unchanged85% branchgate;29distributionchecks each; bothOS allfiveadapters+sharedcycle12Nativecases PASS. [Final acceptance map/results/limits](../../../probes/TASK-052-simple-compatible-hooks/FINAL-SUBMISSION.md), [final440/commit/package verification](../../../probes/TASK-052-simple-compatible-hooks/final-source-verification.json), [hosted independent assessment](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49775640083/ASSESSMENT.md), [safe final packet](../../../probes/TASK-052-simple-compatible-hooks/final-submission-evidence-hashes.json). AC1–4 worker verification complete and checked; AC5 docs/manualreset/scope evidence complete, final independent whole-task acceptance pending so checkbox stays unchecked. All earlier reviews/findings/grants/failed attempts and exact-source qualifications retained, including separate closedTASK051 and reviewed fixture corrections. Old cancellations are operational; local incomplete diagnostics/private-evidence/client-equivalence limits remain. Native completed is not individual callbackexit0; raw cycle/private diagnostics have no new sanitization/export claim. Product/packages/LICENSE/index verified unchanged after finalsource; no new tests/build/source edits/owner action. Submit soleTASK052 atomically without overwrite to global review inbox; manager routes SAMEreviewer formal whole-task acceptance. No self-review/closure/specapplication/tag/publication; conditional owner release remains manager-sequenced. Initial scope-stage language and earlier readiness restrictions are historical under the later explicit manager grants recorded below.

## Review request

### Post-closure independent release build-only review — 2026-12-16

reviewer/1: BUILD READY at deec1e38/canonical58290. Release49801436932 attempt1: identity/build SUCCESS, publish SKIPPED. Actual identity binds latest exact CI49789661465 attempt1; actual build29 checks PASS. Original ZIP and wheel894bd8e8/sdist024544fb byte-exact accepted pair; both112 runtime/resources and17 sdist auxiliary files source-exact. All440 HEAD/disk,142 prior indexed entries,74 dist files, root LICENSE and empty index preserved. Static publisher/environment policy unchanged. Manual mode does not exercise tag-only owner/PyPI publication guards; publication/install gates remain manager-sequenced. No tests/Native/source/tag/publication by reviewer, no task transition. [Assessment](../../../probes/TASK-052-simple-compatible-hooks/release-build-49801436932/ASSESSMENT.md), [verification](../../../probes/TASK-052-simple-compatible-hooks/release-build-49801436932/verification.json).


### Post-closure independent tag publication review — 2026-12-16

reviewer/1: TAG RELEASE AND ACTUAL PYPI FILE PROVENANCE METADATA PASS. Release49802761543 attempt1, lightweight tagv1.0.4 at exactdeec/canonical58290: identity/build/publish all SUCCESS. Actual tag-release identity binds CI49789661465 attempt1 and executes tag-only guards; read-only current guard snapshots pass existing checker. Build29 checks PASS. Original artifact17003385322 and actual PyPI wheel894bd8e8/sdist024544fb byte-exact accepted/manual pair;112 runtime/resources+17sdist auxiliary source-exact. PyPI publisher/in-toto subject/certificate SAN/tag/commit/run metadata match. No independent cryptographic chain/signature/transparency-proof verification claim.178 prior indexed entries/74dist/LICENSE/index preserved; sole watch92636 terminal0 collected. No reviewer source/test/Native/tag/publication/account action; manager isolated install remains pending. [Assessment](../../../probes/TASK-052-simple-compatible-hooks/release-publish-49802761543/ASSESSMENT.md), [PyPI receipt](../../../probes/TASK-052-simple-compatible-hooks/release-publish-49802761543/pypi-file-provenance-verification.json).


## Review

Reviewer/1 exact release-commit CI **PASS** for49789661465 attempt1 at HEADdeec1e38df799989c770ddeb9c2dd48b64fd691f / canonical58290. All13 jobs SUCCESS,12 original ZIPs/22 complete reports independently byte/hash-verified, zero failures/errors/skips; six portable/build matrices and both Native platforms five adapters+cycle qualify exact source. [Release CI assessment](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49789661465/ASSESSMENT.md), [exact verification](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49789661465/final-independent-verification.json), [stability comparison](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49789661465/same-source-stability-summary.json). Applied exact approved contracts/closed task checks PASS; works/workflows unchanged85c. Two same-source CI runs total26 successful jobs/24 ZIPs/44 reports; Linux Pi lock changes with same version/executable are retained, not whole-environment equality. All275 initial hashes/74 distributions/LICENSE/index preserved; watcher20933 retired/collected. Task remains closed. No reviewer extra tests/Native/source/CI mutation/pub/owner action; release build/tag/PyPI/provenance/install gates remain separate under existing authorization.


Reviewer/1 manager-requested post-closure applied-spec/exact-release-source check PASS at metadata HEADdeec1e38df799989c770ddeb9c2dd48b64fd691f. Works and all workflows are byte-identical to accepted85c5afde/canonical58290. All four applied current contracts equal approved27436c12 content and archived copies; three modified files met base equality and new scenario was absent; CHANGE013 is applied/archived with approval/terminal history preserved. Closed TASK-052 has all5 AC, original points/identities, closed dependency and61 existing valid links. All52 task IDs unique/DAG acyclic with known dependencies; no existing norm artifact needs reconciliation. [Exact metadata/spec/closed-task verification](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49789661465/applied-spec-closed-task-verification.json). This is assigned verification, no new owner approval/spec author edit/state transition. CI49789661465 on exactdeec remains pending; release/build/tag/publication gates are not waived.


Reviewer/1 final formal whole-task **ACCEPT** on2026-12-16 at HEAD `85c5afde1d33f1cf63f89958dbff2a5c46c70861`, canonical440 `58290b4e2fd612ad618bb545e67c6d7db8da5ff93bdc5eade06f6a98369263d2`, approved CHANGE-013 revision27436c12. All five AC met; R1/R2 resolved and historical records preserved. Exact440 commit/disk blobs, approved four contracts,57-path authorized scope union,355 unique evidence hashes and74 current/prior distributions verified. CI49775640083 attempt1:13 successful jobs/12 original ZIPs/22 complete reports,0 failures/errors/skips; both platforms all five Native adapters+cycle (12 tests each), six portable/build matrices and29 distribution checks each qualify exact source. Docs/manual reset and no migration/framework/guard/timeout scope expansion verified; separate closedTASK051 helper change remains explicit. [Final formal acceptance](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/FINAL-FORMAL-ACCEPTANCE.md), [verification](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/formal-final-verification.json), [preservation](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/formal-final-preservation.json). Original functional oracles, individual-hook-exit uncertainty, raw/private/cancelled/local-client/owner-recovery limits retained. No new tests/Native/source/build/CI/pub/owner action. Accept atomically to done/developer with links/points5/identities/history preserved; manager alone closes/applies/releases.


Reviewer/1 **REQUIRED HOSTED READINESS PASS** for CI49775640083 attempt1, exact HEAD85c5afde1d33f1cf63f89958dbff2a5c46c70861 / canonical44058290b4e2fd612ad618bb545e67c6d7db8da5ff93bdc5eade06f6a98369263d2. All13 jobs SUCCESS; twelve original ZIPs/twenty-two complete reports byte/hash-verified, zero failures/errors/skips. Six portable matrices Linux5774/Mac5786, branch85.7217–85.7736% unchangedgate; six actual29-check distribution-verifier receipts. Both OSes complete Codex1/Claude3/OpenCode4/Pi1/Agy2/cycle1 (12 Native tests each), exit0. Agy Linux10canonical/0display-only, Mac8/2; final history/native-Core/loss equality verified. Codex normal-resume/no-inference observations retained. Cycle logs byte/hash-verified, equal warning multisets/no traceback or ANSI, existing trust/bubblewrap notices qualified. [Hosted assessment](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49775640083/ASSESSMENT.md), [exact independent verification](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49775640083/final-independent-verification.json). All440/HEAD/206 initial prior hashes/74 distributions/LICENSE/index verified; both watchers retired/collected after sole transport recovery. Actual functional oracles establish tested behavior; completed never implies individual hook exit0, missing stderr remains limited, old cancelled/private causes are not reconstructed. WORK/hosted readiness only; formal task route and manager closure/change/release sequencing remain. No reviewer extra Native/tests/build/source/CI mutation/publication.


Reviewer/1 reconciled CI49760103073 attempt1 terminal **completed/cancelled** at3ec83a30/canonical6928: eleven jobs success, both Native jobs cancelled operationally. Twelve original ZIPs/twenty reports retained/byte-verified; each OS has nine prior tests PASS (Codex1/Claude3/OpenCode4/Pi1), Antigravity incomplete checkpoint-only/seed-primary, and no cycle report. [Terminal phase/case reconciliation](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49760103073/TERMINAL-CANCELLATION.md), [exact facts and log references](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49760103073/TERMINAL-CANCELLATION.json). All119 initial evidence/package hashes preserved. Watcher58148 ended/collected; both old watchers retired. Repeated last phase is not a particular blocked call, hosted private-settings diagnosis or cause proof; local1.5.32 remains separate. No full Agy/cycle acceptance or callback exit0 inferred. This6928 run excludes58290 correction; newest49775640083 is separate. WORK, no reviewer Native/source/CI mutation/publication.


Reviewer/1 **ANTIGRAVITY FIXTURE COMMAND READINESS PASS** at canonical440 `58290b4e2fd612ad618bb545e67c6d7db8da5ff93bdc5eade06f6a98369263d2`. Exact two test paths; controller removes only six settings-read/redirect-append/rewrite/comment lines, other438 files and product/parser/guards/runtime/dependencies/workflows unchanged. Independently executed actual configure→real config API→real current/probe with established fake owner:1 PASS,108 deselected; generated settings byte-exact, original home/user delegate/managed Stop preserved, IDLE/available recognized; old suffix negative still rejected/UNKNOWN. Worker289P/style verified. Seven correction + nineteen diagnostic + ten prior cleanup + twenty prior reviewer hashes and all74 current/prior archives verified; LICENSE/index/no untracked product files preserved. [Independent readiness](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ANTIGRAVITY-COMMAND-READINESS.md), [verification](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/antigravity-command-verification.json), [focused JUnit](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/antigravity-command-focused.xml). Ordinary control is not Native acceptance; diagnostic remains incomplete/local1.5.32 versus old1.5.31. Missing redirected stderr is not exit0/absence-of-error proof. Current hosted6928 excludes fix; WORK/final gates pending. No reviewer Native/source/CI mutation/publication.


Reviewer/1 reconciled the single authorized Antigravity diagnostic safe packet: nineteen hashes and ten immutable image fixture copies match6928. Local Linux ARM64 latest1.5.32 differs from old hosted1.5.31. Actual validated Stop/idle/original checkpoint/two history-event facts coexist with probe UNKNOWN; numeric-timeout runtime.current reports current-ID integration disabled/changed. Fixture-appended stderr redirect supplies two extra operation tokens (4 versus generated2); immutable source plus unchanged product parser/arity guard support this concrete local unsatisfied signature predicate. In-memory suffix removal changes no settings or guard and is not a completed after-fix Native proof. [Diagnostic reconciliation and limits](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/antigravity-diagnostic-reconciliation.json). Unsupported initial preparation and Budget-object observer error remain historical, not product/Native defects. One Native attempt, zero tests completed, owned SIGINT/container2/removal: diagnostic-stop, not acceptance PASS/FAIL. Private live copies are not transactionally attested. No old/current hosted cause or equivalence, callback exit0, extra Native/test/live observation/source/CI action by reviewer. Fixture-only removal of append is appropriate for separate exact correction review; no product guard weakening is authorized.


Reviewer/1 reconciled the manager-requested old terminal diagnosis against two safe diagnosis hashes, twelve original input hashes and all cited log lines. Both old454b platforms last persisted Antigravity checkpoint-only / seed-primary, after configure/prime/Actor construction; nine preceding tests per OS (Codex1/Claude3/OpenCode4/Pi1) completed0 failures/errors/skips with exit0. Cycle reports absent. All four Antigravity source files are identical across454b/6928, so the valid separate Claude/Pi barrier cleanup correction does not explain this observed old waiting region. [Independent reconciliation and limits](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/terminated-run-reconciliation.json). Last persisted phase is not a particular blocked call/predicate or proof that no intervening exception/cleanup wait occurred; Mac log timestamps are outer capture times. No current49760103073 phase/cause or complete acceptance inferred, no extra execution/download/source/CI action. Targeted worker diagnostic remains separate and must retain its own client/environment limits.


Reviewer/1 reconciled obsolete CI49726614858 attempt1 terminal **completed/cancelled**, exact HEADb7b31f80/canonical454b:11 jobs succeeded, both Native jobs cancelled after manager's operational cancellation request. Retained13 job facts, 12 original ZIPs/20 reports (22 required); ZIP/extracted-byte equality verified. All47 prior blocker hashes preserved. Watcher81716 ended and was collected; original85114 transport failure and recovery remain historical. [Terminal cancellation](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49726614858/TERMINAL-CANCELLATION.md), [exact facts](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49726614858/TERMINAL-CANCELLATION.json). Operational cancellation is not a product failure/cause proof or current-source acceptance. No further old-run diagnostics; old454b excludes6928 fix. Replacement49760103073 is separate; TASK-052 remains WORK.


Reviewer/1 **BOUNDED CLEANUP CORRECTION READINESS PASS** at canonical440 `6928a1d00b2f24cdb73499c2ed6f37e77b214fab620f9a6eb981c9ed004fa5ca`. Exact five paths verified; three capsules add only their existing gate touch as first inner-finally action, other435 source files and all product/runtime/controllers/provider/dependencies/timeouts/workflows unchanged. Independent six actual-finally success/error controls PASS (118 deselected), proving release before facts/assertions/context cleanup and original injected exception identity. Original real-handler ordinary proof inspected/hash-verified without rewriting it. Worker153P and five-file style verified; initial149P4F expectations honestly retained. Ten correction + six original + fourteen candidate + fifteen prior reviewer evidence hashes verified; both archives/72 prior files/LICENSE/index preserved. [Independent readiness](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/BARRIER-CLEANUP-READINESS.md), [verification](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/barrier-cleanup-verification.json), [focused JUnit](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/barrier-cleanup-focused.xml). WORK/correction readiness only; hosted454b excludes fix, current cause UNKNOWN. No Native/source/CI cancellation/retry/publication by reviewer; existing hosted evidence and sole watcher81716 preserved.


Reviewer/1 hosted verification **OPERATIONALLY BLOCKED / INCOMPLETE** at2026-12-16 08:52:10UTC for CI49726614858 attempt1, exact HEADb7b31f80/source canonical454b6b65. Eleven jobs PASS; Linux Native step5 began05:28:51UTC (3h23m19.668s elapsed), Mac Native step5 began06:00:54UTC (2h51m16.668s elapsed). Exact API phase/time evidence gives no last completed Native case or inner progress/cause; earlier duration note's stale Mac preparation label is corrected by this snapshot. Ten original ZIPs/ten reports retained and byte-verified; twelve integrated reports unavailable. One live Linux log API attempt returned404; applicable BrowserAct environment lacks configured browser/session/API key, with no setup/login/import authorized. Separate single local Codex diagnostic safe packet reconciled, with no hosted equivalence/cause inferred. Original watcher ended on HTTP502; verified absent and one SAME-run/attempt watcher81716 remains, with no workflow retry/cancel/dispatch/source action. [Operational blocker and exact phase evidence](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49726614858/OPERATIONAL-BLOCKER.md), [observation](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49726614858/OPERATIONAL-BLOCKER.json), [diagnostic limits](../../../probes/TASK-052-simple-compatible-hooks/hosted-review-49726614858/codex-diagnostic-reconciliation.json). WORK; required hosted gate and final acceptance are pending useful evidence/intervention, not established by time or local substitution.


Reviewer/1 **CANDIDATE LOCAL READINESS PASS** on2026-12-16 at440 `454b6b655c74e06e0942532ffb82f1dabce468777a8655cb1a56a5703fb85ce7`. Exact3version-only records versus5779P combinedc939; remaining437files/dependencies unchanged. All440/patch/14candidate+9portable hashes independently verified;5779JUnit0F/E/skips, total90.9375%/branch85.7390% unchangedgate, full345Ruff/map; candidate98P and29distributionchecks verified. Actual wheel326792B894bd8e8/sdist337782B024544fb both112runtime exact;12sdistdocs+5source/notices andwheelversion/entrypoint/licenses exact. Two clean-install112-byte proofs inspected, not repeated; temporarypathsabsent. All72priorartifacts mapped to originalinventory and verified, accepted1.0.3ca2/f271 preserved. Prior13reviewerfiles unchanged/LICENSE/index preserved. [Candidate review](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/CANDIDATE-READINESS.md), [independent verification](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/candidate-readiness-verification.json). WORK/localonly; no broadrepeat/Native/build/install/CI/source/index/commit/pub/owneraction byreviewer. Manager sequences hosted/finalgates; directnative verdict to manager.


Reviewer/1 R1/R2 RESOLVED — ORDINARY LOCAL READINESS PASS at440 `fc3dfab8290b4960e3894bb2644e3d4b0e1509d4bd23a78cdc31c3f94a5fa495` /baseapproved27436c12. No new concrete finding in exact9-path correction; other431files/union49/runtime16 scope unchanged. All440/patch/25new+20original+10reviewer hashes/968XML0F/E/skips/47style verified; failed967P1F intermediate retained. Independently replayed exact4R1 events:5/fixedstderr/emptystdout/no trace/state; exact5R2 originals now preserved or foreignMCP refusesexistingcode2/no writes. Three real alias/noop controls pass; candidateexecution trapped. Config-only samefile against selected interpreter has no package/version/hash/basename gate. Agy runtime bytes and9Nativefixtures unchanged; structural no-config parser independently never callsfilter. Prior10actualcommands/privateGUARD/argv/authority/functionaloracle and authorized observer-retirement proofs retained; CodexPi negative-proof limits/unknownexits/completed!=0 remain. [Closure/readiness](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/R1-R2-RECHECK.md), [verification](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/r1r2-recheck-verification.json), [independent replays](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/r1r2-independent-replays.json). Prior R1/R2 rejectedrecords immutable at3bb; no duplicateunaffectedsuite. WORK/localonly; oldpackages preserved NOT current-runtime-qualified. No Native/build/CI/source/index/commit/pub/owner action or formaltransition; final via developerrelay.

Reviewer/1 SUPPLEMENTARY ORDINARY REVIEW: CHANGES REQUESTED R1+R2, sameheldfreeze `3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c`. R2(P2) confirmed by five actual private configuration controls: direct matchers ignore executable/argv0, so unrelated /bin/echo commands carrying -I -B -m module text are wrongly owned. Codex/Claude user hooks removed, Claude echo-MCP overwritten, Agy Stop removed and Agy status delegated-original truncated. Violates existing F006R1/R6 selective preservation. [Bounded addendum](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ORDINARY-SELECTIVE-MERGE-ADDENDUM.md), [exact before/after cases](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-selective-merge-counterexamples.json), [combined current verdict](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-review-summary.json). Correct owning-adapter executable recognition and existing-home negatives while preserving legitimate reconfiguration/idempotence/relocation; no runtime package pin/fingerprint/registry/old-inline migration or newframework requested. Prior R1 remains outstanding; prior7reviewer files immutable. All prior positive scope/949receipts/privatehelper/oracle-retirement qualifications retained. No echo/callback/Native execution in these five config controls; WORK/localonly,no source/index/build/CI/pub/owner action. Final for developerrelay must include BOTH findings.

Reviewer/1 ORDINARY LOCAL READINESS CHANGES REQUESTED at exact440 `3bb33d0e3bb6c5dc5980b4db9cff3bf8b94f25f2b93884e60c28f9fcfa5bc40c` /baseapproved27436c12. R1(P2): codex/registration.py377 hashes unvalidated hook_event_name in set membership; actual emitted direct module with [] or{} returns1/uncaughtTypeError/traceback/no refusal marker, versus missing/unknown controls5/fixedrefusal. No files/Native/owner state touched. Require minimal closed type-safe essential-input refusal and existing-home negative regressions, separate correction freeze; no newframework/broad/Native/build gate. [Finding and whole ordinary-scope assessment](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ORDINARY-READINESS.md), [actual command counterexamples](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-negative-counterexamples.json), [exact verification](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/ordinary-local-verification.json). Other49path/16runtime/9fixture scope reviewed: all440/patch/20hashes/949XML0F/E/skips/lint verified, all10actualemissions independently match; GUARD/defaultprivatebody/3privatefiles/8Codexauthority AST unchanged,Claudeonlyversionpredicate removed. Approved inlinecounter retirement accepted: exactly4observer-specific Native assertions/11componentcases removed, all userfunctionaloracles retained, exitsunknown/completed!=0; no oldcounter/newobserver demanded. Codex/Pi installed-upgrade refusal limits honored, olddist unchanged but NOT new-runtime-qualified. No other concrete finding. WORK/localonly; no reviewer product/currentcontract/source/index/Native/build/CI/pub/owner action or task transition; final for developerrelay.

Reviewer/1 REQUIREMENT REVIEW PASS (2026-12-15), independent CHANGE-013 draft-only review against direct owner decisions/base7f34bbe3a577287cc72425e1553ad3b749108b4a. No material findings or unresolved product decision. All5 direct callbacks/no inline or hidden package-fingerprint admission/stable supported contracts/manual reset-no oldinline migration/KISS-SOLID align; actual runtime/session/target/receipt/native trust/stdio/history/internal-format protections remain. Current3contracts equal base, scenario absent at base, Gherkin/feasibility inspected; no source/current/draft edits/tests/Native/CI/pub or task transition. [Requirements verdict](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/REQUIREMENTS-REVIEW.md), [exact hashes/base/diffs](../../../probes/TASK-052-simple-compatible-hooks/reviewer-1/requirements-verification.json). Canonical five-file draft SHA256 `dea34accb9b161bedf7c659af5d79afa3edbad3d60fcb5fb8ccc3d796e18ae59`. Exact reviewed file SHA256:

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


### Manager hosted review request: CI49726614858

Normal main push succeeded; CI49726614858 queued exactHEADb7b31f80ffaca52b5c183db4b2f0c859700f6f65/source292a6341/canonical440454b6b65, candidate1.0.4. Same reviewer/1 owns one standard watch, first material failure and terminal all13-job/22-report artifact reconciliation against approvedCHANGE013/direct hooks. Inspect actual direct-callback evidence with its stated scope, never infer individual exit0 from Native CLOSE completed. Preserve all previous packets/candidate/past release and owner state. No retry/cancel/dispatch/source/index/tag/publication; root sequences corrections if needed. Task052 WORK until actual required Native/integrated proof and final independent acceptance. Conditional release authorization remains effective after gates.


### Historical CI classification: previous1.0.3 metadata commit

Read-only developer inspection of CI49591423860 at7f34bbe3/b571 found only macOS Claude channels case failed: timer start expected0 returned5 worker_start_timeout, worker did not initialize within timeout. Two other Claude cases and other five macOS reports passed. Empty child log/capture supplies no underlying cause; false metadata observations are not authenticated version/hash gate or causal proof. New callback changes do not prove that historical worker timeout fixed. Six preserved original public log/ZIP/Claude-report facts are under probes/TASK-052-simple-compatible-hooks/historical-ci-49591423860. CurrentCI49726614858 at454b must stand on its own actual required Channels/timer and other outcomes. No source fix, timeout/test weakening, retry or extra Native execution is authorized by this old evidence. Preserve exact old/current distinction and disclose relevant remaining limits in final acceptance.


### Manager bounded isolated diagnosis grant while hosted Native is nonterminal

CurrentCI49726614858 has11 successes and prolonged Native jobs without a reported failure. Existing Linux live-log API returned404; optional browser path is unavailable without setup and was not configured. Source inspection confirms busy-barrier exception cleanup already releases before shutdown; no cleanup defect is established. Its independent pending-receipt polling can wait without aggregate bound, but current case/cause remains unknown.

Authorize developer/1 ONE diagnostic execution of the existing configured Codex acceptance composition on latest-client Linux Docker using frozen454b/candidate1.0.4, the established offline/local mocks/isolation/audit recipe and persistent PRIVATE test evidence. This is targeted evidence collection for a material unresolved concern, not a full matrix/pre-release substitute or an elapsed-time failure criterion. Record actual client/source/payload identity; if currentlatest differs from hosted provenance, state that limit. No host Native/real credentials/paid inference or owner profile/session access.

Observe only existing private phase/provider/target/diagnostic files and existing read-only fixture/CLI/API operations (thread/read/list/queue/list as needed); no state-changing thread start/resume/subscription, new wrapper/proxy/persistent observer/service, code instrumentation or extra test iteration. If it completes, retain actual result without inventing hosted equivalence. If it waits, collect concrete private state and stop only the diagnostic processes/container through existing owned test cleanup when evidence is sufficient; report incomplete/diagnostic-stop honestly, not PASS/FAIL by duration. Keep raw private fixture logs unexported and publish only bounded safe facts. Preserve source/index/package and all previous packets. No source edits/retry/CI cancellation/dispatch/version/tag/publication; manager sequences any correction from concrete evidence. Current hosted sole watch continues independently.


### Manager ordinary cleanup diagnosis grant

Developer source inspection found unreleased Claude/Pi mock response barriers on controller exceptions before their normal release; actual hosted failure phase/cause remains unknown. Authorize developer one bounded ordinary controlled reproduction using the existing mock handlers/context helpers (no Native process or paid inference), to prove or refute exception-before-release cleanup behavior. Use existing approved test tooling and isolated owned fixtures; do not leave a diagnostic blocked on its own cleanup. Record concrete source paths, control outcome and safe evidence. No source edits yet, new dependency, timeout policy, workflow, extra Native run, CI cancellation/retry or publication. Return the minimal fixture-only correction proposal if confirmed. Product/package/index remain frozen.


### Manager confirmed mock-barrier cleanup correction grant

Ordinary controlled proof confirmed three existing Claude ordinary/import and Pi mock barriers can leave context shutdown waiting after controller exceptions. Actual current hosted case/cause remains unknown. Authorize developer minimal changes to those three capsules: release their existing response barrier as the first action of the appropriate existing inner finally, before provider assertions/shutdown/join, following the established Codex cleanup pattern. Add meaningful focused controls through existing ClaudeBusy/PiNativeSuite support that exercise actual finally behavior after an injected failure, preserving original exception and successful cleanup. Use existing ordinary tooling; run focused affected checks and style. No product/controller/generic provider changes, dependency, timeout policy, workflow, extra Native, CI cancellation/retry or publication. Preserve original evidence and frozen package bytes; record revised fixture/source identity. Submit correction evidence for independent reviewer verification before further hosted sequencing. This corrects a demonstrated fixture defect, not a claim about the current hosted hang.


### Manager independent cleanup correction review request

Request same reviewer/1 independently review the bounded five-path fixture correction at canonical4406928a1d00b2f24cdb73499c2ed6f37e77b214fab620f9a6eb981c9ed004fa5ca. Inspect original ordinary-barrier-control proof and barrier-cleanup-correction source/patch/results/ten hashes; verify only three capsule first-finally releases and existing ClaudeBusy/PiNativeSuite controls changed, preserving all other435 files and package bytes. Verify actual failure and success cleanup, original exception propagation, release before assertions/context shutdown; independently run necessary focused ordinary controls with existing tooling, no Native. Assess153-pass receipt and retained initial expectation failures honestly. This is correction readiness, not final task/hosted acceptance: running hosted454b does not include fix, current hang cause unknown. No product/dependency/timeout/workflow changes, source edits, CI cancellation/retry/dispatch or publication. Persist exact verdict/findings, then notify manager.


### Manager correction commit and replacement hosted sequencing

Same reviewer independently accepted bounded cleanup correction readiness at6928a1d0, six actual-finally controls PASS and all unchanged435/source/package checks verified. Manager requested cancellation of obsolete CI49726614858 on2026-12-16 after more than three hours without observable inner progress; cancellation is operational, not an inferred product/test failure or proof of root cause. Preserve original run/evidence and terminal cancellation facts.

Authorize developer exclusive index window: verify then stage/commit exactly the five reviewed works test paths in barrier-cleanup-correction/source.json, canonical4406928a1d0. Do not stage owner overlays or task/spec/probe metadata. Preserve runtime/package/dependency/workflow bytes. Recheck staged paths/hashes and record exact commit, then release index and notify manager. No push, Native, new build/version, timeout change, automatic retry or publication. Manager will select safe coordination evidence and push the accepted correction for one normal exact-source hosted CI; reviewer will watch the replacement run once. This replacement validates corrected cleanup; it does not establish why old CI stalled.


### Manager replacement hosted review request

Developer exact-five-test correction committed3ec83a308a342a4d6f8fe89abc1205874212fb9e, index released. Manager verified commit path scope/index and pushed normally to main; no task/probe/owner overlays included in source commit. Existing CI49760103073 queued at that exact commit/canonical4406928a1d0, unchanged candidate1.0.4 runtime/package bytes. Same reviewer/1 owns one standard watch, first material failure and terminal exact-source artifact reconciliation, preserving old49726614858 cancellation/partial evidence separately. Evaluate the actual corrected three cleanup paths and all existing required Native/portable gates without individual hook-exit claims from completed callbacks. No retry/cancel/source edit/dependency/timeout change/publication authorized to peers. Existing source-specific prior ordinary/package acceptance remains scoped; final task acceptance waits for required actual hosted results. Safe coordination evidence remains preserved locally for selected later metadata commit.


### Manager terminated-run evidence diagnosis request

Replacement49760103073 Linux execution has exceeded58 minutes without inner progress attestation; this is not a cause/failure verdict. Original49726614858 is now terminal/cancelled, so its original job logs and partial integrated artifacts can be inspected without live-log restrictions. Authorize developer read-only inspection/download of those existing original public logs and reports to locate last actual case, first exception or concrete wait evidence on both platforms. Prefer reviewer already-preserved terminal12 ZIP/20 report packet; do not duplicate available downloads or alter raw evidence. Persist bounded safe findings with exact case/source/limitations. No source edits, Native, new workflow/instrumentation, timeout change, retry/cancel/dispatch/publication. Corrected cleanup is independently verified but not yet proven to explain original or replacement behavior.


### Manager isolated Antigravity checkpoint diagnosis grant

Original terminated-run evidence identifies both platforms incomplete at Antigravity first checkpoint-only scenario seed-primary; prior nine cases per OS passed. Actual predicate/exception remains unknown and replacement inner phase is not attested. The three cleanup fixes are valid but do not explain old Antigravity wait. Authorize developer ONE diagnostic execution of the existing Antigravity checkpoint-only case, latest client in isolated Linux Docker with established local mock endpoints/offline confinement/audit, frozen6928/candidate1.0.4 and persistent PRIVATE evidence. Record exact client/source/payload and distinguish current latest from hosted identity. No host Native/user profiles/credentials/paid inference. Inspect existing phase/provider/owner/Stop/reply/diagnostic evidence and existing read-only supported operations; no code instrumentation/new process service/subscriber, state-changing external native operation or new wrapper. If waiting, gather concrete state and stop only diagnostic owned processes/container using existing cleanup; report incomplete/diagnostic-stop honestly without elapsed-time verdict. Preserve private raw logs unexported; record bounded safe facts. One attempt/no retry, no source edits/workflow/timeout policy/version/build/CI cancellation/dispatch/publication. Source-only analysis may propose minimal correction after actual evidence.


### Manager Antigravity preparation argument correction

Developer preparation rejected unsupported NATIVE_CLIENT=antigravity before any Native/test attempt. Existing provisioner supports Antigravity via NATIVE_CLIENT=all, as used in hosted recipe. Authorize correcting only that preparation argument to the existing supported all-client image recipe, without installer/source/dependency/workflow modifications. Preserve failed preparation argv/log/exit as a tooling invocation mistake. Then execute only the already-authorized single Antigravity checkpoint diagnostic; attempt remains unused, no repeated Native test granted. Existing isolation/private evidence/owned cleanup and all other grant limits remain.


### Manager Antigravity fixture command correction grant

Authorized isolated diagnostic found concrete local cause: fixture controller.configure appends shell stderr redirection to the generated managed status command, producing four parsed arguments rather than its supported two; runtime current integration is rejected and probe remains UNKNOWN despite verified idle Stop/history. Diagnostic was stopped with owned cleanup, incomplete rather than time-based FAIL. Hosted old/current causal equivalence is unproven; local latest1.5.32 differs old1.5.31. Authorize minimal fixture-only correction removing that appended redirection so the generated status command is used exactly. Add meaningful focused control using existing approved test support to verify actual fixture configuration preserves generated command and its runtime parser recognition. Preserve product runtime guards/Stop/user delegates/oracles; no product changes/wrapper/permissive parser/new dependency/timeouts/workflows. Run affected focused ordinary checks/style, preserve original source/evidence/package bytes, record revised exact source. No Native retry, CI mutation, commit/push/publication yet. Submit to same independent reviewer through manager for readiness review.


### Manager independent Antigravity command correction review request

Route same reviewer/1 bounded readiness review at canonical44058290b4e2fd612ad618bb545e67c6d7db8da5ff93bdc5eade06f6a98369263d2. Exact two existing test paths: Antigravity controller removes six-line appended-redirection/dead-read-rewrite block; existing integration controls exercise actual configure/config API with byte-exact generated settings, actual runtime/probe IDLE and former redirected negative UNKNOWN. Verify all other438 files/package bytes unchanged, seven correction hashes and preserved diagnostic19; inspect289 ordinary PASS/style and independently exercise necessary focused controls. No Native replay/source changes/CI mutation; diagnostic incomplete/local versus hosted identity limits remain. Persist verdict/findings and notify manager. This is readiness, not final task acceptance or hosted success.


### Manager Antigravity accepted correction commit sequencing

Same reviewer accepted bounded readiness58290b4e without findings, independently verifying actual configure/runtime/probe control and all unchanged438 files/package bytes. Authorize developer exclusive index window to stage/commit exactly two reviewed test paths from antigravity-command-correction/source.json; verify all440 commit/worktree hashes, staged paths and release index. Do not stage task/probe/owner overlays. No push/Native/build/version/publication. Manager will operationally cancel obsolete49760103073 (which excludes accepted fix), preserve terminal evidence, and normal-push corrected source for one required exact-source hosted CI. Local concrete fixture blocker does not attest old/current hosted causal equivalence; keep limits. Existing task stays WORK pending required actual hosted proof and final independent acceptance.


### Manager exact Antigravity correction hosted review request

Manager verified exact two-test commit85c5afde1d33f1cf63f89958dbff2a5c46c70861 and empty index, then normal-pushed main. Existing CI49775640083 queued at that exact source/canonical44058290b4e. Same reviewer owns one standard watch, first material failure, terminal13-job/actual artifact reconciliation against approved CHANGE013 and accepted fixture corrections. Preserve earlier cancelled runs and local diagnostic limitations separately. Product/package1.0.4 bytes unchanged; no individual callback exit inference from completed callback events. No peer retry/cancel/source change/Native repeat/publication; manager sequences from concrete results. Task remains WORK; conditional owner release authorization is effective after required successful evidence and independent acceptance.


### Manager final submission sequencing

Required hosted CI49775640083 attempt1/head85c5afde/canonical44058290 passed all13 jobs, verified independently with12 original ZIPs/22 complete reports. Both platforms five adapters and shared cycle passed, no reported failures/errors/skips; prior local/package/requirement readiness remains exact-scoped. Authorize developer to finalize Execution/acceptance evidence and submit complete TASK-052 from work/developer/1 to review/.unassigned via prescribed atomic non-overwrite transition, rebase and verify relative evidence links. Preserve all findings/failed attempts/approvals/private-evidence limitations and old cancelled runs; no source changes or additional tests. Notify manager with exact task path/source/evidence. Manager routes same reviewer for final independent formal verdict. No self-review/closure/spec application/tag/publication by developer.


### Manager final formal independent review request

Route complete TASK-052 to same reviewer/1 at final source85c5afde/canonical44058290b4e. Independently verify all acceptance criteria and approved CHANGE013 exact-content coverage using existing requirement/ordinary/counterexample/correction/package and hosted assessments. Reconcile worker FINAL-SUBMISSION and final source/proofs, CI49775640083 all13 successful jobs and12ZIP22 reports, preserving explicit individual-hook-exit, private-state, cancelled-run and local-client limits. Reuse valid evidence; no redundant tests/Native, source edits or scope expansion. Record final exact-source verdict and findings; on acceptance prescribed review→done/developer atomic transition with link rebasing and notification. On rejection return to original worker, preserving findings. Manager alone closes/applies specs/releases.


### Manager final closure

Manager/1 accepts final independent whole-task verdict at85c5afde/canonical58290 and closes TASK-052 on2026-12-16. All five criteria are checked; TASK-050 dependency is closed. Required CI49775640083 has all13 jobs successful and independently reconciled12ZIP22reports; same reviewer accepted exact source, contract coverage, installed distribution and scoped limitations. No open findings remain. Preserve all failed/cancelled/local diagnostic and individual-callback evidence qualifications. CHANGE013 may now be applied only as exact approved files after base/current conflict checks; release remains subject to exact release-commit CI/build/publication verification. Owner conditional release authorization remains effective.


### Manager release completion

Version1.0.4 published from tagv1.0.4 atdeec1e38df799989c770ddeb9c2dd48b64fd691f after exact CI49789661465(all13PASS) and manual Release49801436932(identity/buildPASS,publishSKIPPED). Actual tag Release49802761543 identity/build/publishPASS; reviewer verified PyPI wheel/sdist byte-equal accepted pair and provenance metadata within documented crypto-verification limits. Manager normal declared-dependency PyPI install passed112 exact runtime-file checks and9 CLI version/help controls, temporary environment removed. Initial manager smoke setup mistakenly omitted declared dependencies; corrected normal install passed, evidence preserved separately. No owner install/config/session/Native change. Owner manually removes old generated integrations and reruns config after upgrading as previously agreed. Release/install evidence retained under this task probe.
