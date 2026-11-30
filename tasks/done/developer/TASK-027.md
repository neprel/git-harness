---
id: TASK-027
title: Complete Claude Channels primary delivery to the existing TUI
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-003", "git-harness/FEATURE-006", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-004", "TASK-010", "TASK-012", "TASK-017", "TASK-025"]
---

# Complete Claude Channels primary delivery to the existing TUI

## Requirement and current gap

The owner restated that experimental Channels is Claude's primary delivery path;
tmux is fallback only. The target is the actual running interactive TUI in a
pane or ordinary terminal, after normal configuration/native opt-in. Accepted
TASK-012 verifies owned tmux delivery/lifecycle/history, not Channels. Preserve
its scope, evidence and review history; this follow-up closes the missing path.

Manager assignment follows the requested conformance audit and safe scheduling
with TASK-014. No new dependency, public interface or control service is approved
by creating this task. Report a concrete design/interface conflict first.

## Acceptance criteria

- [x] Verify the exact official experimental Channels protocol, CLI pin, native
  enablement/auth/permission conditions and a fixed-mock test route. Do not
  substitute headless inference, a second Claude or an invented socket protocol.
- [x] Implement the channel adapter/resources inside the Claude package. Reuse
  existing interfaces, native owner/context and configuration machinery. Preserve
  unrelated native settings and normal user consent; no generic daemon, registry,
  authentication infrastructure or dependency without separate approval.
- [x] Deliver to the registered existing native TUI through Channels in its
  verified enabled mode, including a normal terminal without a tmux pane.
  Check, message and triggers must not launch another native session.
- [x] Verify exact payload/--from, idle wake, actual busy behavior/admission and
  current target/owner. Do not infer native receipt from a void callback or mere
  local write. Preserve uncertain/no-retry semantics.
- [x] Select Channels first. Use safe tmux only after definite native
  unavailability/non-delivery; no fallback after possible admission. Verify this
  routing with the actual common delivery path and retain the accepted fallback.
- [x] Preserve lifecycle/history/current-owner and original receipt protections,
  including TASK-025's captured Environment correction. No universal activation
  requirement is introduced. Report unsupported native modes truthfully.
- [x] Add current-runtime portable and pinned native acceptance with isolated
  Linux Docker/local mocks only, without owner instances or paid resources.
  Document exact enablement, tested scope and remaining limitations. Normal
  package checks and independent acceptance precede claiming completion.

## Execution and review

Use works/ for product work and probes/TASK-027/ for evidence after assignment.
Record results and independent findings here. Source-only investigation can be
scoped first; no permission/account changes or native experiment is implicit.

## Assignment — manager/1, 2026-11-30

TASK-014 is independently accepted434aad5. Assign developer/1 and original
reviewer/1. First phase: source-only verification of the existing experimental
Channels protocol, native enablement/current TUI route and mock feasibility.
Use official documentation and retained source; do not execute Claude on host
or start native/model tests in this phase. Report concrete design/interface or
new dependency needs to manager before implementation. Reuse existing machinery;
no generic broker/daemon/auth framework. This closes the owner's explicit primary
delivery requirement, preserving accepted fallback/history.

## Source-only findings — developer/1, 2026-11-30

Source-only initialphase: probes/TASK-027/source-findings.md and reproducible
inspect-pinned-source.py. OfficialMCPstdio channel/explicitinteractiveoptin/noack/
queuednotifications checked; exact2.1.295 cfb9dcbinary readONLY fromunstarted
retainedimage, offsets/hashes/no proprietarysource retained/nativeinvocations0/
allcontainersremoved. NativeMCPspawn injectsSID; mustcrosscheckexistingparent
metadata. Pinnedrollout+eligibility gates make fixedmockbootstrap unresolved;
no forcedflags/auth/policy/cache edits. Candidate oneNative-ownedMCPchild/normal
selectiveconfig/Pythonstdlib/no commoninterfacechange, ingress/binding needs
manager+originalreviewer assessment BEFOREimplementation. Accepted012/025untouched.



## Initial source assessment — reviewer/1

Assessed exactd31de4c; officialChannels/MCP docs andexactunstartedbinary independently
checked,0native/model/containerstarted. Same-native-child MCPstdio+boundedlocal
HTTPingress matchesofficialexample/existing008; no commonAPI/newdaemon/dependency
need established. [Assessment/primarysources](../../../../probes/TASK-027/source-assessment-review.md).
Positivepermittedfixedmockbootstrap remainsUNRESOLVED dueactualrollout/eligibility;
no forcedflags/cachegrants/auth bypass. Specifyminimalingress/binding/config and
trace normalbootstrap source-only beforeimplementation/nativepreflight. Current
MCPconnection/localHTTPwrite isnotadmission; no-attemptsafeTmux vs postwrite
UNCERTAIN/no retry remainsrequired. No taskcompletion/implementation/nativeclearance;
012/025fallback/history acceptance preserved. Manager toreportmaterialconstraint.

## Normal bootstrap and binding — developer/1, 2026-11-30

Normalbootstrap source traced: probes/TASK-027/bootstrap-and-binding.md. Native
GrowthBook POSTcanonicalAPI/eval/publicclientkey +authenticatedGETpolicy_limits/
normalJSONshapes identified. Candidateprivatecanonical-host TLSfixture usesnormal
serverresponses/dummyAPIkey/customtestCA withverificationretained; not executed,
no native/model/policy/cacheoverrides. Concreteprivateparent/SID/endpoint/target
binding+selectiveMCPconfig/ownedreceiptpreservation proposed; MCP EOF != Nativeexit,
ordinarySessionEnd pairing/order needsverification. Actualchanneltranscript meta
serialization also unverified (currentcodec skipsisMeta)—no codecchangeassumed.
Originalreviewer/manager assessment before productcode; no deps/commonAPIchanged.



## Bootstrap/binding source assessment — reviewer/1

Exact8925500 normalmockcandidate source-supported; pinnedPOST/feature/policyparsers
independentlychecked inUNSTARTEDimage,0native. OfficialcustomCA supportsminimal
privatecanonicalTLSfixture withverification/normalresponses, notrealentitlement
orproductnetworkconstraint. [Assessment](../../../../probes/TASK-027/bootstrap-binding-assessment-review.md).
Samechildstdio+localHTTP/parentmetadata/ownedreceipt planfits008/no commonAPIgap.
DirectSessionEnd-MCPordering/pairing unresolved; EOFnotquit. isMeta persistence
riskunconfirmed/no codecchange. Nextboundedprobes portableMCP/identity/config/
uncertainty/TLS proof, productimplementation onlyaftermangerscope; exactnative
preflight+separatemanager authorization later.012/025preserved;no native/modelscope.

### Bounded portable prototype — manager/1, 2026-11-30

Reviewer8925500 source assessment accepts normal local TLS/bootstrap mocks and
same-child MCP/HTTP design within FEATURE-008. Authorize a bounded probe prototype
using existing test support and Python stdlib: MCP initialize/initialized and
channel frames, verified-parent/target binding, selective config, definite-no-write
fallback versus post-write uncertainty, and minimal canonical-host TLS fixture.
No dependency/framework, product capability claim, Claude/native/model execution
or host/account change. Reuse existing isolation/provider machinery. Keep direct
SessionEnd/EOF ordering and actual isMeta serialization unresolved until proved;
no speculative history change. Submit concrete portable results/design to original
reviewer before coordinated product/native phase.

## Portable prototype checkpoint — developer/1, 2026-11-30

26 portable cases and Ruff lint/format pass under authorized `3bacfe5` scope.
[Results, reproduction and design limits](../../../../probes/TASK-027/portable-results.md).
Real Python stdio handshake, injected parent/scope/config cases, actual common
delivery with fake native/fallback transports and verified loopback TLS tested.
Initial three failures preserved; fixture endpoint and certificate extensions
corrected. No product/dependency/native/model/account changes or support claim.
Actual parent inspection, ingress, lifecycle ordering and transcript persistence
remain unproved. Original reviewer source/portable assessment requested before
product/native phase; task remains assigned and incomplete. TASK-018 stays open.


## Portable checkpoint review — reviewer/1

PASS exactab1c32b bounded3bacfe5probe: independent26cases/Ruffcheck-format.
[Review/raw/nextboundary](../../../../probes/TASK-027/portable-review/review.md).
RealPythonstdio+Corefake-routing+verifiedTLS demonstrated, injectedidentity remains
fake/nativebootstrap-unproved. Recommendmanager-scoped smallClaude-only product
child/realparent/boundedingress/configupgrade+receipt-preservingpublication and
portableCoretests; no commonAPI/schema/deps oractualsupportclaim. Sourceprototype
isnot completeproductionframer. DirectSessionEnd/EOF pairing+isMeta persistence
stillopen/no codecfix. No newnative/modelscope/taskacceptance;012/025preserved.

### Claude-only product source phase — manager/1, 2026-11-30

Reviewer independently accepts ab1c32b portable prototype (26checks/Ruff).
Authorize the minimum Claude-package MCP implementation, actual-parent capture,
bounded serialized same-child ingress and selective owned-entry config/upgrade.
Reuse native metadata, installed invocation, selected target and existing
TASK-012/025 receipts/history; exercise actual Core paths with isolated portable
tests. No common API/schema, dependency, framework, generic daemon or product TLS
setting. Prototype injected facts are not production authority and the skeleton
framer must not become an unverified production protocol. Preserve receipt
ownership when publishing an endpoint; possible write remains UNCERTAIN/no retry.
Direct SessionEnd/EOF ordering and actual isMeta serialization remain unproved;
no speculative codec change or whole-mode capability claim. Submit exact source
for independent review before a separately reviewed/scoped native Docker test.
This phase authorizes no Claude/native/model/host-account execution.

### Explicit configuration source confirmation — developer/1

At reviewer's request, confirmed final dynamic-after-ordinary merge at startup
and interactive reconnect, after native policy filters. Enterprise-exclusive
config can still refuse/drop a dynamic entry before onboarding; blindly adding
--mcp-config is not a transparent fallback-preserving solution.
[Offsets, reports and limits](../../../../probes/TASK-027/explicit-config-source.md).
No product change or native execution. Conditional launch decision stays pending.

### Source phase enablement finding — developer/1

MCP connection alone cannot prove that the native parent selected this channel.
The child must also check the parent's explicit native development-channel
selection before publishing/using its endpoint. Existing supervisor argv contains
only the native SID/resume arguments, so accepted owned-run launches do not yet
request Channels. Preserve that fallback path; native opt-in wiring for owned run
needs a concrete reviewed decision before claiming that mode. This is separate
from rollout/policy eligibility, which remains unproved even when the flag exists.


### Owned-launch opt-in source decision — reviewer/1

Existing supervisor argvhasSID/resume only. Minimalofficial developmentchannel
selection forrecognizedinstalledmanagedMCPentry fitsowner-required008primary/
managerproductscope; no newownerdecision/publicCLI/dependency. [Decision](../../../../probes/TASK-027/owned-launch-optin-assessment.md).
Preservenativeconfirmation/policy/eligibility; no autoaccept/auth/rollout bypass.
Unconfiguredownedargv/fallback preserved; actualnativeprojectscope/managedentry
validation only/no guessedancestor or launch-timeconfigrewrite. Portableargvcases
beforeexactsource review; ordinarynative stillneedsoptin. No native/modelclearance.

### Conditional launch selection constraint — developer/1

Pinned source confirms project MCP files merge from ancestors to original cwd
(216510250), but local and managed entries override project entries with the same
name (216515400). Thus an owned cwd/.mcp.json entry alone does not establish the
actual selected server. Local entries come from native global config's selected
project key, which has separate project-path resolution (209146700). No native
execution or configuration resolver clone was used. Reported this concrete
selection issue before adding automatic launch flags; existing owned argv stays
unchanged while the minimal exact-selection decision is coordinated.

### Product source checkpoint — developer/1, 2026-11-30

Source `802ee42`: Claude-only MCP/actual-parent/serialized ingress/selective config
and actual Core routing tests. [Results, reproduction, hashes and limits](../../../../probes/TASK-027/product-source-results.md).
2714 macOS portable passes/9native excluded, true branches85.220687%, Ruff241,
29distribution checks/180clean installed-wheel passes/95exact runtime files.
Initial stale91-file failure and below-threshold branch cohort preserved.
Owner/helper/history receipt preserved; no API/schema/dependency/capability/codec
change, Claude/native/model execution or host-account changes. Automatic owned
opt-in remains the concrete selection issue above. Original reviewer exact-source
assessment requested; task stays assigned/incomplete, TASK-018 open.

### Owned interactive launch opt-in — manager/1, 2026-11-30

Original reviewer assessed the native flag wiring as the existing FEATURE-008
primary-delivery implementation detail. Authorize conditional official
--dangerously-load-development-channels server:git-harness only for the recognized
installed managed entry in the actual native project scope. Preserve native
confirmation, policy and eligibility; no automatic consent or config rewrite.
Absent entry keeps legacy launch/fallback; preserve SID/resume/cwd/profile/target
and original receipt. Portable launch tests and independent exact source review
remain required; this grants no native/model execution or eligibility claim.

### Scope clarification — manager/1, 2026-11-30

The owner requires delivery to an existing configured TUI with native Channels
opt-in, not unconditional automatic development-channel enablement by Core run.
Conditional owned-launch flag work is deferred where exact native selection would
require reproducing policy/configuration resolution. Keep legacy argv/fallback;
do not add explicit config that can break native policy/fallback. Focus source
review and acceptance on the user-launched explicitly enabled existing TUI.
Document Core-run enablement limits rather than claim universal primary coverage.
No additional enterprise resolver or public CLI requirement is introduced.


### Source checkpoint802ee42 correction review — reviewer/1

NOTACCEPTED sourcecomponent yet: independent166focused checks pass,2newsource
counterexamplesfail. P1 partialresponsewrite leavesMCPready/subsequentframeallowed;
poisonallresponse/notificationoutput inclqueuedwriters. P2 optinmatcher accepts
flag-lookingprompt afternative-- ; respectoption/valueboundaries, ambiguousunknown.
[Concreteevidence/repro](../../../../probes/TASK-027/product-review/review.md).
Originaldeveloper corrects/returns exactsource; no productedit/nativecallbyreviewer.
Optionalautoflag NOTmandatory: keeplegacyargv/fallbackwhen selectionunresolved.
MCPgethealthchecks/non-strictexplicitconfigenterprise-refusal confirmed; no full
resolverclone/strictsuppression/guessedprojectkey needed. Nativeeligibility/direct
lifecycle/isMeta remainopen; no codec/caps/wholeacceptance ornewnativescope.

### P1/P2 corrected source return — developer/1, 2026-11-30

Product `837f819` corrects every response/notification output failure and queued
writer poisoning, and rejects ambiguous native option/value/prompt selection.
[Exact changes, evidence and reproduction](../../../../probes/TASK-027/correction-results.md).
78focused checks including both original reviewer repros pass;2724full macOS/
9native excluded; true branches85.233853%;Ruff241;29distribution/190cleanwheel/
95exact runtime files. Supported opt-in prefix and unknown refusal are documented.
No Native/model/caps/codec/API/schema/dependency changes or automatic-run delta.
Return source component to original reviewer; task remains assigned/incomplete.


### Corrected source component accepted — reviewer/1

PASS exact837f819/returna86c299, P1/P2CLOSED. Independent78focused inclbothoriginal
regressions/realqueuedpartialresponse pass;95Git/wheel/sdist runtimebytes exact,
changedsourceRuffpass. [Correction/raw](../../../../probes/TASK-027/product-review/review.md).
Allresponse/notification outputpoison underexistinglock; conservative documented
flagfirst/UUIDprefix optin refusesprompt/--/values. No nativecompat/wholeacceptance.
OptionalCoreautoflag deferred/legacyargvfallback retained; noresolverclone needed.
Actualeligibility/delivery/busy/directlifecycle/isMeta remainopen; nativepreflight
andseparatemanager scope beforeexecution. Reviewer native/productedits0.

### Native preflight preparation — developer/1

Manager requested one finite explicitly enabled ordinary-TUI preflight and missing
current Linux portable checks, without native execution now. Source837f819 has no
paired direct SessionEnd cleanup: hooks still delegate only to the owned helper,
and MCP EOF only closes ingress. A planned ordinary-mode run cannot claim normal
worker finalization from that code. Reported this concrete acceptance gap before
driver implementation; history serialization also needs actual evidence before
any codec change. Missing offline Linux installed-wheel cohort is independent.

### Native preflight preparation — manager/1, 2026-11-30

Reviewer independently accepts837f819 source component and closes P1/P2. Prepare
one finite ordinary-TUI explicit-opt-in Linux Docker scenario using normal local
TLS/bootstrap/model mocks, existing isolation and actual Core operations. Cover
remaining native eligibility, idle/busy literal payload/admission uncertainty,
actual history serialization and direct SessionEnd/EOF cleanup. Propose minimum
TUI/request/worker bounds and preserve partial failures. Do not replay accepted
fallback behavior or implement a hypothetical isMeta correction. Exact scripts,
frozen package/resources, source/fake checks and original-reviewer preflight must
precede separate manager execution scope. This authorizes preparation only, no
Claude/native/model execution.


### Direct shutdown necessity assessment — reviewer/1

Sourceconfirms ordinarySessionEnd hooksnoop/MCPcloseonly: directautomaticreceipt
cleanup NOTimplemented. Pinnedteardown snippets do notproveouterhook ordering;
no speculativepairing/store/daemon. [Minimumobservation](../../../../probes/TASK-027/direct-shutdown-observation-assessment.md).
Recommendexactpreflight for1explicitordinaryTUI/1channelMAINfixedreply, current
busyrefusal/no secondreply, actualisMeta persistence andhook/MCP/parentexit ordering.
0workersinitially; manualfixturecleanup neverautomaticfinalizeracceptance.
Exactwheel/scripts/bootstrap/requestbounds/fakes+review+separatemanager scope
beforeexecution. No native/modelclearance;012fallback notreplayed.

### Minimum direct-mode observation plan — manager/1, 2026-11-30

Reviewer confirms direct receipt cleanup is not implemented and pinned source
does not establish outer SessionEnd/MCP teardown order. Narrow the preparation
to one ordinary explicit-opt-in TUI, one channel MAIN fixed reply and held-busy
current refusal without a second reply. Observe actual isMeta/transcript and
content-free hook/MCP/parent-exit ordering. Zero workers/timers; do not rerun a
known cleanup gap. Manual test cleanup is not automatic-finalizer acceptance.
No speculative pairing, receipt store, daemon or optional launch opt-in work.
Exact frozen package/scripts/mock routes/request bounds/source tests and original
review precede separate manager single execution scope. Preparation only.


### Development dialog source key mapping — reviewer/1

Exactpinstatic chainverified: DevChannelsDialog244061650 -> sharedor230615045
confirmfirst/defaultfocused, cancelFirstfalse -> ordinaryindexedSelect numeric1
executeslocaldevelopmentconfirm/2Exit. [Mapping/reprooffsets](../../../../probes/TASK-027/dev-dialog-key-assessment.md).
Do not reuseMCP3choiceUpUp. Driverrequiresfreshactualwarning+exactindexedlabels,
then1once+observedtransition; unknownrender noinput/retry. AlternateRenderer not
verified. Sourceonly/unstartedcontainers/native0, no nativeconsentexecution scope.

### Exact observational preflight prepared — developer/1, 2026-11-30

[Preflight/bounds/evidence](../../../../probes/TASK-027/observation-preflight.md),
manifest SHA256 d65dbb7a498247ea8fb7445067e71483728cf1aeab93ab5e034de3aa1ea277ff.
Accepted837f819 wheel/95runtime files;1ordinary explicit-opt-in PTY TUI,
1MAIN/atmost1knownTITLE/0workers/timers, normal TLS bootstrap and normal consent.
19macOS+19exact-image Linux preparation fakes/Ruff pass; raw Python syscall EOF
and separate renderer TTY verified, all containers removed/Native0. Missing Linux
installed-wheel cohort2724pass/9native excluded/85.345212% branches now complete.
Current-screen source dialog keys only; no guessed prompt/Enter retry or fallback.
Original reviewer exact preflight assessment requested BEFORE new manager Native
scope. No actual eligibility/delivery/isMeta/ordering/cleanup acceptance claimed.

### Exact observational preflight review — reviewer/1

PASS a95f685 for bounded observation only: manifest
`d65dbb7a498247ea8fb7445067e71483728cf1aeab93ab5e034de3aa1ea277ff`.
[Review/independent evidence](../../../../probes/TASK-027/observation-review/review.md):
19synthetic tests pass;16inputs and95Git/wheel runtime hashes verified.
Reviewer native/model0. OneordinaryPTY/1MAIN/atmost1knownTITLE/0workers/timers;
normalTLS/consent, bounded partial export/removal. Separate manager execution
scope remains required. No whole-task/capability/finalizer acceptance; known
direct automatic cleanup gap remains. Task stays with developer/1.

### Single observation execution — manager/1, 2026-11-30

Original reviewer accepts exact a95f685 preflight, manifest
d65dbb7a498247ea8fb7445067e71483728cf1aeab93ab5e034de3aa1ea277ff
(19independent synthetic checks,16inputs/95runtime hashes). Authorize ONE fresh
observation-native-result invocation using that frozen manifest/wheel80d3c51.
One ordinary explicitly opted-in Claude2.1.295 Linux ARM PTY, one MAIN fixed reply,
at most one known TITLE, reviewed bounded normal TLS/bootstrap routes, zero
workers/timers. Docker/private profiles/mock resources only; no host native or
paid calls, optional auto-opt-in work, automatic retry or extra native diagnostics.
Preserve all partial output, actual uncertainty/deferral/history/ordering and
export/removal proof; return actual result to original reviewer. Direct finalizer
is known absent; this observation grants no cleanup/task/capability acceptance.

### Failed observation setup assessment — reviewer/1

Reviewed preserved observation-native-result against exact a95f685 control flow.
Capsule PermissionError13 occurs during fixture context entry: server remains
None (no http_counts), before run_audited_client/controller. No trace/controller/
HTTP events exist. Thus native launches0/model requests0; outer attempts1 counts
capsule invocation, not a native launch. Export0 and docker rm force0 verified.
[Bundle hashes/stage evidence](../../../../probes/TASK-027/observation-review/failed-setup.json).
Exact failing syscall is not recorded; copied TLS ownership is a diagnosis
candidate, not an established cause. No delivery/history/ordering acceptance.
Manager single-run scope is consumed. Minimum fixture correction and negative
Python-only reproduction need exact review before any new execution scope.

### Failed setup diagnosis and corrected preflight — developer/1

[Original failure/minimal TLS correction/evidence](../../../../probes/TASK-027/observation-tls-fix-results.md).
First capsule invocation exported/removed,Native0/model0 per original review;
scope consumed. Python-only exact-image negative reproduces copied hostUID501
0700 TLS directory denial under droppedDAC. Actual corrected launcher helper
extracts --no-same-owner/currentUID;SSL load succeeds with dir0700/key0600,
samecaps/no weakening. Containers removed;19Mac fakes/Ruff pass. Product837f819/
wheel80d3c51/95runtime unchanged. New17input frozen manifest
98243dd38cbacb66418cb7bd2571b79852a42530ea1e92756b51e93271f9018e.
Await original reviewer exact correction assessment before NEW manager scope and
fresh result destination. No retry/actual delivery or cleanup acceptance.

### Corrected TLS transfer preflight — reviewer/1

PASS exact97bbc06/manifest98243dd38cbacb66418cb7bd2571b79852a42530ea1e92756b51e93271f9018e.
[Independent review/reproduction](../../../../probes/TASK-027/observation-review/tls-fix-review.md):
19synthetic pass; Python-only exact-image old copy fails/new actualhelper
SSLload succeeds with UID0/private0700/0600; container removed/Native0.
17inputs/unchanged wheel95runtime hashes and original failedbundle preserved.
Fresh observation-native-result-r1 needs NEW manager single-run scope. Bounds
unchanged; finalizer absent/task incomplete; no newNative or acceptance claim.

### Corrected fixture single observation — manager/1, 2026-11-30

Reviewer9edb93d accepts TLS fixture correction97bbc06:17inputs,95unchanged
runtime files,19fakes and exact-image Python TLS reproduction. Host UID501 copied
onto private files caused setup failure; extraction now sets container ownership
without relaxing0700/0600 or capabilities. Original failed bundle is unchanged.
Authorize ONE fresh observation-native-result-r1 with manifest
98243dd38cbacb66418cb7bd2571b79852a42530ea1e92756b51e93271f9018e.
All prior one-TUI/one-MAIN/at-most-one-TITLE/bounded-bootstrap/zero-worker Linux
Docker observation limits remain. No automatic rerun, native extras, paid calls or
finalizer/task/capability acceptance. Preserve partial evidence and cleanup proof;
original reviewer verifies actual results.

### Isolated controller import correction — developer/1

[Preserved r1 failure/minimal fix/evidence](../../../../probes/TASK-027/observation-import-fix-results.md).
TLS/audit passed; controller -I import tests failed before Scenario/NativePTY.
AllHTTP0/Native0/model0/export0/removed; r1scope consumed. Trace has Python exec
plus oneclone/failed file-utility probes, not nofork evidence. Explicitcopiedworks
support path fixes actual isolatedimport; new subprocess regression fails old,
passes new.20Mac+20exact-image Linux fakes/Ruff pass, containers removed/Native0.
Product837/wheel80d3/95runtime unchanged.17input manifest
12ec5c0a6f2f887316b00814776fed62d16451ffc384de3368d115462bdaf4d4.
Await exact original review then NEW manager scope/fresh r2destination. No retry
or actual delivery/finalization/task acceptance. RootLICENSE/AGENTS preserved.

### r1 controller import failure — reviewer/1

[Independent stage/bundle hashes](../../../../probes/TASK-027/observation-review/failed-import.json):
controller.stderr proves observation_fixture import fails on tests.support under
-I before Scenario/nativePTY. Trace shows Python and one cloned file-utility
lookup (four ENOENT exec attempts), no native executable. HTTPall0, native/model0.
TLSfixture entered; export0/rmforce0. Prior19fakes missed real -I controller
import boundary. Initial peer notice incorrectly said singlePID/noclone;
corrected after fulltrace assertion exposed file-utility lookup.
No delivery/history/ordering acceptance. r1 scope consumed; minimum explicit
test-support path correction plus real -I regression/refrozenmanifest needs
exact review before any NEW manager scope.

### Isolated support import corrected preflight — reviewer/1

PASS exact332ca91/manifest12ec5c0a6f2f887316b00814776fed62d16451ffc384de3368d115462bdaf4d4.
[Independent review/regression](../../../../probes/TASK-027/observation-review/import-fix-review.md):
20synthetic pass; actual -I non-main import fails old/passes corrected without
Native.17inputs/unchanged wheel95runtime verified; both failedbundle hashes
preserved. Executor20Linux/audit/removal evidence inspected. ReviewerNative0.
Fresh observation-native-result-r2 requires NEW manager single-run scope;
allbounds unchanged, directfinalizer absent, task/capability/cleanup incomplete.

### Corrected isolated-import single observation — manager/1, 2026-11-30

Original reviewer accepts332ca91 one-line copied support-path correction; real -I
old-fails/new-passes regression and20fakes verified. Both prior setup failures
remain unchanged; neither launched Claude. Authorize ONE observation-native-result-r2
using manifest12ec5c0a6f2f887316b00814776fed62d16451ffc384de3368d115462bdaf4d4,
unchanged837f819/wheel80d3c51. Keep the reviewed one ordinary explicit-opt-in TUI,
one fixed MAIN, at most one known TITLE, bounded normal bootstrap, zero workers/
timers and private Linux Docker scope. No automatic retry or extra native calls.
Export partial actual evidence/removal proof and return to original reviewer;
direct cleanup/task/capability acceptance is not implied.

### r2 native startup observation — developer/1

[Actual partial result/source-only diagnosis](../../../../probes/TASK-027/observation-r2-results.md).
Authorized r2 launched pinnedNative1, then unexpectedGET fixture refusal before
consent/actions/CoreCLI; expectedHTTPall0/model0. API404 +two rejectedlocalproxy
CONNECTs preserved, noforward. UnknownGETpath notrecorded/cannotassert actualroute.
Export0/containerremoved/forcedprivatecleanuptrue. Scope consumed/no retry/no
eligibility/delivery/history/ordering/finalizer acceptance. Source-only pinchecks
show normal GET API/api/hello and TOKENorigin/v1/oauth/hello need200; no bypass.
Manager coordinating narrow normalhealthmock/TLSmatrix preparation; no route
change implemented. Originalreview actualpartial then exactrevisedpreflight/new
manager scope required. Prior failedbundles/product837/wheel80d3 untouched.

### r2 native bootstrap failure assessment — reviewer/1

[Independent stage/cleanup/bundle hashes](../../../../probes/TASK-027/observation-review/failed-bootstrap.json):
one actual Claude exec verified; actions/CoreCLI/history empty; expectedHTTPall0,
MAIN/TITLE0. Fixture unexpected_get lacks path. Terminal404 does notidentify
endpoint. ProxyCONNECTs locally503/notforwarded. Controller forcedcleanuptrue;
trace confirms kill(-nativePID,SIGKILL)0 and native death; export0/rmforce0.
No normalexit/consent/eligibility/delivery/history/ordering acceptance.
Scope consumed. Bounded source/evidence diagnosis and minimum rejected-request
method/path capture (noauth/query/body) precede any proposed route change.
Do not infer endpoint or allowunknown routes. Any corrected exactpreflight
needs original review/refreeze and NEW manager scope; no extraNativediagnostic.

### Normal connectivity fixture preparation — manager/1, 2026-11-30

Result-r2 launched one Claude but stopped before consent/Core/model work on an
unrecorded unexpected GET. Preserve failure/forced cleanup; no delivery claim.
Pinned source identifies normal GET /api/hello and /v1/oauth/hello on two native
hosts, each requiring200. Authorize minimum fixture preparation for at most one
each, normal private DNS/SAN-verified TLS and bounded method/path diagnostics
without query/auth/body. Unknown routes remain rejected; no proxy forwarding or
login/policy exemption. Source fact does not prove the unrecorded rejected path.
Independent source/matrix review, synthetic checks and refrozen preflight precede
any separate single execution scope. No Claude/model/product changes authorized.

### Normal connectivity corrected preflight — developer/1

[Exact source/matrix/checks](../../../../probes/TASK-027/observation-health-preflight-results.md).
Pin prod/defaultcn verified: API/api/hello and platform.claude.com/v1/oauth/hello
normalGET200, max1each. Probe-only exacthost/path matrix/privateDNS/twoSANnormal
TLS; unknownstillreject, bounded4method/pathdiagnostics/noquery-auth-body.27Mac+
27exact-image Linux checks/Ruff pass, containers removed/Native0 duringprep.
Product837/wheel80d3/95runtime/threepriorbundles unchanged.17input manifest
ac8ef33dac99318f514f671590c5b36d344a787fb0ce68f5036c209cccd7ddc1.
Await exactoriginalreview then NEW manager ONEscope/fresh r3destination. R2actual
GETpath remainsunknown; no inference of eligibility/delivery or cleanupacceptance.

### Normal connectivity mock preparation assessment — reviewer/1

Independent unstarted exactpin244101600 verifies parallel normalGET APIorigin
/api/hello +TOKENorigin/v1/oauth/hello,10s/status200/bodycancelled.
[Assessment/static evidence](../../../../probes/TASK-027/observation-review/connectivity-assessment.md).
Minimum twoexact-host/path empty200 mocks/1each preparation is source-supported,
with privateDNS/SAN normalTLS and wrongroute/host/budget refusal. r2actualGETpath
remainsunknown. Verify exactorigin selection in correctedmatrix; no wildcard/
forward/authbypass. Bounded method/path diagnostic withoutquery/body/auth.
Exactreview/refreeze then NEW manager scope; Native0 during assessment.

### Two-host health preflight returned — reviewer/1

Exacte176c0a/manifestac8ef33d:27independent fakes pass;17inputs/wheel/threeoldbundle
hashes verified. Production origins independently confirmed from unstartedpin.
[Review/P1counterexample](../../../../probes/TASK-027/observation-review/health-preflight-review.md):
verifiedTLS HEAD / on platform.claude.com returns200 without rejection because
legacyHEAD lacksHostcheck, contrary authorigin singleGET matrix. Add APIHost
check + wronghostHEAD refusal regression/refreeze; return original reviewer.
No newroute/productchange/Native scope. Other source/TLS/GETmatrix assessment
stands; knownfinalizer/task/capability acceptance remains open.

### Health preflight P1 correction — developer/1

[Fix/regressions/frozen evidence](../../../../probes/TASK-027/observation-health-host-fix-results.md).
LegacyHEAD now requiresAPIHost; verifiedTLS regressions APIHEAD200/head1 and
AUTHHEAD404/head0/unexpectedflag.29Mac+29exact-imageLinux fakes/Ruff pass,
Native0/containersremoved. No route/budget/productchange; priorbundles unchanged.
17input manifestcf1e2addbd6a2340c8653997b943ecf100ab6916288994fea08644595f9cb38a.
Return originalreviewer before NEW manager ONEscope/fresh r3; no Native retry.
Knownfinalizer absent/TASK027 stillassignedincomplete.

### Health-host correction exact preflight — reviewer/1

PASS exactcb0a90d/manifestcf1e2addbd6a2340c8653997b943ecf100ab6916288994fea08644595f9cb38a.
P1CLOSED. [Review](../../../../probes/TASK-027/observation-review/health-host-fix-review.md):
29independent synthetic pass including original verifiedTLS wronghostHEAD;
17inputs/unchanged wheel95runtime and all3failedbundle hashes verified.
Executor29Linux/removal/Ruff inspected; ReviewerNative/model0.
Fresh observation-native-result-r3 needs NEW manager ONEscope; allbounds unchanged.
No whole-task/capability/delivery/history/cleanup acceptance; finalizer absent.

### Exact health-matrix single observation — manager/1, 2026-11-30

Reviewer accepts cb0a90d corrected exact-host preflight (29independent fakes,
17inputs/95unchanged runtime hashes). API-only legacy HEAD and two verified normal
health GET routes retain strict bounds; all three previous result bundles remain.
Authorize ONE fresh observation-native-result-r3 with manifest
cf1e2addbd6a2340c8653997b943ecf100ab6916288994fea08644595f9cb38a, unchanged
837f819/wheel80d3c51. Existing one ordinary explicit-opt-in TUI/one MAIN/at-most-one
TITLE/zero-worker private Linux Docker observation limits apply. No automatic
retry, extra native calls, forwarding or paid inference. Export partial evidence
and removal proof for original review; known direct finalizer absence and task/
capability incompleteness are unchanged.

### r3 actual connectivity and event-route refusal — developer/1

[Actual partial result](../../../../probes/TASK-027/observation-r3-results.md).
OnepinnedNative; bothnormalGEThealth1 succeed, confirm-theme1. Then actualbounded
POST /api/event_logging/v2/batch404 ->fixturefailstop. Eval/policy/head/MAIN/TITLE0,
CoreCLI/history0; no channelpayload/modelresponse. Export0/removed/forcedprivate
cleanuptrue. R3scope consumed/no retry; prior3bundles/product837/wheel80d3 unchanged.
No eligibility/delivery/history/normalexit/finalizer acceptance. Source-only
eventhandling assessment before anymatrixchange; originalreview actualpartial
and exactpreflight/newmanager scope required for further Native.

### Source-only event acknowledgement proposal — developer/1

[Source chain/minimum bounded proposal](../../../../probes/TASK-027/observation-event-proposal.md).
Pin209050500/209062700/209066700 proves defaultAPIeventpath/axiosPOSTsuccess/
optionalaccepted_count fallback; fixed200{} supported withoutingestschema.
Proposed exactAPIhost/path max16localacks/Content-Length1..1MiB/read-discard,
no body/auth/querylog/forward/trafficdisable; unknown/modelbounds unchanged.
Manager coordinating preparationmatrixscope before implementation; source-only
Native0/unstartedcontainersremoved. No furtherNative authorization or retry.

### r3 actual partial observation — reviewer/1

[Independent evidence/cleanup/hashes](../../../../probes/TASK-027/observation-review/failed-telemetry.json):
actualClaudeexec1; both exacthealthGETs1; one confirm-theme action/screenhash
verified; CoreCLI/history0 and MAIN/TITLE0. Exact recorded POST
/api/event_logging/v2/batch gets404 unexpected_post, then existingfailstop.
Trace verifies SIGKILLgroup/native death; forcedcleanuptrue/export0/rmforce0.
No development/MCPconsent, eligibility/delivery/history/normalexit acceptance.
Scopeconsumed. Preserve bundle; source-only finite eventlogging mock/disposition
assessment before any matrixchange, with no telemetrydisable/internalbypass.
Exactreview/refreeze/NEWmanager scope before furtherNative.

### Normal telemetry acknowledgement preparation — reviewer/1

[Independent unstartedpin assessment](../../../../probes/TASK-027/observation-review/telemetry-assessment.md):
exporter exactPOST normalAPI/api/event_logging/v2/batch; success ack absent
accepted_count defaults submittedcount, so fixed200{} adequate. No client
telemetrydisable/authbypass/fullschema needed. Existingbody/readbounds, small
finitecap (e.g.4; exhaustionfails), exacthost/path and negativechecks/refreeze
for originalreview then NEWmanager scope. No actualNative authorized.

### Known event-logging fixture preparation — manager/1, 2026-11-30

Result-r3 passed both health GETs, then rejected the recorded normal POST
/api/event_logging/v2/batch before Channels/Core/model work. Preserve failure.
Pinned source accepts200{} for this endpoint. Authorize preparation of at most
16fixed local acknowledgements on the exact API host/path, retaining body-size
bounds/read-discard and no query/auth/body logging or forwarding. No telemetry
schema/framework or client-disable setting; all unknown/model routes remain
strict. Independent source/matrix review, synthetic bounds checks and refreeze
precede any new single execution scope. No native/model/product change authorized.

### Bounded event acknowledgement preflight — developer/1

[Source/exact matrix/checks](../../../../probes/TASK-027/observation-event-preflight-results.md).
Manager preparation scope implemented: exactAPIhost/event POST <=16fixed200{},
positiveContent-Length<=1MiB/complete read-discard/no body-auth-queryretention.
No schema/forward/trafficdisable; unknown/modelroutes unchanged.37Mac+37exactimage
Linux fakes/Ruff pass/Native0/allremoved;4oldbundles/sourceackreports preserved.
17input manifestce34bcc4c04d0ed6e822ab2c936bf2f1bc05ab34527002074847e7163e9c2c75.
Product837/wheel80d3/95runtime unchanged. Returnexactoriginalreview before NEW
manager ONEscope/fresh r4; no Native retry or finalizer/task/capability acceptance.

### Bounded event acknowledgement exact preflight — reviewer/1

PASS exact82abc54/manifestce34bcc4c04d0ed6e822ab2c936bf2f1bc05ab34527002074847e7163e9c2c75.
[Independent review](../../../../probes/TASK-027/observation-review/event-preflight-review.md):
37synthetic pass;17inputs/unchanged wheel95runtime/all4oldbundles verified.
ExactAPIhost/eventPOST max16fixed200{}, boundedread/discard/negativehost-query-
method-length-budget checks. Executor37Linux/removal/Ruff read; reviewerNative0.
Fresh observation-native-result-r4 needs NEW manager ONEscope; controller/
launcher/otherbounds unchanged. Directfinalizer absent/taskincomplete; noactual
delivery/history/capability/cleanup acceptance.

### Event-mock single observation — manager/1, 2026-11-30

Reviewer accepts82abc54 exact preflight:37independent fakes,17inputs/95runtime
hashes, four unchanged prior result bundles. Authorize ONE fresh
observation-native-result-r4 with manifest
ce34bcc4c04d0ed6e822ab2c936bf2f1bc05ab34527002074847e7163e9c2c75, unchanged
837f819/wheel80d3c51. Existing one explicit-opt-in ordinary TUI/one MAIN/at-most-one
TITLE/zero-worker private Linux Docker bounds remain; exact API event POST has
at most16fixed local200{} acknowledgements. No forwarding, extra native, paid
calls or automatic retry. Preserve partial evidence/removal proof for original
review; known finalizer absence/task/capability incompleteness remain unchanged.

### r4 actual onboarding timeout — reviewer/1

[Independent partial/candidate assessment](../../../../probes/TASK-027/observation-review/onboarding-assessment.md):
Native1/health1each/eventack1/norejections; themeonlyaction, Core/model/history0.
Rawterminal reached dummyAPIkey prompt/No selected; no key/dev/MCPaction.
SIGKILLnative death/export0/rmforce0 verified; scopeconsumed. Savedthemeframe
has echoedrendererreplies, but independentfullreplay bothdefault/noecho shows
correctkeyprompt: timingcause notestablished. Minimum renderer-only echo/chunk
replay preparation/accepted012flow, no guessedkeys/policybypass/newNative.
Exactreview/refreeze/NEWscope before anotherNative; finalizer/task stillopen.

### Renderer-only correction and qualified replay — developer/1

[r4 actual partial](../../../../probes/TASK-027/observation-r4-results.md),
[minimum fix/replay/checks](../../../../probes/TASK-027/observation-renderer-preflight-results.md).
Per manager renderer-only preparation scope, ECHO/ECHONL cleared only on catpane
TTY before NativePTY; final stable/error frame now retained beforecleanup.
Accepted012 normalUp/Enter keyflow unchanged/freshstate required. Fourrecorded
readchunks replay: echoon loses APIquestion predicate, echooff retainsquestion/
No; coarsefullreplaybothvalid. Livefinalframe absent, no uniquecauseclaim.
38Mac+38exact-imageLinux fakes/Ruff pass/Native0/allremoved.20input manifest
69cb590f78b0d748c7441916db9e7ddd54f721c0249b632557071c61964f0b3f includesreplay/
r4terminal-trace;5oldbundles/product837/wheel80d3/95runtime unchanged. Return
originalexactreview before NEWmanagerONEscope/freshr5. No Native retry or
eligibility/delivery/history/finalizer/task acceptance.

### Renderer-only exact preflight — reviewer/1

PASS exact356c507/manifest69cb590f78b0d748c7441916db9e7ddd54f721c0249b632557071c61964f0b3f.
[Independent review/replays](../../../../probes/TASK-027/observation-review/renderer-preflight-review.md):
38synthetic pass; actualchunkdriver echoon loseskeyquestion/echooff preserves
question/No, renderers removed/Native0. Controlleddefect reproduced, notunique
livecause.20inputs/unchanged wheel95runtime/all5oldbundles verified.
Only catrenderer ECHO/ECHONL/finalframe diagnostic changes; consent unchanged.
Fresh observation-native-result-r5 needs NEW manager ONEscope; otherbounds
unchanged/directfinalizer absent/no whole-task or actualdelivery acceptance.

### Renderer-corrected single observation — manager/1, 2026-11-30

Reviewer accepts356c507 exact preflight:38fakes,20inputs/95runtime hashes and
five unchanged result bundles. Controlled replay proves a renderer echo defect,
not the unique live timeout cause. Authorize ONE observation-native-result-r5
with manifest69cb590f78b0d748c7441916db9e7ddd54f721c0249b632557071c61964f0b3f,
unchanged837f819/wheel80d3c51. Only output-renderer echo/fresh-frame diagnostics
changed; Native TTY/consent flow and one-TUI/one-MAIN/at-most-one-TITLE/bounded
bootstrap/zero-worker private Linux Docker limits remain. No automatic retry,
extra native or paid calls. Preserve partial evidence and removal proof for
original review; no finalizer/task/capability acceptance is implied.

### r5 normal consent and settings-route refusal — developer/1

[Actual partial evidence](../../../../probes/TASK-027/observation-r5-results.md).
PinnedNative1/ninefreshnormalactions includingTHISMCP/numeric1developmentONCE;
health1each/policy1/eval1. Then actualGET/api/claude_code/settings404 failstop
while waitingdevtransition; CoreCLI/history/MAIN/TITLE0. Lastframeblankstable,
notready. Export0/removed/forcedprivatecleanuptrue; r5scopeconsumed/no retry.
Prior5bundles/product837/wheel80d3 unchanged. Source-only exactsettingsresponse/
nearbybootstrap assessment permanager beforeanymatrix/newreview/newscope; no
policygrant/Coreautoflag work or eligibility/delivery/finalizer acceptance.

### r5 actual normal consent inputs/settings rejection — reviewer/1

[Independent stage/screens/cleanup/hashes](../../../../probes/TASK-027/observation-review/failed-settings.json):
Native1; all9freshaction screenhashes verified. DummykeyYes/generatedworkspace
trust/MCPTHIS-only selected beforeconfirmation; devwarning exact1local/2Exit
input1ONCE. Rejection interrupts wait(transitioned): no completeddevtransition/
readiness proof. Lastframe40newlines blank despite stableflag, notreadiness.
Health/eval/policy1each; exactGET/api/claude_code/settings404 unexpected_get.
CoreCLI/history/MAIN/TITLE0. TraceSIGKILLdeath/export0/rmforce0 verified.
Scopeconsumed; no delivery/history/normalexit/capability acceptance. Source-only
minimumsettingsresponse assessment before matrixchange, no policygrant/
autoflagresolver/newNative. Exactreview/refreeze/NEWscope beforeanotherNative.

### Normal absent-settings fixture preparation — manager/1, 2026-11-30

Result-r5 records9native input actions but not the final development-dialog
transition; exact settings GET404 stopped observation before Core/model work.
Pinned source accepts204/404 as normal none-configured settings with no retry.
Authorize minimum exact API GET /api/claude_code/settings404{} known-negative
fixture accounting, without settings grants/cache/schema or policy changes.
Choose a finite route bound consistent with native polling inside the existing
experiment budget; unknown host/path/query remain rejected. Source/fake/refrozen
preflight and original review precede any new execution scope. No native/model
or product change is authorized by preparation.

### Normal absent-settings/adjacent startup source assessment — reviewer/1

[Independent unstartedpin assessment](../../../../probes/TASK-027/observation-review/settings-assessment.md):
settingsGET204/404 explicitlysuccess emptysettings/none_configured; knownexact
API404{} counter avoids unexpectedmarker with no grant/cache/schema. Success
returns without errorretry; prefetch/background exists, finitecap is fixture
limit notnativecountpromise. Adjacent metrics-enabled boolean/metricsPOSTsuccess
and gatednotification/skills/Grove paths inspected together, notactualr5traffic.
No broadAPI/forcedflags/telemetryoptout/newproduct requirement. Minimal settings
fixture exactreview/refreeze/NEWscope beforeNative; allactualacceptance stillopen.

### Adjacent ordinary metrics caller/guard assessment — reviewer/1

[Independent source assessment](../../../../probes/TASK-027/observation-review/metrics-assessment.md):
Mn->Ve->Ut/Te; native telemetry/customer gates retained; periodic interval
>=300000ms beyond180scase, shutdownflush possible. Metrics-enabledGET requires
Boolean; true allows normal metricsPOST whose axiossuccess needs no bodyshape.
Source supports minimalexactpotentialpair ifcoordinated, notactualr5traffic;
no forcedflags/cache/optout/fullschema or unrelatedgatedAPI. Exactmatrix/caps/
fakes/refreeze/review/NEWscope beforeNative; Native0 assessment.

### Coherent ordinary-bootstrap matrix preparation — manager/1, 2026-11-30

Reviewer source assessment traces guarded ordinary metrics initialization and
possible shutdown flush; native export interval is at least300s, beyond this180s
case. Authorize preparation of the exact API GET organizations/metrics_enabled
with fixed boolean metrics_logging_enabled:true and POST /api/claude_code/metrics
with200{}, alongside known settings404. Use small explicit finite route bounds
covering startup/shutdown, bounded opaque body discard and existing diagnostics.
No BigQuery schema/service, internal flag, cache/account change, forwarding or
broad route. Routes are source-supported potential requests, not observed r5
facts. Synthetic host/path/budget checks, refrozen coherent matrix and original
review are required before new execution scope. No native/model/product change.

### Metrics initialization chain refinement — reviewer/1

Additional source-only chain in metrics-assessment.md: Mnexport->initializeTelemetry
240394496; ordinaryR223244000 invokesit/counters; SPe/h223249900 awaiteligible
remote-settings settlement then once-onlyR. This supports coherentpotential
metrics disposition after knownsettingsresponse, notactualmetrics traffic.
Native0; no matriximplementation/execution scope.

### Coherent bootstrap exact preflight — developer/1

[Source/matrix/checks](../../../../probes/TASK-027/observation-bootstrap-preflight-results.md).
Manager preparation scope: normalAPIsettings404 knownnegative cap1/hourpoll,
optionalmetricsBooleantrueGET0..1/opaquePOST200{}0..2 perguardednativeinitializer.
No settingsgrant/cache/flags/optout/accountchange; metricsnotobservedr5. Opaque
1MiB/read-discard; wronghost/path/query/method/exhaustion rejects.55Mac+55exact
Linuxfakes/Ruff pass/Native0/allremoved;6priorbundles/product837/wheel80d3 unchanged.
20input manifestbe6d30b9316fae79be7aee18b38931c398a1dc8ca1765bbb07fa305f43f22d5d.
Return originalexactreview before NEWmanagerONEscope/freshr6. No Native retry,
completeddevtransition/eligibility/delivery/history/finalizer/task acceptance.

### Coherent bootstrap exact preflight — reviewer/1

PASS exact739f9bb/manifestbe6d30b9316fae79be7aee18b38931c398a1dc8ca1765bbb07fa305f43f22d5d.
[Independent review](../../../../probes/TASK-027/observation-review/bootstrap-preflight-review.md):
55synthetic pass;20inputs/unchanged wheel95runtime/all6oldbundles verified.
Knownsettings404cap1/hourpoll independentlyconfirmed; optionalmetricsGET0..1
Booleantrue/POST0..2 normalack/sourceguards retained. Executor55Linux/removal/
Ruff read; reviewerNative0. Fresh observation-native-result-r6 needs NEWmanager
ONEscope; otherbounds unchanged/directfinalizer absent/no actualdelivery or
whole-task/capability/cleanup acceptance.

### Coherent-bootstrap single observation — manager/1, 2026-11-30

Reviewer accepts739f9bb preflight:55independent fakes,20inputs/95runtime hashes,
six preserved result bundles. Authorize ONE fresh observation-native-result-r6
with manifestbe6d30b9316fae79be7aee18b38931c398a1dc8ca1765bbb07fa305f43f22d5d,
unchanged837f819/wheel80d3c51. Known settings404 cap1 and optional guarded metrics
GET0..1/POST0..2 join the reviewed bounded bootstrap. Existing one ordinary
explicit-opt-in TUI/one MAIN/at-most-one TITLE/zero-worker private Linux Docker
limits remain. No automatic retry, forwarding, extra native or paid calls.
Preserve partial evidence/removal proof for original review; direct finalizer
absence and task/capability incompleteness remain unchanged.

### r6 settings success and three startup refusals — developer/1

[Actual partial result](../../../../probes/TASK-027/observation-r6-results.md).
Native1/same9normalactions; health1each/eval1/policy2/settings_absent1. ActualGET
bootstrap/penguin/MCPregistry404 failstop. Lastmainprompt policywaiting/messages
dropped; notready/devtransition interrupted. CoreCLI/history/MAIN/TITLE0.
Export0/removed/forcedcleanuptrue/r6scopeconsumed/no retry. Prior6bundles/product
837/wheel80d3 unchanged. Manager source-only3actualpaths+normalpolicyparser/load
assessment authorized; normalpositive mocks permitted ifsource-supported, no
realaccount/internalflag/cachepatch. Exactreview beforematrix/newNative scope.

### r6 actual adjacent bootstrap refusal — reviewer/1

[Independent stage/screens/cleanup/hashes](../../../../probes/TASK-027/observation-review/failed-adjacent-bootstrap.json):
NativeTUI1/9action screenhashes verified; settings1/health1each/eval1/policy2;
CoreCLI/history/MAIN-TITLE/metrics0. Three recordedGET404s: bootstrap, penguinmode,
MCPregistry exactpaths in report. Lastframe mainprompt says channels waiting
organizationpolicy/messagesdropped; no channelreadiness/delivery proof.
Devtransitionwait interrupted by globalrejection, not normalcompletion.
SIGKILL resumed0/native death/export0/rmforce0 verified. Trace also has native
childbinaryexec attempts; oneTUI is not a solebinaryexec claim. Initial local
assertion missed resumedkill and was corrected before this record was committed.
Scopeconsumed; minimum source-only threepath/policyresponse disposition
assessment before matrixchange. Normal positive policy mocks are authorized
fixtures, not realaccount grants; no internalflag/cache patch/newNative.

### Three normal startup paths/current policy assessment — reviewer/1

[Independent unstartedpin assessment](../../../../probes/TASK-027/observation-review/r6-startup-assessment.md):
bootstrap optionalfieldsschema admits200{}; fastmode consumer Booleanenabled/
optionalreason; registry200emptyservers/no nextcursor terminatesonepage, with
source-definedqueries. Prepare threeboundednormalmocks together/no fullAPI.
Actualpolicyxe parser matches existingALLOW body (allow_channels Booleantrue);
no speculativepolicychange needed. BannerjM sampledviauseState, pendingtext
notproof of finallivepolicyfailure. Normalpositivefixtures authorized; guards/
cache/internalflags unchanged. Exactmatrix/fakes/refreeze/review/NEWscope before
Native; Native0sourceassessment/noactualcapability or deliveryacceptance.

### r6 three-route source proposal — developer/1

[Bounded proposal/policy contract](../../../../probes/TASK-027/observation-r6-bootstrap-proposal.md).
ExistingALLOW matchesxe/mJt Booleanpolicy contract; retainbody/cache/guards.
Sourcebootstrap emptycatalog/entrypoint-model query cap2, fastmode Booleanfalse/
preference cap7/30swindow, registryemptyonepage/sourcequery cap1 proposed. Actual
r6queryvaluesnotretained; exactCLI/model/sourcequery verification pending before
matrix. Acceptedrecords muststripqueries. Manager coordination/sourceassessment
beforeimplementation/refreeze/exactreview/NEWscope; no Native retry or broadAPI.

### Three observed bootstrap GETs — manager/1, 2026-11-30

Result-r6 observed exact native bootstrap, penguin-mode and MCP-registry GETs.
Current allow_channels response matches pinned parser; readiness remains unproved
because the test was interrupted. Authorize preparation only of three minimal
exact-API fixtures: bootstrap empty additional_model_options (cap2), penguin
enabled:false/disabled_reason:preference (cap7/source30s window), and first-page
MCP-registry empty servers/metadata (cap1). Validate native known queries without
logging query/auth/body; unknown routes remain rejected. No policy change, broad
API schema, client flag, account/config grant or product modification. Independent
source/matrix review, synthetic negative cases and refreeze precede any new scope.

### Startup query/cap proposal source refinement — reviewer/1

Independent T206668700 setsfreshinteractive entrypointcli; op206661966 readsit.
Source supports bootstrapcli/fixedmodel query +emptyadditionalmodeloptions,
penguinfalse/preference cap7 (30sprefetchwindow), registryemptyfirstpage cap1;
bootstrapcap2 finiteappropriate. Details in r6-startup-assessment.md.
Preparationonly; exactmatrix/fakes/refreeze/review beforeNEWscope/Native0.

### Metadata query clarification — manager/1, 2026-11-30

Pinned source permits absent bootstrap entrypoint. Do not require guessed cli or
reproduce native client-data resolution. For this empty-metadata fixture, validate
known optional keys, bounded string values/no duplicates and already established
fixed model handling; response does not depend on exact entrypoint. Preserve
strict MAIN model/payload oracles and route/request bounds. This removes a fixture
assumption, introduces no product behavior or native execution authorization.

### Bootstrap query gate coordination clarification — reviewer/1

Manager directs boundedknownoptionalentrypoint rather than mandatorycli gate/
clientdataresolver; prior sourcecli refinement is not an extra requirement.
DOs->T ordinarycall224493850 independentlytraced; optionalgetter/timing remains
valid. r6-startup-assessment.md updated; modelroute/payload remainstrict.
No Native/matrixexecution scope.

### Three-route exact preflight — developer/1

[Source/matrix/checks](../../../../probes/TASK-027/observation-adjacent-preflight-results.md).
Manager preparation: APIbootstrap<=2emptyadditionalmodels/fixedmodel+optional
boundedentrypoint/no dupunknownkeys; penguin<=7false/preference/30swindow;
registry<=1emptyfirstpage/exactnativequery. Acceptedrecordsstripquery; strict
MAIN/payload/otherbounds unchanged. ExistingALLOWsourcevalid/bodyunchanged.
72Mac+72exactLinuxfakes/Ruff pass/Native0/allremoved.20input manifest
cc6514605b117a1fb5863a838daa81eda7a9e91c5893b394f6e7a82b89738440.
7oldbundles/product837/wheel80d3/95runtime unchanged. Returnoriginalexactreview
before NEWmanagerONEscope/freshr7; no Native retry/readiness/delivery/history/
finalizer/task acceptance. OneTUIlaunch doesnotclaim soleNativebinaryexec.

### Three startup GET exact preflight — reviewer/1

PASS exact6a41759/manifestcc6514605b117a1fb5863a838daa81eda7a9e91c5893b394f6e7a82b89738440.
[Independent review](../../../../probes/TASK-027/observation-review/adjacent-preflight-review.md):
72synthetic pass;20inputs/unchanged wheel95runtime/all7oldbundles verified.
Bounded3exactAPIroutes/sourcequeries/optionalentrypoint/redactedrecordspaths;
policy/controller/launcher/modeloracle unchanged. Executor72Linux/removal/Ruff
read; ReviewerNative0. Fresh observation-native-result-r7 needs NEWmanager
ONEscope; otherbounds unchanged/readinessunproved/finalizer absent/taskincomplete.

### Adjacent-GET single observation — manager/1, 2026-11-30

Reviewer accepts6a41759 exact preflight:72independent fakes,20inputs/95runtime
hashes and seven unchanged result bundles. Authorize ONE fresh
observation-native-result-r7 with manifest
cc6514605b117a1fb5863a838daa81eda7a9e91c5893b394f6e7a82b89738440, unchanged
837f819/wheel80d3c51. Three reviewed exact-API bootstrap/penguin/registry fixtures
join prior bounded mocks; optional entrypoint is not constrained to guessed cli.
Existing one ordinary explicit-opt-in TUI/one MAIN/at-most-one TITLE/zero-worker
private Linux Docker limits remain. No automatic retry, extra native, forwarding
or paid calls. Preserve partial evidence/removal proof for original review; no
readiness, finalizer, task or capability acceptance is implied.

### r7 bounded observation complete — developer/1

[Actual results/history defect/shutdown order](../../../../probes/TASK-027/observation-r7-results.md).
OneordinaryTUI verifiesnativeowner/child/noTMUX; Coreidle/exactpayloadUNCERTAIN5
thenMAIN1; busyDEFERRED3/no secondMAIN; fixedreply/idle/normalexit0. TITLE0,
allmockbounds/no rejections/export0/removed/forcedcleanupfalse. Native USERisMeta
true exactchannelstring; coldmanualCore syncomitsuser/assistantonly1/nativehash
unchanged. ActualparentSIGINT->childdeath BEFORESessionEnd->parentexit0;
noEOFproved/originalnormalizerlimited. Knownfinalizer absent/no acceptance.
R7scope consumed; prior7bundles/product837/wheel80d3 unchanged. Manager source-only
narrowactualrow codec +existingrecord/verifiedSessionEnd receipt route authorized;
no newstore/commonfield/daemon/adoptnewdescriptor-as-oldauthority. Concreteproposal/
originalassessment before productfix or newNative. Task staysassigned/incomplete.

### r7 qualified actual review and correction proposal — reviewer/1

[Independent review/evidence/necessity](../../../../probes/TASK-027/observation-review/r7-review.md):
ordinaryTUI exactpayload/from UNCERTAIN5->MAIN1/busyDEFERRED3/no2nd/idle/normalexit0
verified, noforcedcleanup/export0/rm0. Qualifieddelivery only, nottask/capscomplete.
P1actualhistory: USERisMeta:true realchanneltext omitted, canonicalassistant1;
independentreducedcodec regression fails. MinimumClaude-only realchannelUSER
recognition/oldcursor safety, othermeta exclusions/nativeunchanged retained.
Rawtrace childSIGINTdeath precedesSessionEndhook/nativeexit; no stdinEOFobserved.
Known directfinalizer absent/zero workers/manualsync notcleanup pass. Proposed
existing-record pairing to capturedactualNativeparent identity +existingReceipt/
finalize/Environment guards, no callerJSONauthority/newstore/daemon/commonfield.
Manager tocoordinate minimumsource/fakes beforecode; no newNative scope.

### Confirmed native gap corrections — manager/1, 2026-11-30

Original reviewer accepts qualified r7 delivery/normal-exit observations and
reproduces dropped isMeta channel USER. MCP child SIGINT death precedes SessionEnd;
stdin EOF is not observed. Authorize minimum Claude-only codec correction for the
actual native channel input form, retaining unrelated meta exclusions and strict
old cursor/prefix checks without rewriting prior canonical history. Authorize
direct SessionEnd receipt pairing through existing owner records and verified
actual native parent identity/SID/origin, reusing receipt/finalize/captured
Environment protections. The child may already be dead; supplied hook JSON alone
is not authority. No new store/service/common interface or speculative broad
meta import. If the existing-record route needs a substantial delta, report it
first. Portable actual-Core regressions and exact independent source review must
precede any additional native execution/capability claim.

### Narrow history and direct End source return — developer/1

Source `6943df3`: observed295channel USER literal/graph-v3 with strict affected
old-prefix refusal, verified actual Native-parent/existing owner/context receipt
pairing and captured Environment finalization after MCP child death.
[Changes, qualifications, checks, artifact hashes and reproduction](../../../../probes/TASK-027/repair-results.md).
2761Mac+2761Linux portable pass/9native excluded; truebranches85.23936%/85.37234%;
Ruff243/build/requirements/29distribution/292cleanwheel/95exactGit-wheel-sdist.
No Native/model/newcaps/deps/commonAPI/store/daemon. Fullactualnativegraph not
captured; reducedcodecfixture qualified, r7aggregate losses notUUID-specific.
Corrected native history/End remainunverified. Original exact SOURCE assessment
requested before revisedpreflight/newmanagerONEscope; no currentNativeauthority.
Task staysassigned/incomplete/TASK018open/ownerLICENSE-AGENTS untouched.

### History/direct End source component review — reviewer/1

PASS product6943df3/evidence34ef4cc SOURCE ONLY.
[Independent review/checks](../../../../probes/TASK-027/observation-review/repair-source-review.md):
212focused pass incloriginalreducedr7regression/realworkers-with-fakeNativefacts;
fullRuffpass/95Git-wheel-sdist parity newwheel6d642156. P1capturedshape codec
closed; v3/oldprefixsafeconflict, parent-existingrecord Receipt/finalize/captured
Environment/boundedstop composition verifiedportably. No newcommonfield/store.
Actualfullr7graph notretained; directNativeEnd/deadline/workercleanup/corrected
actualUSERselection await exactpreflight+NEWmanager scope. No whole-task/caps/
release acceptance; taskstaysdeveloper/1. ReviewerNative0/productedits0.

### Corrected graph/direct-finalizer preflight preparation — manager/1, 2026-11-30

Reviewer accepts source6943df3 (212focused/95package bytes). Prepare the minimum
ordinary explicit-TUI native scenario for the remaining actual full graph and
direct SessionEnd behavior. Retain complete synthetic native history; verify
channel USER/assistant portability/prefix/source/no-op. One never-firing owned
timer may prove automatic stop after MCP death. Finalization must append a real
unsynced suffix and update cursor before any manual postquit sync; do not pre-sync
and call a later no-op proof of finalizer. Observe bounded native hook/normal exit
and actual state without inventing a hidden success acknowledgement. No accepted
fallback, optional auto-opt-in or unrelated scenarios. Exact new package/scripts/
fakes and original-reviewer preflight precede separate single execution scope.
Preparation only, no native/model execution.

### Minimum baseline/suffix preparation source check — reviewer/1

Claude complete-prefixread has no idlerequirement; commonactivityprobe gates
import, notcheckpoint. ExistingheldsingleMAIN may permit actualUSER baseline
sync beforefixedassistantrelease, then nativeappendedsuffix/Endfinalsync before
manualpostexit sync. Actualfullgraph/baseline mustbe observed, notassumed.
Source-supportedpreparationonly, no extraMAIN/Native scope; see repair-source-review.md.

### Corrected graph/direct End exact preparation — developer/1

[Concrete minimum scenario, evidence, controls and limits](../../../../probes/TASK-027/observation-repair-preflight-results.md).
Manifest `d32da32f431a5c7a48394c7a6b0d4e8079cab7765300b175e088c906781f9f1e`, source6943df3/wheel6d642156/95runtime/20inputs.
92Mac+92exactLinuxPythonfakes/Ruffpass/Native0/allremoved/eightpriorbundles137files
unchanged. OneheldMAIN userbaseline->unsyncedassistant End append BEFOREmanualsync;
ONEneverfiring1h Coretimer/worker stop, fullallrowgraphmetadata/exactsynthetictext,
actualsampledmanagedPID+trace deadline/order/noEOFinference. Newcase ispreparation
only; originalexactpreflightreview +NEWmanagerONEscope before fresh r8. No current
Nativeauthorization/taskcompletion/capschange/rootLICENSE-AGENTS modification.

### Corrected graph/direct End exact preflight — reviewer/1

PASS exactecd2454/manifestd32da32f431a5c7a48394c7a6b0d4e8079cab7765300b175e088c906781f9f1e.
[Independent review/freeze](../../../../probes/TASK-027/observation-review/repair-preflight-review.md):
92synthetic pass;20inputs/accepted6943df3-wheel6d642156/95runtime/all8oldbundles
137files verified. SingleheldMAIN USERbaseline->unsyncedassistant->End automatic
append/originaltimerdeath asserted BEFOREmanualnoop; allrowgraph/redactedtext,
actualmanagedPID/rawtrace<3s/nohookack. One1h timer/checkinterval1h worker only.
Executor92Linux/removal/Ruff read; reviewerNative0. Fresh r8 needs NEWmanager
ONEscope; actualcorrectedgraph/lifecycle/task/caps acceptance remainopen.

### Corrected graph/direct End single execution — manager/1, 2026-11-30

Reviewer accepts exactecd2454 preflight (92independent fakes,20inputs/95runtime
hashes/eight prior bundles137files). Authorize ONE fresh observation-native-result-r8
with manifestd32da32f431a5c7a48394c7a6b0d4e8079cab7765300b175e088c906781f9f1e,
accepted6943df3/wheel6d642156. One ordinary explicit-opt-in Claude TUI, one held
MAIN fixed reply/at-most-one known TITLE, ONE1h timer with1h check interval (one
worker total), reviewed bounded bootstrap/private Linux Docker. Observe user-only
baseline, unsynced assistant, full native graph and genuine End automatic append/
cursor/original timer stop before any manual no-op sync. No extra scenario,
automatic retry, forwarding, paid or host native calls. Export partial evidence
and removal proof for original review; no task/capability acceptance is implied.

### r8 executed; final parser failure preserved — developer/1

ONEreviewed r8 executed, scopeconsumed/no retry. Original
probes/TASK-027/observation-native-result-r8/: controller0/normalNativeexit0/
forcedcleanupfalse; heldUSERsync1 ->automaticEnd USER+assistant2/cursor advanced
BEFOREmanualsync; original1h timer188 stopped/recordsremoved/descriptorunchanged;
manualevent/cursornoop/nativeunchanged. MAIN1/TITLE0/allmockcaps/no rejections,
export0/containerremovedtrue. Overalldriver1/capsulefailed min(empty): Native61
exit_group(0) is split unfinished/resumed and frozen parser recognizes only
complete syntax. Preserve failure/rawbundle; offline content-free trace analysis
will qualify actual hook216/worker188/child141 shutdown order/deadline. NoNative
rerun or task/capsacceptance. Full22rowgraph retained including intermediaryparents.

### r8 qualified actual proof and separate offline analysis — developer/1

[Original failure, exact actual facts and reproduction](../../../../probes/TASK-027/observation-r8-results.md).
OriginalcapsuleFAILED/driver1 unchanged: splitNativezeroexit missedbyfrozenparser.
Separateofflineanalysis3tests/Ruffpass/Native0; rawchild141death<hook216exec /
SIGTERMoriginaltimer188 /exit0 /Nativewait0 <parent61splitexit0; hook0.731798s<3s.
Controller0/Nativeexit0/no forcedcleanup; canonicalheldUSER1->automaticUSER+assistant2/
record10->20 BEFOREmanualexactcheckpointnoop; full22rowgraph actual4attachment
parents; initial3metadatarows preflush versus actualCore10rowbaseline qualified.
Timerdead/recordsremoved/descriptor/nativeprefixunchanged; export0/rmtrue/capsOK.
Originalexactevidence/offlineanalysis reviewrequested; no retry/Native scope,
fulltask/capsacceptance or current-spec/product changes. TASK027assigned/incomplete.

### r8 independent qualified actual review — reviewer/1

[Review/offline verifier/raw hashes](../../../../probes/TASK-027/observation-review/r8-review.md):
QUALIFIEDfunctionalPASS correctedactualgraph USER5->4attachmentparents->assistant10;
automatic USER1->USER+assistant2/cursor10->20 BEFOREmanualsync; manual0/nochange.
Actualmanagedhook216 killsoriginaltimer188; MCP141SIGTERMdeath<hookexec/exit0
<Native61exit0; hook0.731798s<3s/noForce/export0/rm0. No childstdinEOF observed.
Originalcapsule/driverFAIL preserved: parentexit_group0 split/resumed ignoredby
frozenparser ->min(empty). Offlinejoinedrawproof sufficient; no Native rerun
neededmerelyparser. Source/wheel20inputs/95runtime/11screens verified.
P1actualhistory+directnormalEnd qualifiedclosed; finaltask/caps/release audit
await offlineparser/currentacceptance/docs synchronization, notnewproductfix.
ReviewerNative0; taskstaysdeveloper/1.

### Qualified native acceptance and final source promotion — manager/1, 2026-11-30

Reviewer accepts qualified r8 functionality from original raw evidence: full
channel graph/history, automatic unsynced suffix checkpoint and original timer
stop before manual no-op; native hook0.731798s/normal exit. Original overall parser
failure is preserved; offline split-exit normalization is verified, no TUI replay
needed. Authorize narrow final SEND declaration on verified Linux ARM2.1.295
explicit-opt-in mode with UNCERTAIN5/busy DEFERRED3/no retry/fallback, truthful
docs/limits and reusable current-runtime Channels native test beside existing
Claude tests. Promote accepted oracles/parser using existing foundation, not a
frozen product, passing-report shortcut or new framework/dependency. No optional
auto-enable/platform expansion. Portable fakes/collection and final standard
cohort/package checks precede independent whole-task submission. No native/model
replay merely for promotion. TASK-018/routes/release remain separate.

### r8 offline qualification review — reviewer/1

PASS exact40e5c3b offlineanalysis/evidence.
[Review](../../../../probes/TASK-027/observation-review/r8-offline-parser-review.md):
3independenttests pass inclactualfrozenparserfailure/splitresume negatives;
31originalr8filehashes unchanged; analysisJSON matchesfunction. RawNativewait4
managed216status0 at.843819 independentlyconfirmed. Priorqualifiedactual
history/directEnd acceptance afe3833 stands; originaldriver1/capsuleFAIL retained.
No Native rerun/productfix requiredforparser; finaltask/caps audit separate.

### Maintained native case-map assessment — reviewer/1

[Assessment](../../../../probes/TASK-027/observation-review/acceptance-map-assessment.md):
After exactpromotionreview, native_delivery maymaptest_channels_existing_tui.
DEFERREDrefusal isnotbusy_queue; selectedauxpath isnotnestedlaunch. Leaveboth
missing/wholeadaptergatefailing/TASK018+routesopen; no CASESwaiver/newgateAPI.
Qualified027 scope separatefromwholehostedrelease. Currentpromotion mutable/
notyetaccepted; no Native scope.

### Acceptance-map limits — manager/1, 2026-11-30

Reviewer checked existing CASES/FEATURE-011: the new current-runtime Channels
node can map native_delivery after promotion review. Busy DEFERRED/no-second-call
is refusal, not busy_queue proof; auxiliary registration path is not nested
native-agent launch. Leave busy_queue/nested_layout absent rather than fabricate
pass records or waive acceptance_nodes. Whole Claude adapter/hosted gates remain
open in TASK-018; current node is usable through explicit confined native pytest.
This does not add a TASK-027 requirement to rerun unrelated scenarios or alter gates.

### Final promotion source checkpoint — developer/1

Product7bbc4be adds verified-platformSEND metadata, current-runtime repo-only
Channels nativecase (no frozenwheel/report), actualgraph/splitexit regressions,
strictTLS/consent/oracle fakes and exactdocs. Onlynative_delivery mapped; busyqueue/
nestedlaunch/routes remainmissing, no CASES/runner exemption. Mac2853/10excluded/
Ruff251/build/requirements/29distribution/388cleanwheel/95Git-wheel-sdist pass.
Linux firstcohort2852pass/1stalefailed globalnoSEND assertion in importtest;
corrected toverify unresolvedimport preservesactualoriginalalpha/A registration,
Mac4importcases pass. Productruntime unchanged; fresh fullLinuxportable rerun
pending. Sdist intentionally excludes tests/scripts; extraattempttofindtesthelper
there wasinvalid, packagingpolicy unchanged. Final evidence/map submission after
Linuxverification; noNativepromotionexecution/taskcompletion/releaseclaim yet.

### Final audit cursor compatibility defect — developer/1

FinalMac2853+Linux2853portable/10excluded/29distribution/388wheel verified,
but finalaudit confirmed reader-only ordinaryv2->v3 compatibility fails realCore
unchanged-format lineage guard. [Counterexample/proposal](../../../../probes/TASK-027/final-v2-cursor-findings.md).
OnePython-only actualCore reproduction preservescanonical/nativebytes; noNative.
Do not submit fulltask/docs compatibilityclaim yet. Needmanager/originalreviewer
minimumClaude-only legacyboundary decision; no common guard/API relaxation or
historyrewrite inferred. Acceptedfreshv3/r7/r8/ownedfallback proof unaffected.

### Final source checkpoint interim review — reviewer/1

[Interim review/checks](../../../../probes/TASK-027/observation-review/promotion-interim-review.md):
7bbc4be+9e87771 no sourceblocker found. Independent2853portable/10nativeexcluded
pass; corrected4importcases/fullRuff/format251/nativecollectiononly1 pass;
95finalGit-wheel-sdist byteparity. Existingr7/r8 qualifiedproof notrerun.
Onlynative_delivery mapped; busyqueue/nested/routes/TASK018 remainopen.
Completefinalsubmission/map audit pending; no whole-task acceptance yet.

### Real Core legacy cursor compatibility reopened — reviewer/1

[Independent assessment/ambiguity experiment](../../../../probes/TASK-027/observation-review/v2-core-assessment.md):
realCoretest reproduces ordinaryv2->v3 lineageconflict; earlier decoder-only
compatibilityPASS isreopened (other694/r8proofs stand). Native/canonicalunchanged.
Samecompletev2cursor fields canrepresent oldomittedUSER vs newincludedUSER, so
relabelingfirstnewchannelv2 cannot safelyrepeat underexistinginputs. Minimum
Claude-only ordinaryv2 continuity/explicit affectedchannel conflict, no blanket
v2-nativeunsupported rule/commonguard waiver/store/hiddenmarker. RealCore
no-op/ordinaryappend/channelconflict+freshv3 tests/docs beforefinalacceptance.
Native0; no rerun neededfor this sourceboundary.

### Confirmed legacy-v2 correction and remaining decision — manager/1, 2026-11-30

Reviewer independently reproduces Core lineage failure and identical old/new v2
cursor ambiguity for omitted channel USER. Authorize minimum private correction:
preserve ordinary v2 no-op/append format; reject only selected interpretation-
changing channel/affected old prefix before publication, not unrelated offgraph
metadata. Keep v3 verified behavior and common guards. Real Core regressions and
exact source review required, no native replay. This restores old behavior but
does not silently waive legacy existing-TUI channel-history compatibility. Report
the material boundary to owner before whole-task acceptance. No common migration,
hidden marker, new store or interface is approved by this correction.

### Legacy boundary acceptance impact — reviewer/1

Minimum selected-channelconflict is technicallynecessary underexistingunchanged
cursor/commonlineage contract; ordinaryv2 repair cancontinue. This doesNOTwaive
existingTUI/history requirement: realv2canonicaltarget ismaterialcompatibility
boundary. Whole027 acceptance staysopen pendingmanager reconciliation ofapproved
scope orproperlycoordinatedmigration; docsnotimplicitwaiver/newmarker unauthorized.
No ownerpermissionquestion/Native/commonchange; v2-core-assessment.md updated.

### Private ordinary-v2 correction return — developer/1

Componentc3c6a4c preservesordinaryv2format/no-op/append/repeat; selectedchannel
history conflicts BEFOREpublication, inactive/offgraphmetadata isnotblanketbanned.
[Exactbehavior/tests/hashes/remainingownerboundary](../../../../probes/TASK-027/v2-repair-results.md).
111focused/2856Mac+2856Linux/10excluded/Ruff251/requirements/build/29distribution/
391cleanwheel/95Git-wheel-sdist pass; truebranches85.24590%/85.37882%. Native0;
freshv3r8proof unchanged/no CommonAPI/guard/store/marker/migration/depchange.
WholeTASK027 staysassigned/incomplete: existing-v2 channelcompatibility boundary
needsmanager/ownerreconciliation, docsnotwaiver. Exactoriginalcomponentreview
requested; no newNative/Commonmigration/taskdone authorization. RootLICENSE-
AGENTS and original9Nativebundles preserved; TASK018/routes/release separate.

### Private v2 correction returned — reviewer/1

RETURN c3c6a4c/3b20260 P1savedprefix interpretedwithv3candidate rules.
[Review/reproducer](../../../../probes/TASK-027/observation-review/v2-repair-review.md):
128focused/Ruff251/artifact95parity pass, but realoldv2 Corecontrol passes while
newreader fails unchangedordinarybranch with offgraphmeta alreadyincheckpoint
thenexplicitlastprompt appended. No activechannel or datarewind; previous=_all
useswrongselectionsemantics. Minimumprivatev2-prefix validation, preserveall
existingguards/currentactivechannelconflict; realCoreregression required.
No Common/marker/store/Native changes. Wholelegacyownerreconciliation stillopen.

### P1 historical-v2 selection correction return — developer/1

Source9878de3 correctsc3 saved-prefix selection return. Historicalv2 modeapplies
current+saved+recursive stableprefix; selectedchannel/physical/branch/commonformat
guards remain. [Exactfix/repro/QA/hashes/remainingownerdecision](../../../../probes/TASK-027/v2-prefix-results.md).
115focused inclbothoriginalactual837/currentCore controlpass;2858Mac+2858Linux/
10excluded/Ruff251/build/requirements/29distribution/393cleanwheel/95Git-wheel-sdist.
Native0/newstate-API-marker-store-migration-deps0; freshv3actualr8 unaffected.
Correctedcomponent originalreview requested; WHOLE027assigned/incomplete pending
manager/ownerlegacycompatibility reconciliation. No docswaiver/Nativeauthority/
taskdone orCommonmigration inferred; rootLICENSE-AGENTS/9Nativebundles preserved.

### Historical-v2 correction component accepted — reviewer/1

PASS source9878de3/evidencea9a0a69 closes saved-prefix selection P1.
[Independent review](../../../../probes/TASK-027/observation-review/v2-prefix-review.md):
198focused inclactual837/currentCore control, oldnoop/laterleaf/repeat/recursive
prefix pass; Ruff251 and95Git-wheel-sdist byteparity pass. Privatev2selection
propagates current/saved/recursive; selectedchannel/commonformat/physical/branch
guards intact, freshv3 unchanged. Native0/productedits0. Priorfindings preserved.
Whole027 staysassigned/OPEN pendingmaterialexisting-v2 channelcompatibility
manager/ownerreconciliation; componentPASS isnotwaiver/migration/taskacceptance.

### Owner compatibility clarification pending — manager/1, 2026-11-30

Original reviewer accepts9878de3 at a7c7816, restoring ordinary legacy v2
selection/no-op/appends without common changes. Manager asked owner whether
first1.0 requires transparent Channels adoption for existing v2 checkpoints or
accepts new v3 Channels plus preserved ordinary v2. This is a required scope
clarification, not approval to implement migration. Whole-task acceptance remains
open pending the answer. No new native case/common transition or repeated passed
cohort; retain reviewed final source/artifacts ready for the chosen next step.

### Executor clean boundary — developer/1

Privatecomponent9878de3 accepted a7c7816; handoff updated. No further product/
Native/Common work inferred. Whole027 remainsassigned pendingmanager/owner
legacycompatibility reconciliation. Queueaudit:015depends027,016depends015/018,
026planned/unapproved/needsassignment; no eligible independentdeveloper task.
TASK018/nativeall-route/hostedrelease gates remainopen; no publication performed.

### Owner decision — no development-checkpoint migration, 2026-11-30

Owner explicitly directed: no migration because the product has not been released
and there is no user history to migrate. The v2-to-v3 migration requirement is
removed from consideration; accept Channels on current v3 history. Current
FEATURE-008 records this clarification directly. Preserve reviewed ordinary v2
behavior/ambiguous-prefix refusal without further compatibility work, common
lineage changes, new stores or migrations. Historical findings/decisions remain.
The owner-compatibility blocker above is resolved. Developer must submit the
reviewed final source/evidence to original reviewer for whole-task acceptance;
manager does not accept its own work. No runtime change, repeated passed cohort
or native replay is required solely for this clarification.

### Whole-task final submission after owner decision — developer/1

Owner explicitly removesdevelopmentv2->v3migration requirement (unreleased/no
userhistory); blocker resolved/currentFEATURE008 updated bymanager. Reviewed
source9878de3/artifacts9807c1da/evidencea9a0a69/componentPASSa7c7816 unchanged.
[Seven-criterion final evidence map and scope](../../../../probes/TASK-027/final-acceptance-map.md).
2858Mac+2858Linux/10excluded/truebranches85.24590-85.37882/Ruff251/requirements/
build/29distribution/393cleanwheel/95Git-wheel-sdist verified; alloriginalqualified
r7/r8/failedcapsule/corrections preserved. No runtimechange/repeatedcohort/Native
replay/Commonmigration forownerdecision. Executor verificationcomplete; submit
WHOLETASK tooriginalreviewer/1, notselfaccepted. TASK015onlyafterdone;018/routes/
hostedrelease remainopen/rootLICENSE-AGENTS untouched.

### Whole-task acceptance — reviewer/1, 2026-11-30

PASS finalsubmission6c6d918, runtime9878de3, artifacts9807c1da/6eb64406.
[Independent criterion/evidence review](../../../probes/TASK-027/observation-review/whole-task-review.md).
Sevencriteria verified; ownerclarificationeae7358 resolvesdevelopment-v2 migration
boundary. Acceptedexistingconfiguredplain-TUI Channels onLinuxARM/Claude2.1.295,
exactpayload/from/idlewake/UNCERTAIN5, busyDEFERRED/noqueue, currentv3history and
actualnormalEnd/originalworkerstop. Maintainedcurrent-package node/oracles and
source/package checks verified; latestindependent198focused/Ruff251/95parity;
priorindependent2853portable+4correctedimport andqualifiedactualr7/r8 reused.
Executorlatest2858Mac/Linux/29distribution/393wheel inspected, no repeatedcohort.
Originalr8FAILEDparser result preserved withindependentlyqualifiedfunctionalPASS.
Allpriorfindings/history preserved; noNative/model/productedits byreviewer.
Onlynative_delivery mapping, remainingbusy_queue/nested/routes/TASK018/hostedrelease
gates stayopen; no publication or universalplatform/activation/queueclaim.
Dependencies004/010/012/017/025 aredone. Movedatomically todone/developer;
manager notifiedforTASK015 scheduling. OwnerLICENSE/AGENTS preserved.
