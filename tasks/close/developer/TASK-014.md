---
id: TASK-014
title: Implement Pi adapter
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-010", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "CHANGE-009"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010"]
---

# Implement Pi adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-014/`.

Implement Pi extension, socket protocol, resume and native history adapters.

## Acceptance criteria

- [x] Session lifecycle and reload tested.
- [x] Socket permissions, owner validation and follow-up semantics tested.
- [x] Native session import/resume verified.
- [x] Nested extension discovery documented.

- [x] Implement all common Harness methods in works/src/git_harness/harnesses/pi/adapter.py; keep extension.ts and native history conversion in that package.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [x] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Execution

FINAL SUBMISSION: productabb68c5 +testonly2f06831/8bc2c51.2654Mac+2654offline
LinuxARM installedwheel pass/9nativeexcluded, truebranches85.2900232/85.4060325;
29dist/84cleanwheel/91exactfiles/Ruff229;59sourcefocused+34promotedportable+
1nativecollection pass. Trace probes/TASK-014/final-promotion-verification.md.
Initialstale-warning/emptycaps-test failures preserved; no runtime/artifactchange
from testcorrections. Allqualifiedcriteria implemented/verified; current-runtime
nativeport source/fake/collectionchecked, no newnative/model solelypromotion.
Move TASK014 to tasks/review/reviewer/1/ for originalreviewer whole-task decision.
7LinuxARM0.80.6caps inclalwaysUNCERTAIN SEND/no retryfallback/falseack; docsbounded;
no terminal/activationownershipclaim, routes/release018open. No selfapproval.

Finalsource narrowpromotion implemented per manager/reviewer:7caps/tested0.80.6
LinuxARM, SENDalwaysUNCERTAIN5/no retryfallback/falseack, docsqualified. Reusable
CURRENT-runtime tests/native/test_pi.py+pi/{capsule,controller}, no archivedproduct/
passingreport execution/newframework; tests/native acceptancecases added/routes
stillabsent.59focused/sourcefake+34promotedportable pass;1native collectedonly.
Trace probes/TASK-014/final-promotion-source-change.md. Finalfull/packagecohort
nextonce; no newnative/model executed. Submission originalreviewer afterchecks.

ONE reconcile-b-native-result PASSED: actual SAMEB resume/currentSDK ->Core
canonicalA4+exact2/sourceB/revision2; second syncnoop, normalquit0/reaped/noForce/
ownerended/socketgone/fullcursor2278/postquitCore noop. NativeB2278/A1839 unchanged;
0HTTP/rejections/inetports/newturn/timer/newSID/Areplay. No observedfinalizerwarn;
no inventedhookack. Export0/removedtrue. probes/TASK-014/reconcile-b-result.md.
Originalreviewer actualresultnext; no caps/taskacceptance yet,018stillopen.

NOW originalreviewer exactc9ca958 zeroHTTPsameB preflight PASS; manager authorized
ONE freshreconcile-b-native-result exact8hashes/20Bunchanged/wheel3b31/8942c82.
1ordinary SAMEB resume/zeroHTTP/no message/newturn/timer/newSID/Areplay/private
LinuxDocker; coldguard/contextunchanged/normalconfigureonly. ActualCore A+2/
sourceB/noop/normalquit/fullcursor/postquitnoop/warningsretained. No retry/extra
native/paid; partialexport+cleanup, originalreviewer actualresult beforeacceptance.

ConcretezeroHTTP sameB preflight prepared: probes/TASK-014/reconcile-b-preflight.md.
Rebuiltwheel3b31/product8942c82/full2617both;20unchangedBfixturefiles/15copiedsamepaths,
normalconfigure regeneratedinstalledextensiononly.1ordinary SAMEB --session2278
resume/0HTTP/no message/newturn/timer/newSID/Areplay; strict1449cursor/Corelaunch
refusal preserved. ActualSDK ->Core exactcanonicalprefix+2/sourceB/noop ->normal
quit/fullcursor/ownerended/socketgone/postquitnoop/warningsretained.44source/fakes/
Ruffpass;8frozenhashes/source-Barchive393f1157. Originalreviewer exactpreflight
thennewmanagerONEscope required; no newnative/model execution yet.

Formerorigin8942c82 source independently PASS.2617Mac+2617offlineLinuxARM
installedwheel/8native excluded each; truebranches85.2900232/85.4292343;29dist/
47cleanwheel/91exactfiles/Ruff224 pass. New dist/task014-former-origin wheel
3b31fbbde763eb378d7bf66ed03ff158abb32ecf1ab8255c18422cdf2c996ca7.
Trace probes/TASK-014/former-origin-verification.md. PrepareonlysameB2278resume
zeroHTTP/no newturn to reconcileexact2/sourceB/noop/finalizer; old1449cursor/
allcontexts preserved. Exactnewpreflight thennewmanagerONEscope; no native now.

MinimumPi-only formerread correction implemented: read_locator only ownerless/
unrouted/unenrolled/noinvocation/noexplicitpath -> capturedcanonicalcwd then
unchangedstrictdecode. Boundoperations/othermethods/backend/cursor/prefix/
absence/allwriters unchanged.135focusedpass incl reusableproductCore distinctcwd
restore/registerB/newturn and22contextnegatives. Trace probes/TASK-014/former-
origin-correction.md. Exactsource originalreviewer next; no fullcohorts/package/
native yet, oldpreflighthash historical pendingrebuild/refreeze.014incomplete.

Source-only realCore reproduction87874e7 confirms afterBregister/newturn formerA
fallbackcwdselected disagrees with savedAwork context; controlpasses/registered
case red6. probes/TASK-014/remaining-b-origin-diagnosis.md maps005R4/R5/R7;
commonread alreadypermitscaptured_directory. ProposedPi-only ownerless/unbound
formerreadlocator normalization underexistingstrictcontext/backend/cursor guards;
originalreviewer/manager assessmentpending, no productcorrection/native yet.

ONE remaining-b-native-result-r1 FAILED at postturnCore sync originmismatch.
ActualB launched/currentidentity +1exactMAIN3/0rejections +UNCERTAIN message;
nativeimport1449prefix preserved/newturn2278. Canonicalstill4/sourceA: no sync/
suffix/finalizer-successclaim. Bnormalquit exit0/reaped/no forcedkill/export0/
removedtrue. probes/TASK-014/remaining-b-r1-result.md; suspected formerA fallback
usesselectedtargetcwd then attaches Awork context; rootcause notyetverified.
No retry/native scope; product unchanged;014incomplete/018open.

NOW originalreviewer exacta83fdb6 R1 preflight PASS; manager authorized ONE fresh
remaining-b-native-result-r1 invocation. Reviewed8hashes/wheel9f/2eda79b/15Abytes;
1interactiveB/max1fixedMAIN3/zeroAUX/notimer/noAreplay/privateLinuxDocker. Actual
Bcheckpointidentity; no metadata edits/guardwaivers/retry/extranative/paid. Preserve
partialfailure/export+cleanup, originalreviewer actualresult before acceptance.

R1 minimumdriver correction prepared: fresh NativeSession uses actual B SID/
checkpoint cwd/context; no A runtimefields borrowed.46source tests pass incl
actualCore explicitfile target/distinctA-Bcwd restore+reuse regression, wrongSID/
oldAcwd rejected. Ruffpass; probes/TASK-014/remaining-b-preflight.md R1/refrozen
hashes. Product2eda79b/wheel9f/fixtureunchanged. Newdestination proposedr1 only;
originalreviewer exactpreflight then managernewONEscope required. No rerun.

ONE remaining-b-native-result invocation FAILED before B launch/0HTTP. Actual
Core ended/probe/coldread/restorefreshB/reuse passed. Driver retained A cwd while
B checkpoint uses selected cwd; identity guard correctly refused. Evidence and
source-only diagnosis: probes/TASK-014/remaining-b-result.md. Export0/removaltrue;
no retry/native scope remains. Product/wheel/caps unchanged;014incomplete/018open.

NOW exact3d48cfa/9d8a2ea remainingB preflight independently PASS; manager
explicitly ONE remaining-b-native-result invocation authorized. Frozen8hashes/
15unchangedAfiles/samepaths/wheel9f/2eda79b.1interactiveB/max1fixedMAIN3/zeroAUX/
no timer/noAreplay/privateLinuxDocker. ActualCore guards proveended/coldread/
restore/reuse; unknownfails/no metadatarewrite. Exportsuccess/partial+cleanup,
no autoretry/extraNative/paid; originalreviewerresultnext, no caps/task acceptance.


LATEST originalreviewer acceptsqualifiedA observations in partial-A-review.md;
overallr2 stillFAIL atdriver0.4echo. Managerauthorizes prepareonlyremaining1B/
1fixedMAIN3/zeroAUX/no timer usingunchangedexportedA/samepaths. New remaining-b-
preflight.md +3drivers+frozenfixture/hash prepared,43sourcefakepass. Exactcopied
Coremetadata/nativebytes checked; actualCore mustproveoldAended—no proof/index/
context rewrite. BCore restore/reuse/run/orderedcontext+exact2suffix/finalizer.
Quit waitsboundednewactualecho; unknowngetsnoEnter/retyping. Product2eda79b/
wheel9f282fef2593bothcohorts unchanged. Originalreviewer exactpreflight then new
managerONEscope required; no B/native launch yet. Preserve allfailedbundles.


ONE result-r2 invocation endedFAIL at controller /quit echoassert afterreload;
not whole-case pass. ActualA registered,2exactfixedMAIN requests/no rejections,
Core idle/busy messagesUNCERTAIN asrequired, canonical4events, sameowner/SID/
newendpoint+timer preserved acrossreload. Firstquit typing echo notobserved;
cleanup laternormalquit exit0/reaped/no forcedkill. Bnotlaunched/thirdcallunused.
Evidence result-r2 exported/containerremoved; no autoretry. AssesspartialA and
remainingB objective with originalreviewer; scopeconsumed/caps stillunclaimed.


NOW exact9477dc4 titled-startup preflight independently PASS; manager explicitly
ONE fresh result-r2 invocation authorized, exact9f282fef wheel/2eda79b source.
Frozen2sequentialinteractiveTUIs/max3fixedMAIN/zeroAUX/one3600timer/privateLinux
Docker; no auto-rerun/host/paid/additionalNative. Both priorfailedbundles intact.
Exportsuccess/partialfailure+cleanup then originalreviewer; no caps/task acceptance.


LATEST2eda79b startupsource independently PASS.2593Mac+2593offlineLinuxARM
installedwheel/8nativeexcluded each, actualbranches85.2599814/85.3992572,
29distribution/45cleanwheel/91exactfiles/Ruff226+42driverfakes pass. Newartifacts
in dist/task014-startup-parent; trace startup-parent-verification.md. Launcher/
testinputpath+frozenhashes updated only; P1-P3 driveroracles unchanged. Exact
preflight originalreviewer then newmanagerONEscope needed for proposedfresh
installed-core-native-result-r2. No realnative rerun yet. Bothfailedbundles,
oldartifacts/pins/caps intact;014 remainsassigned/incomplete,018 open.


LATEST authorized startup-source correction: privateclient_entry/explicitresource
bool/SDKmode(tui) frame; actualkernelPID/birth/UID/Node/CLI/165/resource/cwd/profile/
SID/socket/receipt remain. Originalargv crosscheckedwhenpresent; titledpi alone
notauthority. No fullargv/newcommonfield/historyschema/store/deps/pins. Helper
whitelistedcontentfree diagnosticstage.112focusedpass/Ruff; standalonepinnedNode+
fakeSDK/Core confirms OScmdlinepi/JSentrypreserved, RPCrefusal/redaction/reload/
ownedtimeout,0Pi/realSDK/modelcalls/containerremoved. Trace startup-parent-
correction.md, newsourcecomponent reviewnext. Actualr1unique rejectionpredicate
stillunattested; bothfailedbundles kept. No new realNative scope or rerun.


ONE replacement invocation endedFAIL: A loadedexactconfiguredextension after
normal session-onlytrust, startupCore registrationunverified; readinessdeadline
thenownedforcedcleanup.0providerrequests/rejections, Bnotstarted, nodeA1view.
All91installedwheel/staticNode/CLI/165pins+existingaudit/denials passed. Evidence
installed-core-native-result-r1 exported/removalconfirmed. No auto-rerun; scope
consumed. Staticcause investigation only. Sourcecli.js11 setsprocess.title before
main; currentPythonverifierexpects originalOScmdline. Need source/native docs
assessment plus minimum verified fix/diagnostic before any newexecution scope.


NOW exactf402c5e replacement preflight independently PASS; manager explicitly
ONE new invocation cleared: installed-core-native-result-r1, frozenwheel1863b120/
f54961b source, same2sequentialTUIs/max3fixedMAIN/zeroAUX/one3600timer. Private
LinuxDocker/existingisolation only; no autoretry/extraNative/paidcalls. Original
setupfailurebundle untouched; exportallpartial/success+cleanup then reviewer.
Execution scope only, no capability/task acceptance.


LATEST f54961b module-order source correction independently PASS.2568Mac+
2568offlineLinuxARM installedrebuiltwheel/8nativeexcluded; actualbranches
85.2093023/85.3488372,29distribution/45cleanwheel/91exactfiles and42driverfakes
pass. Newartifacts dist/task014-module-order; frozenhashes updated, launcher/test
inputpath updated only, same593abca P1-P3 oracles. Trace module-order-verification.
Fresh Native destination installed-core-native-result-r1 proposed; exactpreflight
originalreviewer then separate managerONEscope required. No rerun yet; oldfailed
setupbundle/artifacts untouched; nativepins/deps/caps unchanged.014stillassigned.


CONFIRMED setupfailurecause: staticunstartedimagecopy all165JS hashes exactly
matchretainedmanifest. Expectedaggregate sortsrelativeSTRINGS, privateverifier
sortedPathcomponents (cli/args.js beforecli.js). Minimumsortkeyfix authorized;
no pin/artifact/nativeversion/dependencychange. Syntheticnestedcli beforefail/
afterfocusedpass; actualretainednpmpackage passes correctedverifier with0Node/
Pi/SDK/modelcalls. Trace native-module-order-static/findings.md. Failedonecase
bundle preserved; authorizationconsumed. Correctedsource/package/preflight must
returnoriginalreviewer then newmanagerONEscope before native. No rerun yet.


ONE scoped invocation ended setupfailure before0TUI/0providercalls: installed91
wheelbytes/sitepackages and externalchildnetworkdenials pass, then native rootJS
aggregate pin mismatches. Evidence installed-core-native-result; container
exportexit0/removalconfirmed. No auto-rerun or capabilityclaim. Preserve failure;
static source/image metadata investigation only, then originalreviewer/manager.


Native execution scope NOW: originalreviewer79ead69 passed exact593abca/P1-P3.
Manager explicitly cleared ONE frozen2TUI/<=3fixedMAIN/zeroAUX/one3600stimer case.
Execute exactscript/finaldbe827e wheel with existingprivateDocker isolation;
no automatic rerun/extra client/paidcall. Destination installed-core-native-result;
export allsuccess/partialfailure/cleanup evidence then originalreviewer submission.
This scope grants no task/capability acceptance.


LATEST nativepreflight P1-P3 corrected:42sourcefake pass. Nonblocking bounded
reap, per-view failure isolation/partialTTY/report, primary/export timeout streams,
actual captured timer PIDbirth end;125swork+15scleanup/150saudit/180souterexec.
Exact ordered3MAIN bodies checked beforefixedreplies, no substringoracle; exact
canonicalprefix/B2suffix/source and normalfinalizer. Installedsitepackages/loaded
modulepaths/all91wheelbytes +frozenactive resources verified beforeclients.
Trace installed-core-preflight-corrections.md. Return exactfrozenrevision original
reviewer; Native stillnotcleared, no paid/client/SDK execution. Productdbe827e/
2568bothcohorts/package evidence unchanged; no repeating completed cases.


Preflight amendment:10sourcefake checks now include fake Docker export-timeout
cleanup; exact model-port audit and partial-report export guarded. Updated hashes
and concrete scripts resubmitted originalreviewer; no native execution/other
source changes.9check prior snapshot remains historical. Finalsource gates unchanged.


LATEST finalsource dbe827e M1 independently CLOSED.2568Mac+2568offlineLinuxARM
installedwheel/8nativeexcluded each; actualbranches85.2093023/85.3488372,
29distribution/45cleanwheel/91exact source-wheel-sdist/Ruff pass.
[Final source evidence](../../../probes/TASK-014/final-source-verification.md).
[Concrete finite native preflight](../../../probes/TASK-014/installed-core-native-preflight.md)
with exact driver/hash/sourcefake9passes submitted originalreviewer+manager;
no native launch until their scope/preflight clears.2sequentialTUIs/<=3fixedMAIN/
zeroAUX, one neverfiringtimer, actualCore missing-source restoreB/native newturn.
No commonfield/store/dependency/pin change. Public capabilities remain empty.


LATEST M1 reviewer correction: socket ENOENT followed by owner exit is no longer
native file absence. Re-attest exact captured transcript with lstat; existing
unsynced native suffix remains HistoryConflict/preserved.113focused pass including
legitimate actualCore restore/reuse. Returned originalreviewer. Prior2567Mac/Linux
full/package checkpoint PRE-dates this correction, no native execution cleared.


LATEST public7d4cec4 composition passes2564Mac+2564offlineLinuxARM installedwheel
portable checks/8nativeexcluded; actualbranch85.2188Mac/85.358473Linux (see exact report),
29distribution/44cleanwheel/91exact source-wheel-sdist. Source component4cac2d9
independently accepted by originalreviewer. These gates PRE-date the next minimal
missing-source correction: [trace/regression](../../../probes/TASK-014/missing-source.md).
Public caps remain empty; originalreviewer source correction/preflight pending,
no native execution. Missing-source focused112pass incl realCore restore/reuse;
submitted source component originalreviewer. TASK014 remains assigned and incomplete.


CURRENT source correction: manager approved minimal optional native parent process/
boot reference in existing opaque Pi context after reviewer confirmed former-A
proof loss. No common contract/store change. Exact configured-root/local-link TUI
route and one-file association corrected.93focused source tests/Ruff pass; no
native execution/capability claim. [Source trace and evidence](../../../probes/TASK-014/single-file-backend-root.md).
Prior sourcequestion below is resolved by this private implementation decision;
old contexts remain readable but cannot prove inactivity without required evidence.


CURRENT ownerclarification04b9b4a: oneconfiguredregistrationperfolder using
GIT_HARNESS_DIR/FILE; no multiple-registration scenario or newname restrictions.
Proposed009R1 WITHDRAWN, notpending; do notaddWriteRequestfield/origincapture.
OriginalProbe-only009 approved. Minimalexistingselecteddescriptor+fullpending/
checkpoint context now admits never-launchedB withoutpriorBproof;16focusedpass
coverfreshpromotion/reuse/recovery, overrides, aliases, distinctfolder mismatch,
liveB andunknownreferences. No Native/model execution/publicclaim.

Remaining sourcequestion within thismodel: formerPiA's backend PID/boot is absent
fromitscheckpoint aftersame-targetPiB registration/reload dropsA's per-harness
proof. [Concrete existing-record retention question](../../../probes/TASK-014/former-pi-backend-question.md)
reportedmanager; do notinferinactive fromviewretirement/currentdifferentSID.

Assigned by manager/1 after TASK-013 clean probe checkpoint `b433be6` is submitted for independent evidence review. Dependencies TASK-001/TASK-004/TASK-009/TASK-010 are accepted. TASK-011/TASK-012/TASK-013 remain incomplete and are not dependencies. Keep one active implementation; returned review findings take priority at a safe, separately committed boundary.

Verify exact existing Pi pin and public native source before implementation. Preserve upstream evidence and licenses. Start with source/contract checks; any ARM provisioning selector must be separately verified against the existing lock and official artifact metadata before native execution. Keep current client/Node pins and dependencies unchanged unless separately approved. Use existing isolated Docker/fixed-provider/positive-audit/external-denial controls; no user sessions, paid inference or bypass of native consent/auth/trust. Keep native logic/resources in the Pi package. Probe and delivery must not auto-start a service or invoke inference. Preserve exact expected owner/activation identity, restrictive socket ownership and bounded framing, idle/busy admission semantics, reload/quit distinction, logical writer safety and uncertainty/no-retry rules. Do not relax shared guards, borrow a new owner label for an old callback or infer writer inactivity from view revocation. Report concrete contract gaps before any common change. Do not advertise unsupported capabilities or mark a private component/full adapter accepted without independent review.

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.

### Initial source/contract checkpoint, developer/1

Read assignment/specs and verified accepted dependencies. Official0.80.6 npm
root/SRI/Node entry, exact gitHead source and six existing dependency metadata
records match unchanged lock; optional ARM addon is SRI/ELF183 verified without
installation/execution. Proposed existing .bin/pi ARM selector needs manager
approval. Source shows native stale-extension guards, but public void
sendUserMessage discards async admission result; do not equate return with
accepted queueing. Native lifecycle/delivery/history/nesting remain unproved.
[Findings](../../../probes/TASK-014/findings.md) link exact sources/manifests.
No concurrent native experiments while reviewer/1 replays TASK-013.

### Manager: narrow Linux ARM selector approval

Source checkpoint `36e13e3` and arm-candidate manifest reviewed. Current lock
SHA256 `abd97ba795f2589962f851fe2ae8071870b264fd51390c98e4f03113162aa0db`
and JS entry `af302f231437eaf6f37691bce4b34234fcb626bcb5eb3910d4fc3f6519bf78ca`
match. Permit Pi-only Linux aarch64 provisioning via existing `.bin/pi` for
0.80.6 with unchanged Node22.19.0, lock, dependencies and other selectors.
Verify provisioned entry/addon hashes and actual native version before claims.
Native experiments wait until reviewer releases the TASK-013 native resource
boundary; source/private history work may continue meanwhile. All prior
isolation/audit requirements remain. A void sendUserMessage return is not an
admission acknowledgement. This approval adds no runtime support claim or common
contract authority.

Selector a65334f passes41 focused/1217 portable tests and lint/format. Actual
installed JS/Node/addon hashes verify in private image71f4d2; setup executes no
coding client. Reviewerfaf28c3 clears native resource boundary (no013 integration
acceptance). New-image audit preflight and native-initial version/help/fixed
print pass, one local provider/no rejects, strict child audit/denials and cleanup.
No TUI/extension/receipt/resume support claim. Source additionally shows active
branch leaf can move without bytes; private history must use a verified leaf.

Actual consent-driven TUI lifecycle2 reaches A->B->A->reload->quit normally, but
FAILS the stale-instance hypothesis: old A1/B getters throw after replacement;
old A2 getter remains callable after reload/new factory. Exact source reload
omits old-runner invalidate. Keep this counterexample and original trust-wait
failure; no lifecycle authority/support claim or shared guard relaxation.
Findings specify unexecuted final provider-port assertion and all other limits.

Manager follow-up to counterexample `a78ed22`: preserve failed runs unchanged.
At a safe boundary, run a separate bounded diagnostic that explicitly expects
the observed missing reload invalidation and completes final provider-port
audit and cleanup checks. Commit exact evidence for original reviewer
falsification; no lifecycle acceptance follows. Do not use the readonly native
guard alone as per-extension authority or test stale side-effect/inference APIs.
Independent private history/receipt work remains authorized under prior scope.

Manager requested a separate bounded negative-expectation reload diagnostic with
final actual provider-port audit/cleanup assertions, preserving failed originals.
No side-effect stale API/send test or integration is authorized. Source/private
history draft remains unverified; codec smoke parses/roundtrips fixture5/7 and
native-print2 events with explicit leaf, pending full tests/native verification.

Separate native-reload-diagnostic passes the expected negative boundary and all
final actual provider-port/audit/cleanup assertions (two fixed calls, normal
TUI0/no force, container removed). Original FAILED lifecycle probes stay failed.
Prepare exact immutable diagnostic for original reviewer independent falsification;
no public integration/authority/receipt acceptance. Private history draft remains
unverified and excluded from the native image/diagnostic claim.

### Independent reload diagnostic review, reviewer/1, 2026-11-28

Verified exact3c88622 with independent native replay and source/provenance checks.
A1/B captured getters throw after replacement; A2 getter remains callable after
reload/new factory. All three gates release. Final actual provider-port audit,
two fixed requests/no rejects,165 JS digests and normal TUI0/cleanup pass.
[Negative assessment and raw replay](../../../probes/TASK-014/reload-review/review.md).
No correction to qualified evidence. Prior failed probes remain failed. No stale
side-effect API, codec, lifecycle authority, delivery receipt, adapter or full-task
acceptance. Task remains assigned/incomplete; container removed and reviewer
native resource boundary clear. LICENSE and private history WIP preserved.

### Private history component, developer/1

Product1c8cc22 provides strict private pinned-v3 tree codec with explicit leaf,
linked tools, images, repeated text, compaction and stable branch/prefix cursors.
1295 macOS/LinuxARM portable passes, actual branch86.501/86.767%, lint/build/29
distribution checks pass. Audited native rich/summary cold import/print-resume
passes with exact final module and safe-integer arguments; independent native
number diagnostic justifies rejecting unsafe integers. Full details, exact
scripts, provenance and limitations: [findings](../../../probes/TASK-014/findings.md).
No task acceptance box is checked: public adapter/lifecycle/admission remain
unimplemented or unproved. No active native run; owner LICENSE preserved.

Manager requests original reviewer independent component assessment of product
`1c8cc22`/evidence `50d6fff`, starting with exact-snapshot source/portable checks
and evidence provenance. Coordinate native replay with developer's bounded
current-instance admission observation; no concurrent native runs. Component
review cannot accept the full adapter or establish activation/writer authority.

Current-instance audited native admission diagnostic passes: public void return
precedes real queue insertion while a normal async input hook holds the message.
After release, busy follow-up runs after first turn with literal slash text.
This verifies a controlled native observation, not a general accepted receipt.
Exact final script/results and initial descriptive-label correction retained in
findings; two fixed calls, normal quit, all audit/provenance/cleanup checks pass.
No native work remains active; no stale send, product/common or capability edit.

### Independent private codec assessment, reviewer/1, round 1

Correction required at product1c8cc22/evidence50d6fff: R1 generated native tool
IDs collide with preserved literals from another source. Six valid portable
events serialize to three calls/two distinct IDs; own decode refuses ambiguous
identity. [Concrete reproduction and verification](../../../probes/TASK-014/codec-review/review.md).
Independent1295 portable checks and Ruff pass, actual branch86.500888%; existing
tests miss R1. Hardened-module/fixture/native provenance checked; no native replay
of known-broken component. Allocate a collision-free native ID namespace and add
regression, then return a separate immutable component checkpoint to original
reviewer/1. Task stays assigned/incomplete; prior reload verdict and separate
admission616d7de evidence unchanged. LICENSE and peer WIP preserved.

### R1 correction returned for component re-review, developer/1

All formal findings2d47234 read. R1 confirmed and corrected separately at
product39a821b: reserve all preserved native IDs before allocating unique scoped
names/fallbacks.80 focused/1297 macOS+LinuxARM portable passes, actual branch
86.537/86.802%, lint/format/build/29 installed checks pass. Original review repro
now roundtrips with3 unique IDs; regression also covers first fallback collision
and both source orders. [Exact evidence and limits](../../../probes/TASK-014/findings.md).
No native39a821b replay claimed; original native module labels stay unchanged.
Return this private component to original reviewer/1 without moving incomplete
TASK-014. Admission616d7de remains separate; no product/native run active and all
own containers removed. Public capabilities/common authority remain unchanged.

### Independent private codec re-review, reviewer/1, round 2

R1 resolved at product39a821b/evidence0825df7. Literal IDs are reserved globally
before generated/fallback allocation; original repro and both-order/fallback
regressions pass. Independent1297 macOS portable checks, actual branch86.536758%,
Ruff/build/29 installed distribution checks and wheel-module equality pass.
Independent exact39a821b-module native rich/summary cold SDK/resume replay passes
strict audit/denial, two fixed provider calls, prefix/SID/cursor and cleanup checks.
[Component verdict and raw evidence](../../../probes/TASK-014/codec-review/round2/review.md).
Qualified private component verified only; full task stays assigned/incomplete.
Prior reload/admission and all lifecycle/storage/writer/receipt/integration gaps
remain. Reviewer native resource clear; LICENSE preserved.

### Remaining implementation boundary after qualified component verdict

Independent e700e83 verifies corrected private codec subset and native replay;
full task stays incomplete. Findings contain a concise acceptance map. Guarded
live history storage remains blocked by unverified live leaf/exclusive writer
provenance; cold SDK leaf/file bytes do not establish it. Next source-supported
bounded experiment is a probe-only current-extension readonly Unix endpoint
using builtin node:net, exact fixture IDs/kernel peer checks/restrictive modes/
bounded frames and zero provider calls. Prepared scripts are unverified; no
public transport, accepted receipt, registration or owner authority follows.

### Bounded readonly Unix foundation result, developer/1

One authorized native-socket-exact.py run passes: current in-extension builtin
server,0700/0600+UID, exact fixture IDs, known-PID kernel peer/birth checks,
two reads/two wrong-ID refusals/six malformed-or-timeout controls. Actual trace
contains10 AF_UNIX controller connects, zero provider calls; normal quit0,
endpoint gone, container removed. [Exact evidence and qualifications](../../../probes/TASK-014/findings.md).
Fixture epoch is not authenticated registered-owner authority. No reload/reuse/
writer, sender-auth, parent-rmdir or full protocol claim. No product/common/caps
change and no further native loop. Task/018 stay incomplete; live storage still
requires live leaf/writer provenance. Submit this immutable qualified evidence
for manager coordination; no task move/full review submission.

### Independent read-only socket evidence review, reviewer/1

Exactda96ada script/provenance and one native replay verified. Two fixture-ID
reads/two wrong-ID refusals/six framing-timeout controls, actual10 AF_UNIX
connects, kernel peer/birth/modes/UID, zero provider calls and normal owned quit
pass. [Qualified assessment and raw replay](../../../probes/TASK-014/socket-review/review.md).
No correction to these narrow observations. Fixture ID is not authenticated Core
owner authority; absolute deadlines/resource limits, replay/path reuse, reload,
writer/admission/cleanup/platform boundaries remain unproved. Full task stays
assigned/incomplete, prior codec/reload verdicts unchanged. Reviewer native
resource clear; container removed and LICENSE preserved.

### Manager: finite nested discovery check

After socket evidence verdict `156654a`, the native resource is clear. Verify
one remaining independent acceptance item: actual discovery from two generated
nested role/instance launch directories. Use at most four isolated TUI launches
(two directories, default versus source-supported explicit `-e` loading of the
same generated project-local extension). Record actual loaded path, cwd, native
PID/birth and factory/cleanup observations; expected absence must be bounded,
not an indefinite wait. Follow normal session-only trust UI and audit/denial
requirements, with zero inference/provider requests and no registration/send.
Do not add symlink experiments or configuration/product/common edits in this
scope. Report reproducible explicit-loading instructions and limitations,
normal quit/cleanup, exact source/script/image identity and an immutable
evidence checkpoint. This tests discovery only, not owner/admission authority.

### Finite nested discovery evidence boundary, developer/1

Exactly4 authorized TUI launches used. Initial developer/1-default reaches idle
with no callbacks but FAILS normal quit due controller raw-ANSI readiness bug;
forced cleanup/container removal preserved. Corrected controller runs ONLY
remaining3: explicit root-extension -e succeeds at both nested cwds with actual
path/hash/PIDbirth/factory/start/quit; reviewer/2-default bounded5s absence exits0.
All4 have0provider and full audit/pin checks; both containers removed.
[Results, exact manifest and explicit-loading instructions](../../../probes/TASK-014/findings.md).
No fifth launch, symlink/config/product/common change or acceptance checkmark.
Discovery remains qualified with first-case normal-quit gap. Prior findings
unchanged, task incomplete; native resource clear and root LICENSE preserved.

### Independent finite discovery source/evidence review, reviewer/1

Exacte01ccc9 manifest, scripts/source hashes, retained traces, case oracles and
explicit-loading instructions verified without any new native launch. Three
passing cases support their narrow observations; developer/1 default remains
FAILED with raw-ANSI readiness/forced-cleanup/normal-quit gap. Exactly1+3 roots,
zero provider calls and both recorded container removals retained.
[Assessment and reproducible static checks](../../../probes/TASK-014/discovery-review/review.md).
No correction to qualified findings; no full four-case, config/integration,
authority or task acceptance. No fifth launch or new native scope. Prior verdicts
and owner LICENSE preserved; task stays assigned/incomplete.

### Resumed after Claude acceptance, manager/1, 2026-11-29

TASK-012 is independently accepted at393a61a. Resume TASK-014 as the sole active
implementation; dependencies remain unchanged and accepted. Current FEATURE-010
and applicable approved CHANGE-004 govern this work. Reuse accepted codec,
source/pin, socket, reload and qualified discovery findings; keep their failures
and scope limits. Do not repeat completed discovery observations without a new
integration need.

Start with a concise source plan for actual installed extension/Core registration,
probe, truthful sendUserMessage admission and native history context/writer
integration. A void native call is not an admission receipt. Use native events or
other source-verified evidence; preserve uncertainty/no retry where admission is
unproved. Optional activation ownership may be used when justified by the actual
extension contract; it is not a universal prerequisite. Keep native logic in Pi;
existing common interfaces suffice unless a concrete conflict is reported.

Continue source/fake implementation now, prioritizing simple reuse and the
specified extension/socket route. Coordinate a concrete finite Linux Docker/mock
native objective with the original reviewer before execution. Aim for the actual
installed/Core path, not another sequence of unrelated observations. No new
product requirement, service or registry is authorized by this scheduling note.
TASK-015 owns all twelve cross-harness routes; TASK-018 owns hosted final gates.

### Resumption source checkpoint, developer/1

Read current scope/dependencies/010/003/005/006 and approved004 after6fba503.
[Concise installed/Core plan](../../../probes/TASK-014/resumption-plan.md)
reuses accepted codec/socket/reload/qualified discovery. Source/fakes first,
actualextension-owned socket/Core receipt bridge; voidsend never accepted from
return/pending, unknown admission not retried. Ordinary sameSIDreload may preserve
legacyowner; no unproved differentSIDlive replacement. Liveleaf/knownwriter safety
separate. No newbackend/store/API/dependency/native execution/capability claim.
Concretefinite integrated native objective requires originalpreflight+manager scope.

### Private bounded RPC source implementation

Added Pi-local protocol client only; public capabilities remain empty.22 focused
portable checks pass with real local AF_UNIX framing and synthetic Pi identity:
exact owner/SID/challenge, kernel credential decoding, restrictive path modes,
changed-path refusal/no deletion, finite EOF/framing/size/deadline, literal Unicode
payload and no accepted result after void-style mutation. Linux exercises actual
SO_PEERCRED; Mac fakes only unavailable PID credentials. No Pi/native/inference
invocation or component acceptance claimed. Source/fakes continue into installed
extension/Core receipt bridge under approved resumption plan; no native scope yet.

### Installed extension/Core bridge source checkpoint

Private configuration/context/parent-pin/native-owned pipe/Core receipt source
now passes73 focused checks and Ruff. Actual extension source also passes a
finite pinned-Node run with synthetic SDK/Core helper, network none/no mounts,
normal Node exit/container removal. No Pi/realSDK/model executed; public adapter
capabilities stay empty. SameSID label preservation, differentSIDlive refusal,
original-owner sync/stop guards and truthful uncertain void-send behavior are
source/fake results. [Evidence and remaining work](../../../probes/TASK-014/installed-bridge-source.md).
Full launch/probe/history composition and native integration remain incomplete;
no acceptance criterion or native scope is claimed.

Cold/import writer attribution has a concrete interface question: Pi has an
in-process SessionManager writer but no source-identified native SID lock/PID
registry; WriteHistoryRequest lacks the exact selected Core target for known
replacement lookup. Do not guess default DIR/FILE or declare sealed projection
inactive by itself. [Source question](../../../probes/TASK-014/writer-interface-question.md)
sent to manager; independent live probe/read/ordinary launch source continues.

Private live/probe/read/ordinarylaunch source now passes93focused checks and full
2508portable/8nativeexcluded, actualbranches3556/4180=85.07177%; Ruff/format223 and
offlinebuild11exactPi source/wheel/sdist matches pass. Original resource-marker
failure corrected/retested, original failed log retained. Latest TS synthetic
SDK/helper run additionally rejects changed origin and kills stalled ownedhelper
at5024ms; allfakes/Pi0/model0. Public adapter/caps remain unsupported, native scope
absent. Details/current limits in installed-bridge-source.md. No commonAPI change;
manager preparing owner review of possible optionalProbeRequest target selector.

TASK025 correction5abbd3a/evidencea0d6d3e submitted originalreviewer. Resume
independentPi source only. Next file-only projection publication can carry its
immutable native prefix/hash/leaf/boundary receipt in existing opaque
history_context and Core's existing pending/checkpoint records, avoiding a new
sidecar/store. Registration must preserve a matching import context from its
exact selected target. Activity remains unknown without independently verified
known-writer selection; no commonAPI or selector-dependent code before owner
decision on proposedCHANGE009. No native execution authorized.

Owner approvedCHANGE0099fafb41; generic optionalProbeRequest registration_path and
knownTarget forwarding implemented as draft, four realCore constructor/selection
tests pass. No writeinterface change. File-only receipt usesexistingopaquecontext.
Association testing exposed a shared-history-layout gap: different filenames in
oneparent sharepending/checkpoints, so checkpointmatchalone let an absentforeign
selector reportoffline. [Concrete failure and remaining association question](../../../probes/TASK-014/shared-history-selection.md).
Keepmissing/ambiguous selectors unknown; no native/publicsupport claim. Native
Core transition fixtures also hit intact cross-harness handoff guards; fixtures
must establish actual handoff/endedsource rather than bypass common policy.

Projection/approved009source checkpoint199 focused pass; no commonwrite selector,
newstore/protocol/nativecapability. Wrong/ambiguous ownerlessselector is nowunknown;
freshimport stayspending, repeatneverrepublishes. Actual known-writer Core proof+
positiveendedprocess permits samecandidate recovery in fakes. Privateprefixreceipt
usesexistingopaquecontext only. Commonimport exposed uncountedISOtimestamp spelling
normalization; codec now reports truthfulcounter, three spellings regressions pass.
[Current source, limitations and evidence](../../../probes/TASK-014/projection-selection-source.md).
Fullportable/package gates pending; owner requested1.0.0 metadata at nextpackaging
checkpoint. TASK025 independentlyaccepted37beb40/manager9f05239, no corrections.

Owner-requested currentmetadata1.0.0 applied separately29e22d3 (pyproject/runtime/
lockproject/README); all dependency records and nativepins unchanged. Locked
editable metadata/version command agree1.0.0. Fullportable foundonly one existing
test spy missing new approvedkeyword; now asserts exactselectedpath and retains
former-native-cwd checks,30focusedpass; fullrerun/package verification running.
Shared-history freshimport origin stillblocked conservativelypending; proposed
009R1 WriteRequest/opaque-creation-origin extension is not implemented.
[Source-only minimum extension brief](../../../probes/TASK-014/probe-selection-r1-source-brief.md)
sent manager for independentreview/OWNERadditionalapproval.

Version1.0.0 source/package checkpoint now2542Mac3.13+2542offlineLinuxARM3.12
installed-wheel tests pass/8nativeexcluded each; actualbranches85.0140713/85.1313321.
Ruff/format229, build29distribution+28cleanwheel/91exactsourcewheel/sdist pass.
[Exact proofs, hashes and qualified failed setup runs](../../../probes/TASK-014/version1-verification.md).
No NativeSDK/Pi/model execution, no release action, no publicPi support claim.
Base009 plumbing complete in source; R1 extraownerdecision stillpending.

Independentcold checkpoint component59focused/Ruff pass afterbed3a26. Positively
ended writer reads onlyexactfull storedcursor/bytes/explicitbranch; no coldtail
guess. Savedlaunch validatesknowncursor and refuses non-tailactivebranch that
pinnedSDKwouldreplace. RealCore two-branch regressions preservefile/index bytes;
nativefacts synthetic/ownedPythonchild, noNativeSDK/model. Nativeparentfilter now
retainscapturedCorehistorysizepolicy. [Source/evidence](../../../probes/TASK-014/cold-checkpoint-source.md).
Nextcohortfull/package gates pending. R1 extraWriteRequest/creationorigin still
unimplemented pendingowner; no publicPi/nativeclaim or tasksubmission.


### Source component review, reviewer/1

PASS exact4cac2d9 component: owner single-file association, configured-root/local
link/relative-e routing and authorized private backend reference. Independent93Mac+
93offlineLinuxARM focused/Ruff pass; realCore A-death/B-register/reload/proof-loss
and sharedinactive guard checked. Live/unknown/missing/malformedA and unresolvedB
remain unknown; stable sameSID savedcontext preserved. [Review/raw](../../../probes/TASK-014/component-review/review.md).
No commonwritefield/store/census/new native/productedit byreviewer. Sourcecomponent
only; fullcohort/package/publiccomposition/nativeacceptance pending. Taskremains
assigned/incomplete withoriginal executor/reviewer/history andpeerchanges preserved.


### Missing-native/restore source guidance, reviewer/1

FEATURE005R5 requires explicit restore when exact native history is missing and
canonical history is valid. Current raw_file FileNotFound escapes read_checkpoint/
read_import into common unavailable/uncertain, so no MissingHistory restore path.
Minimal correction is a narrow exact captured-file absence attestation with
positively ended known writer evidence; preserve SID/version/cwd/profile/path,
cursor/prefix and current-known-replacement guards. Do not blanket-catch absence
from live/unpersisted or unknown-origin reads as MissingHistory.

Former source after proof loss can use existing approved private backend reference
for ended-writer cold read, without fabricating NativeSession.owner or a new API.
Existing file must still match the exact saved checkpoint/leaf; unknown/malformed/
live backend, permission/origin change or prefix mismatch stays unresolved.
File-absence result is not activity/registration authority; common checks remain.

Proposed two sequential native TUIs with at most3 fixed requests is consistent
with ordinary/reload/exit then005 canonical restore/newSID/native receiving-context
proof. Fixture-only removal is after verified A exit and preserved canonical copy;
not a product deletion feature. NewB priorcontext/newturn/prefix/readback/reuse/
normalfinalizer must be verified without fabricating delivery receipt. Exact
source/fakes/driver budget/originalreviewer+manager preflight remains pending;
this source guidance authorizes no native execution. No tests/product edits made.


### Missing-source component correction required, reviewer/1

NOTACCEPTED exact21a6c3b. Independent112submittedfocused pass, but new shutdown-
socket regression fails: initiallylive owner/protocolsocketENOENT/thenownerexit
returnsMissingHistory while actualtranscript still exists. Outerread_history catch
is too broad; protocol._endpoint/connect also raisesFileNotFoundError. FEATURE005R5
requires exact native-file absence, not endpointloss. [M1/repro/raw](../../../probes/TASK-014/missing-review/review.md).
Narrow file-absence attestation/recheck capturedpath, keep socketloss/existingfile
uncertain; retainrealmissing-ended restore/backendcoldread andcommonknownref guards.
Return correction to originalreviewer; task staysoriginaldeveloper/incomplete.
No reviewer product/native edits, no nativepreflight clearance; priorhistory intact.


### M1 source correction accepted, reviewer/1

PASS exactdbe827e component; originalM1 history preserved/CLOSED. Handler re-attests
exact captured transcript absence; socketloss with existingunsynced file remains
HistoryConflict. Independent114Mac(113submitted+1reviewer)+113offlineLinuxARM/Ruff
pass; genuine missing-ended Core freshrestore/reuse andformerbackend coldread pass.
[Correction/raw](../../../probes/TASK-014/missing-review/review.md).
Sourcecomponent only; finalcohort/package/publiccomposition andfinite native
preflight pending. No nativeclearance/reviewer productedit/nativecalls. Taskstayswork.


### Installed-Core native preflight corrections, reviewer/1

Latest1aec372 NOTCLEARED. Independent10fakes/7frozenhashes pass; exporttimeout
cleanup amendment verified, existingaudit/isolation alreadysuppliescontrols.
P1 boundPTYreap/close errorisolation/report/partialtimeout evidence andverifyactual
capturedtimer PIDbirth death. P2 exactorderedMAIN payload/context/zeroAUX plus
canonicalprefix+exactsuffix/source verification; currentJSONsubstring oracle
accepts reversedstringsinoneUSER (demonstrated). P3 attest executinginstalledorigin/
91runtimewheelbytes andbindfrozenresources beforeclient. [Concrete review/raw](../../../probes/TASK-014/native-preflight-review/review.md).
No extra productobjectives/securitywork/census/model/UI loops; same2TUIs/max3
requests. Returncorrectedexactpreflight beforemanagerONEscope. Native0/reviewer
productedits0; no tasklifecycle move/wholeacceptance; priorhistory preserved.


### Corrected installed-Core preflight accepted, reviewer/1

PASS exact593abca preflight only; P1/P2/P3 CLOSED, original findings preserved.
Independent42source/fake checks and7frozen script/artifact hashes pass.
Bounded nonblocking cleanup/timer death, exact ordered MAIN/canonical context,
and installed91runtime wheel provenance gates verified.
[Review/raw](../../../probes/TASK-014/native-preflight-review/review.md).
Manager ONE existing finite nativecase clearance still required before execution.
No reviewer nativecalls/productedits or tasklifecycle move/wholeacceptance.


### Module-order source correction accepted, reviewer/1

PASS exactf54961b component: relative-string sorting preserves approved165record
pin; independent retained-table comparison and both aggregate recomputations
confirm original Path-order defect.24native-verifier unit checks pass; original
source fails new nested-cli regression; actual retained npm package validates
without JSexecution. [Review/raw](../../../probes/TASK-014/native-preflight-review/module-order-review.md).
New wheel/frozenpreflight still pending; failed setup immutable/authorization
consumed. No new nativeclearance/capability/wholeacceptance/taskmove.


### Replacement frozen preflight accepted, reviewer/1

PASS exactf402c5e/newwheel1863b120... after acceptedf54961b source; independent
42source/fakes,7frozenhashes,91exactGit/wheel/sdist runtime files pass. Controller/
entry/P1-P3 unchanged; launcher/test onlyselectnewartifactdir. Originalfailedbundle
unchanged. [Review/raw](../../../probes/TASK-014/native-preflight-review/replacement-review.md).
Manager separateONEexistingfinitecase scope required; previousauthorization
consumed. No native/capability/taskacceptance or lifecyclemove; reviewer native0.


### Startup parent route source assessment, reviewer/1

Original OSargv requirement conflicts with pinned process.title/NodeLinuxbehavior.
Minimal private entry/selectedextension facts can repair current route while
retaining actualparent/pins/birth/cwd/profile/session/receipt. SDKhasUI alone also
includesRPC; use officialctx.mode==tui for existinginteractiveTUI requirement.
[Assessment/sources](../../../probes/TASK-014/native-preflight-review/startup-parent-assessment.md).
No commoncontract/store/newauthority; exactsource/fakes andnewinstalledpreflight
required before managerconsiders anothercase. No nativeclearance/acceptance.


### Private startup source correction accepted, reviewer/1

PASS exact2eda79b component; independent112focusedchecks pass. Minimal entry/
selectedresource/SDKtui facts retain actualkernelparent/birth/pins/cwd/profile/
session/socket/receipt andfixedredacteddiagnostics. SyntheticNode evidence hashes
match reviewedTS/helper; qualifiedFakeSDK/FakeCore, no actualPiacceptance.
[Review/raw](../../../probes/TASK-014/native-preflight-review/startup-parent-correction-review.md).
Newwheel/package/frozenpreflight pending; managerseparateONEscope required.
Bothrealfailedbundles preserved; no reviewer product/native edits/taskmove.


### Titled startup wheel preflight accepted, reviewer/1

PASS exact9477dc4/newwheel9f282fef...; independent42source/fakes,7frozenhashes,
91exactGit/wheel/sdist runtime files pass. Accepted2eda79b product; unchanged
entry/controller/P1-P3; launcher/test onlyartifactinput. Bothfailedbundles unchanged.
[Review/raw](../../../probes/TASK-014/native-preflight-review/startup-wheel-review.md).
Manager separateONEexistingfinitecase scope still required; no retry/native/
capability/wholeacceptance or taskmove. Reviewer native0/productedits0.


### Actual A partial observations accepted, reviewer/1

Result-r2 remainsFAILED at driver0.4s /quit echoassert; finallynormalAexit0/noForce.
Independent2exactMAIN/4canonical/nativecheckpoint/reloadsameownerSID/newendpoint
verified; timerrecordremoved andactualdeath inferred from executedfinally branch.
[Qualifiedreview/minimumBscope](../../../probes/TASK-014/native-preflight-review/partial-A-review.md).
Restore/Breceivingcontext stillpending; propose1B/1fixedMAIN3/zeroAUX/no timer
using unchanged exportedA atsamepaths, realCoreguards/noidentitymetadata edits.
ConcreteBdriver+sourcefakes/exactpreflight+managernewscope required. No publiccaps/
wholeacceptance/taskmove/nativeclearance. Failedbundles preserved.


### Remaining B-only exact preflight accepted, reviewer/1

PASS exact3d48cfa (9d8a2ea drivers); independent43source/fakes,8frozenhashes,
15actualAarchive/trackedbyte comparisons pass. Sameproduct2eda79b/wheel9f282fef.
No metadatarewrite; realCoreended/restore/reuse/run guards andexactMAIN3/prefix+2/
source/finalizer retained. New-echo boundedquit/noEnterorretypeifunknown verified.
[Review/raw](../../../probes/TASK-014/native-preflight-review/remaining-B-review.md).
Manager ONEremaining1B/1fixedMAIN3/zeroAUX/notimer/noAreplay scope required before
execution. No nativecalls/productedits/capability/wholeacceptance/taskmove.


### Remaining B failed driver identity verified, reviewer/1

Exactc94cc2f FAIL before0views/0HTTP; no retry. ActualCore restorefreshB/reuse,
1449byteprojection checkpoint andunchangedcanonicalA/preservedA verified.
Driver wronglyretainsAcwd withBcontext; originrejection correct, no productdefect.
[Review/minimumcorrection](../../../probes/TASK-014/native-preflight-review/remaining-B-result-review.md).
Use actualBcheckpoint identity; no storedmetadata/guard edits. Source-only real
Corerestore distinctcwd regression andrefrozenpreflight required beforemanager
newscope. NativeB proof/wholeacceptance remains pending; failedbundle unchanged.


### Corrected remaining B identity preflight accepted, reviewer/1

PASS exacta83fdb6; independent46source/fakes and8hashes. RealCore explicitfile
restore/reuse distinctA/Bcwd regression executes exactdriverassignments; freshB
identity comesfromactualcheckpoint, wrongSID/Acwd stillrefused. Product/wheel/
15Ainputs/entry/launcher/failedBbundle unchanged. [Review/raw](../../../probes/TASK-014/native-preflight-review/remaining-B-r1-review.md).
Manager separateONEremaining1B/1MAIN3/zeroAUX/notimer/noAreplay required before
freshresult-r1. No nativecalls/productedits/capability/taskacceptance or move.


### Native B receiving evidence accepted; postturn sync failed, reviewer/1

Exact77b9b83 overallFAIL. IndependentsoleMAIN3orderedcontext+NEW verified;
2278nativebytes retainexact1449prefix+expectednewuser/reply. NormalBquit0/export/
removal verified. Canonicalstill4/sourceA; suffix/source/no-op/finalizersync pending.
[Qualifiedreview/sourceassessment](../../../probes/TASK-014/native-preflight-review/remaining-B-r1-result-review.md).
Reproduce formerA fallbackdirectory mismatch withactualCore distinctdirs+Bregister;
existingcommoncaptured-directory contract may support narrowPi readlocator fix.
No commoninterface/store/guardwaiver/metadataedit justified. No newnative/model
scope orwholeacceptance; retainfailedbundle andcompletedA/Bobservations.


### Former-origin correction source assessment, reviewer/1

Exact87874e7 independently reproduces1controlPASS/1registeredBturnFAIL6.
FEATURE005R4/R5/R7 +existingcommoncaptured_directory permit minimumPi-only
ownerless/unrouted formerread locator fromvalidated unchangedcapturedorigin.
[Assessment/raw](../../../probes/TASK-014/native-preflight-review/former-origin-assessment.md).
No commonAPI/store/schema/guardwaiver needed. Retainstrictbound/live/current and
allwriter/backend/cursor/prefix/absence checks. Exactimplementation/sourcefakes
return forreview; no newnative/model scope orwholeacceptance.


### Former-origin read correction accepted, reviewer/1

PASS exact8942c82 sourcecomponent; independent135focused checks. ValidCorefixture
witholdadapter still1controlPASS/registeredBturnFAIL; fixedadapterpasses prefix/
suffix/sourceB. Pi-only unboundreadlocator/fullunchangedstrictdecode; bound/live/
allwriter/backend/cursor/prefix/absence checks retained, no commonAPI/schema/store.
[Review/raw](../../../probes/TASK-014/native-preflight-review/former-origin-correction-review.md).
Fullcohort/newwheel/package/concreteremainingreconciliation-finalizer preflight
pending; oldwheel/preflight historical. No acceptedmodelturn replay/nativeclearance/
capability/wholeacceptance/taskmove. Reviewer productedits/nativecalls0.


### Remaining reconciliation scope assessment, reviewer/1

PreservedB2278bytes exceedold1449checkpoint; strictcoldread/Corelaunch refusal
must remain, no cursor/metadata repair. Minimum continuation proposal has no
source-scope objection:1ordinaryinteractivePi --session SAMEcapturedB, normal
configuredexactextension/privatetarget,0HTTP/no message/timer/newSID/Areplay.
Recreateonlyprivatefixtureatcapturedpaths, preserveoriginalbytes/hashes, configure
generatedextensionnormallyforrebuiltinstallation; no manualhelper/pin edits.
ActualSDK currentowner/SID/file/profile/leaf must re-establish live context before
Core sync preservesA+exact2/sourceB/noop andnormalquit/finalizersocketcleanup.
Everyproviderrequestmustfailzero-callobjective; no fixedreply needed. Exactnew
wheel/frozeninputs/drivers/fakes required forreview; managerseparateONEscope.
This is source-scope assessment only, no nativeexecution/taskacceptance clearance.


### Finalizer observation clarification, reviewer/1

No new SDKack or successlogging requirement forzeroHTTP continuation. Existing
normalquit/reap/noForce, originalownerended/socketgone, completefinalnativecursor,
canonicalunchanged andactualpostquitCore no-op are sufficient declaredoracles.
RetainfullTTY/diagnostics; any originalreceiptcleanup/finalizersync warning remains
an explicitlimitation evenif latermanualpostquit sync succeeds. Separateactual
observedshutdownstate fromunexposedhookcleanreply; do not invent acknowledgement.
Concretefrozenpreflight stillpending; this addsno nativeexecution clearance.


### Same-B zeroHTTP preflight accepted, reviewer/1

PASS exactc9ca958/product8942c82/wheel3b31fbbd; independent44source/fakes,
8hashes,20unchangedBarchive/trackedfiles and91Git/wheel/sdist runtimebytes verified.
Coldcheckpointrefusal preserved; normalconfigure/actualSDK thenCoreexactA+2/
sourceB/noop/normalquit/fullcursor/postquitnoop, no inventedhookack.
[Review/raw](../../../probes/TASK-014/native-preflight-review/reconcile-B-review.md).
Manager separateONEsameBresume/zeroHTTP/no newturn/timer/newSID/Areplay required.
No nativeexecution/capability/wholeacceptance/taskmove; reviewer product/native0.


### Same-B actual reconciliation accepted, reviewer/1

PASS exacta8d817b actualresult: independenthash/runtime/input/parity checks;
canonicalA4prefix+exact2B/sourceB/revision2, live/postquitnoops,2278B/1839A bytes
unchanged,0HTTP/inetports, normalquit/reap/noForce/ownerended/socketgone/fullcursor.
No observedfinalizerwarn/no inventedhookack; export/removal verified.
[Review](../../../probes/TASK-014/native-preflight-review/reconcile-B-result-review.md).
Actualremaining reconciliation/finalizerstate accepted; publiccapability/docs/
currentruntime reusableacceptance packaging/finaltaskreview stillpending.
No native/model replay merelyforpromotion; allpriorfailures preserved.


### Minimum final promotion recommendation, reviewer/1

003/010 allow supportedSEND returningtruthfulUNCERTAIN5; no guaranteedacceptedack
requirement. Recommendall7methods LinuxARM/Pi0.80.6 only withexplicitvoidadmission/
no retryfallback limitation, precise docs/platformtests. Promoteaccepted oracles
into reusable opt-inCURRENT-runtime tests/native/test_pi.py existingfoundation;
sourcefakes/collection/package gates, no archivedproduct ormodelreplaymerelyformove.
[Contract/remainder](../../../probes/TASK-014/native-preflight-review/final-promotion-recommendation.md).
Whole014acceptance awaits exactfinalsubmission/review;018/release independent.


### Whole-task acceptance, reviewer/1

ACCEPTED exactc5b61e8/productabb68c5/testonly2f06831+8bc2c51; algorithms8942c82.
Independent2654Mac+2654offlineLinuxARM installedwheel/9nativeexcluded each;
actualbranches85.2900232/85.4292343%,29dist84cleanwheel91exactruntime/Ruff229,
1currentruntime native nodecollected/no execution. Allcriteria andpriorqualified
native/source reviews verified; no openblockingdefect. [Finalreview/raw](../../../probes/TASK-014/final-review/review.md).
7LinuxARM0.80.6caps incltruthfulUNCERTAIN SEND/no retryfallback; currentruntime
acceptance promoted withoutreplayingnative/model. Allfailedbundles/priorfindings
preserved; no reviewerproductedits. Move acceptedwork to tasks/done/developer/.
TASK018 routes/hosted/release andmanager specsmaintenance remainseparate.
