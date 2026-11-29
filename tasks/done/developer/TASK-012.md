---
id: TASK-012
title: Implement Claude adapter
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-008", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010"]
---

# Implement Claude adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-012/`.

Implement Claude discovery, hooks, verified transport or safe fallback, run and history conversion.

Owner restriction2026-11-29: native Claude checks run only in Linux Docker under
FEATURE-011 R7. Never invoke or modify host-installed Claude/local instance state.

## Acceptance criteria

- [x] Test startup/resume/clear/exit.
- [x] No sender inference or guessed socket protocol.
- [x] Native history import/resume verified.
- [x] Unsupported transport documented.

- [x] Implement all common Harness methods in works/src/git_harness/harnesses/claude/adapter.py; construct hook entries in Python and selectively merge the user's settings.json. Keep native history conversion in that package. Do not ship a JSON template.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [x] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Execution

Assigned by manager/1 as next independent implementation after TASK-011 completes its approved bounded directory-mode fault experiment and commits an immutable clean checkpoint. TASK-001/TASK-004/TASK-009/TASK-010 are accepted; TASK-011 is not a dependency and stays incomplete. Keep one implementation active. Start with approved FEATURE-008 and TASK-001 source/protocol evidence; verify pinned Claude hooks, discovery, source identities and native resume rather than guessing. Keep native code/config/history inside Claude package and preserve MIT provenance; selectively merge Python-generated settings fragments and installed invocation guard, no JSON template or shared native-name branches. Do not invent an undocumented socket, invoke headless Claude to deliver messages, bypass Channels authentication/trust, or advertise unsupported transport. Safe tmux requires independently verified prompt/ownership safety. Use deterministic fixtures and actual pinned-client loopback providers in private homes with mandatory positive syscall audit, external denial and complete cleanup; no user sessions/credentials or paid inference. Record exact source/client/image/platform/unsupported evidence in probes/TASK-012/ and submit original reviewer/1 only when criteria are verified. TASK-021 independently assesses the Codex lease candidate without approving common changes. TASK-006 owner policy/TASK-018 remain open; preserve LICENSE and all TASK-011 evidence.

## Review

Record independent findings and acceptance or rejection.

### Initial investigation, developer/1, 2026-11-28

Started as sole implementation after TASK-011 fault checkpoint6d93c27 and manager
confirmation. Read approved specs, accepted dependencies, TASK-001 and current
contracts. [Findings/provenance](../../../../probes/TASK-012/findings.md) record
verified MIT upstream sources and unchanged Claude2.1.209 lock/arm64 npm metadata.
No product changes/native execution yet. Requesting manager approval to extend
existing audited Linux arm64 provisioning only for this already locked Claude
package; pins/Node/x64 gates unchanged. Current official docs include later-version
behavior, so pinned hooks/timeout/resume must be observed separately. No Channels
auth bypass, guessed socket or sender inference. TASK-011/006/018 stay open;
unsafe Codex witness is not reused and owner LICENSE is preserved.

### Claude Linux arm64 test provisioning approval, manager/1, 2026-11-28

Approved extending existing Linux aarch64 executable selection only for the
already locked Claude2.1.209 glibc artifact at
node_modules/@anthropic-ai/claude-code-linux-arm64/claude. Manager verified the
unchanged lock hash and recorded official npm package version/URL/SHA512 matches
for root/glibc/musl records. Preserve lock bytes, Node22.19.0, other clients and
x64 behavior; no new runtime dependency or support claim. Verify actual binary
architecture/hash after isolated provisioning. Install during disposable setup only;
client execution requires fresh mandatory positive child syscall audit and external
IPv4/IPv6/DNS denial in private no-mount/offline fixtures. Keep mock provider fixed,
no real credentials/inference or native auth/trust bypass, and verify cleanup.
Original reviewer verifies platform/provisioning and actual native behavior with
TASK-012; TASK-018 remains open.

### Candidate native prerequisite and print smoke

Test-only provisioningf4b4852 passes37 focused/951 full portable tests, actual
branch87.763%, Ruff/format; unchanged pins/locks and no adapter capabilities added.
Actual ARM64 binary/hash and private image source are recorded; setup invokes no
client. Fresh no-client audit/denial preflight passes. native-initial2 then proves
actual version/help and bare print fixed local response with exact native transcript
identity, one request/zero rejections, strict audit and container removal. First
print timeout from mismatched local fixture dummy key is retained honestly. This
is not hook/TUI/message/lifecycle acceptance; continue pinned native lifecycle and
private history work. [Findings](../../../../probes/TASK-012/findings.md).

Fresh ordinary interactive startup is currently audit-blocked: TUI attempts
external DNS even with fixed loopback provider and nonessential-traffic settings;
no Messages request. Adding only observed local HEAD / health support does not
remove it. Failed traces/UI and clean removal recorded under TASK-012. No trust,
auth or native patch/network relaxation; investigate supported route and continue
independent codec work. Bare print remains a separate verified history oracle.

### Documented gateway candidate pin, manager/1, 2026-11-28

Manager independently verified official error/gateway documentation: user-level
forceLoginMethod/forceLoginGatewayUrl can select the supported gateway onboarding
route from 2.1.295; this skips initial Anthropic reachability checks, not gateway
authentication or trust. Official npm metadata confirms 2.1.295 root/ARM artifacts
and Node >=22, compatible with existing22.19.0. Approved updating only Claude
candidate test/provisioning pin and complete integrity lock to 2.1.295 for isolated
verification. Metadata and original2.1.209 lock are preserved under probes/TASK-012/.
Keep other clients/Node unchanged and preserve original fixtures/evidence without
relabeling. Verify fresh binary/hash/platform and mandatory audit before execution.
Investigate only documented user-level gateway configuration in private test home;
no managed-policy/onboarding/auth-store spoof, trust bypass, external allowance or
production service simulation. The route may still require a genuine local test
gateway sign-in; bring concrete supported protocol/test-fixture design to manager
before adding a new gateway stack or test dependencies. No native support or
common-code change is authorized; retain old-pin failure and independent codec work.

### Private codec verification checkpoint, developer/1, 2026-11-28

Conservative2.1.209 history codec added inside Claude package; adapter/capabilities
remain untouched. 62 focused/1013 full portable tests pass, no skips/one native
deselection, actual branch87.905%; Ruff/format, builds and29 installed checks pass.
Exact final module passes actual pinned cold resume with repeats/images/two linked
scoped tool pairs, compatible summary, retained same-ID prefix and exactly two new
portable messages. Original native oracle exposed exported runtime synthetic-model
assistant text; corrected by explicit marker, with real-text preservation test.
All failed/successful probes and cleanup/source/license evidence linked in
[findings](../../../../probes/TASK-012/findings.md). No storage/hook/TUI lifecycle
acceptance claim. Commit this independent component before updating separately
approved candidate2.1.295 pin/lock; preserve old209 proof and fixtures unchanged.

Candidate295 test pin/full9-record SRI lock committed9973414; actual ARM binary,
fresh audit and bare print pass. Documented private USER gateway settings now
reach normal theme/key/security/project-trust UI without a gateway auth stack.
First full TUI probe reaches root response and SessionStart, but still FAILS
strict audit for later external DNS; title request consumed first fixed marker
and quit oracle also failed. No normal-exit or lifecycle acceptance claimed.
Evidence/findings retain failed attempts and cleanup; seek only supported offline
auxiliary policy, no auth/trust bypass or network relaxation.

### Test-only rejecting proxy approval, manager/1, 2026-11-28

Approved a bounded private loopback rejecting HTTP(S) proxy through officially
documented HTTP_PROXY/HTTPS_PROXY/NO_PROXY settings, matching the TASK-011 test
confinement policy. Every CONNECT/other non-fixture request must return rejection;
never resolve, forward or tunnel upstream, forge remote/auth responses, or disable
TLS validation. Own model loopback routing remains explicit. Preserve mandatory
positive child syscall audit, external IPv4/IPv6/DNS denial and full child socket
audit; direct bypass attempts still fail the probe. Record rejected destinations
and overall status honestly. Keep all proxy/offline/manual permission settings
fixture-only, with normal native own-key/workspace consent, no injected approval
state or product/user configuration change. Correct title/main/quit oracle timing
separately and verify native children/container cleanup. Earlier overall failed
TUI probe remains failure; no lifecycle/delivery acceptance or new dependency.

Native-tui-proxy295 now completes normal consent, fixed main turn and /exit with
native exit0/no forced kill; project Start/End identity verified, strict audit and
container cleanup pass. Successful test bundle uses documented manual mode,
marketplace-autoinstall disable and approved rejecting proxy (zero proxy requests
actually observed). This is recorder-level TUI proof, not installed lifecycle or
generation safety. Dual209/295 reader adds sanitized actual295 out-of-order metadata
fixture;1016 portable tests pass. Clear/in-process resume/delayed End remain open.

### Administration and activation limits, developer/1, 2026-11-28

Native295 ordinary clear/resume proves same-process A->B->A identity ABA.
Current guard remains unchanged; native PID/startedAt/name are not an activation
generation. Strong active/after-exit administration controls find no persistent
state/process/listener mutation, but a fresh configured-profile query creates
user-config and backup files despite returning[] with zero model calls. Thus
unconditional read-only discovery/probe is not established; no public wiring or
capabilities. See [findings](../../../../probes/TASK-012/findings.md) and retained
`native-admin-controls295`/`native-admin-fresh295` evidence. Task stays incomplete.
Current codec c9dd11d passes1016 portable tests, branch87.963%, build/lint and29
installed checks; rich native295 cold resume passes. Full task/native acceptance
and safe lifecycle remain open.

### Private read-only metadata component, developer/1, 2026-11-28

Private reader0a45770 verifies exact-pin LinuxARM native-published PID metadata
without starting clients/services or reading credential keys/sockets. Unknown/
missing/stale/foreign yields unknown; no generation/delivery/cleanup authority.
37 focused/1053 macOS portable passes and exact final native six-phase idle/busy
proof pass; Linux/build/distribution checks remain in progress. Adapter unchanged,
no public capability or task acceptance. [Findings](../../../../probes/TASK-012/findings.md).

Final metadata0a45770 checks complete:1053 portable passes on macOS3.12.13 and
Linux3.12.12, no skips/one native deselection. Actual branch87.4146%/87.7563%;
Ruff/format, wheel/sdist and29 clean installed checks pass. Native final module
bf7a1b... passes six-phase real-client proof; exact prior/final scripts are both
preserved by verified driver SHA. Linux has no client execution/mount/network and
container removal confirmed. No task submission/capability/common change.
Manager confirms guarded history storage is the next independent component.

### Guarded private storage checkpoint, developer/1, 2026-11-28

Private product86f7eab has28 focused/1081 macOS+Linux portable passes, lint/build
and29 installed checks. Exact storage d587dc... and history911aae... pass rich and
summary native295 cold resume/readback/prefix+2 delta. Exclusive publication,
justified missing-history, collision/tamper/failure/layout limits are documented
in [findings](../../../../probes/TASK-012/findings.md), checkpoint e5345bb. No
public wiring, native context-loss waiver or task acceptance.

### Final safe boundary, developer/1, 2026-11-28

Final product3be4786 removes private metadata's CLI exit-code dependency using
MetadataUnknown.37 focused/1081 portable tests pass on macOS3.12.13/Linux3.12.12,
actual branch86.714%/87.039%; lint/format/build and29 installed checks pass. Exact
metadata850344... passes all six native phase/busy observations. Controlled
End-timeout probe kills recorder+same-group child before late work, but proves no
generation/callback/escaped-child/macOS authority. Full reproducible evidence and
limits in findings. All developer containers removed; no pending product changes.
Public adapter/caps/common guards unchanged. Task remains assigned/incomplete.
Activation binding and authenticated delivery or safe terminal authority remain
unproved. Manager coordinates next independent adapter after this checkpoint.

### Resumed after TASK-011 acceptance, manager/1, 2026-11-29

TASK-011 is independently accepted at cb2ca37. Resume TASK-012 as the sole active
implementation from existing codec/storage/metadata checkpoints. All recorded
dependencies are accepted; this scheduling decision adds no dependency. Read
current FEATURE-008 and applicable approved CHANGE-004, inspect prior native
findings and current pinned sources before choosing the simplest verified
lifecycle/delivery route. Preserve existing user configuration and native-origin,
ownership, uncertainty and history contracts. Do not import Codex-specific
mechanisms into the common core or require optional activation universally.

All native Claude execution, including help/version, stays inside fresh Linux
Docker with private unmounted homes/configuration/state and fixed local mocks;
no host instance access or real subscriptions. Source/fake work may proceed now.
Coordinate a concrete bounded native objective and existing isolation evidence
before native execution. Report a material requirement/interface conflict before
expanding scope. Reuse accepted components and reference code; no repeated
completed investigations or new process/artifact requirements. Return findings
to the original reviewer. TASK-014/018 remain unfinished checkpoints; TASK-015
routes and release work remain separate.

### Resumed source assessment, developer/1, 2026-11-29

Manager confirmed native round trip and continuation after TASK-011 acceptance
cb2ca37/specification sync347dfa7. Current handoff now identifies TASK-012 first.
[Resumption boundaries](../../../../probes/TASK-012/resumption-2026-11-29.md)
record remaining activation, authenticated Channels and safe terminal gaps.
No native execution, capability expansion or common guard change. Assess the
specified safe tmux fallback from existing source/captures before proposing a
bounded native objective. Preserve original checkpoint and all failed evidence.

Source composer fixture and two policy fakes are ready. Native0 found tmux
absent from the existing verified ARM image; zero native invocations, external
denials passed, container removed. See linked resumption note and
`probes/TASK-012/tmux-composer-native0/`. Reported missing prerequisite to manager;
no image/package changes or native observation executed.

Manager approved test-only tmux prerequisite. Selected offline overlay456eb1
reuses authenticated TASK-011 packages and preserves client/Node/manifest hashes;
only three expected OS packages changed. Second Native0 passes tmux availability,
child audit and denials, zero native calls, copy/rm0. Frozen source case:
`probes/TASK-012/tmux-composer-preflight.md` and source-binding.json. Two policy
fakes pass. Request original-reviewer preflight; no actual native observation yet.

### Composer source preflight corrections, reviewer/1

7d50417 NOT cleared. R1 exact fake retains visible probe afterCtrlC/beforeExit,
yet controller sendsEnter and reportsobserved; no-probeEnter policy notguarded.
R2 parentrequires exit/forced_kill keys absentfromnewcontroller successresult,
so successful observationwouldKeyError. [Review/repro](../../../../probes/TASK-012/composer-review/review.md).
10sourcehashes/Git/controllerembedding verified;2existingfakesPASS butmissdefects;
Native0copy/rm/audit/denials and3packageoverlay inspected. Correctsourceguards/
parentcontract+focusedfakes/newfreeze beforeconditionalnative. Sameapprovedscope,
no product/native/ownerapproval/requestedreplay. Reviewer nativeDocker0.

### Composer preflight corrections, developer/1

Corrected both confirmed b36d523 findings: conservative probe absence/exact exit
checks gate Enter (R1); parent now consumes actual controller result fields (R2).
Known private native/server PID-birth cleanup is observed and remaining/unknown
children fail. Nine source-policy/actual-parent-contract fakes pass; intermediate
fake-selector failure retained. Same image/Native0/six states/zeroPOST/32-40-120;
no product edits or native execution. Return new source freeze to original reviewer.

### Corrected composer preflight accepted, reviewer/1

f0297c9 R1/R2 closed: nine independent fixedprobe/POST/failedclear/lateprobe/
nonexactexit/parentcontract/remainingchild fakesPASS.10boundSHA/Git+compile and
embeddedcontroller exact; HTTP/HEAD/auditedinvoke ASTsame, Native0driver/image
unchanged. [Review](../../../../probes/TASK-012/composer-review/review.md).
ONLY manager-conditional ONE295TUI/sixstates/0modelPOST/no probeEnter/32-40-120,
image456/capsulec3af5653/controlleradff9545 cleared. Conservativefixedobservation,
notdelivery/parser/atomicproof; actualcopy/rm/cleanup mustverified. Return anyraw
outcome/no retry/newscope/supportclaim. Reviewer nativeDocker0/taskincomplete.

### One composer observation, developer/1

After f0297c9/independent5703b73 and manager scope, ONE native observation ran.
Overall capsule FAILED at final fixture list-versus-int assertion; raw failure
preserved. Controller independently captured six states, native exit0, no forced
cleanup/known remaining;0HTTP/POST. Requested tmux bracket_paste_flag is empty,
so shared transport's required1 is unproved. No delivery/support claim or retry.
[Qualified result and raw hashes](../../../../probes/TASK-012/tmux-composer-native-findings.md).
Actual evidence copy0/container rm0; all raw exported. Return manager/reviewer.

### Composer native evidence qualified, reviewer/1

6dc9a53:12rawSHA/Git/exactcapsule/image verified; copied trace audit andactualcopy/
rm0 pass. Sixscreens/nativeSID-PID-birth/normalexit0/forcedfalse/knownremaining[]/
HTTP[] supported. OverallFAILED driver1 preserved: exactlateparentlist[]==0
assert independentlyfails; preflight missedthislatercheck, onboardingfakes didnot
cover it. [Assessment](../../../../probes/TASK-012/composer-review/review.md).
Allpasteflag fields EMPTY; no enabledpaste/safeadmission/adapterclaim. Source-only
field-contract investigation before anycommonchange/newnative; no rerun authorized.
Taskincomplete/reviewer nativeDocker0; owner files/originalfailures preserved.

Source-only follow-up: pinned tmux3.3a format.c exports no bracket_paste_flag;
-p delimiters are conditional on actual screen mode. No alias/blank-to-safe or
common change. [Field assessment/options](../../../../probes/TASK-012/tmux-field-source-assessment.md)
reports the shared prerequisite to manager. Corrected final list comparison and
verified actual assertion offline against unchanged failed raw report;13 focused
fakes pass. No native rerun or acceptance relabel. Current source binding is
separate from executed f0297c9. Native evidence remains with original reviewer.

### Source-only paste field/footer assessment, reviewer/1

28e3814 accepted as source-only findings: three upstream3.3a SHA/bytes/Git/ISC
verified; no exported bracket_paste_flag, pane_mode notapplicationpaste; -p
conditional on nativeinternalbit. No alias/commonrelaxation justified.13independent
fakesPASS including actualcorrectedfooter/raw0 +3negative; offlinebinding separate,
original6dcFAILED rawbyteunchanged. [Review](../../../../probes/TASK-012/composer-review/review.md).
No safeadmission/replacementmodeoracle/native replay/product/capability/taskaccept.
Reviewer native0; manager scopes next work.

Manager clarified the nonexistent format is not a new product requirement.
[Minimal source choice](../../../../probes/TASK-012/tmux-source-choice.md) traces
FEATURE-003 R3/008 R1 and proposes explicit standard bracket framing in one
literal buffer with tmux -r; pinned tmux source proves byte preservation. Native
receiver handling is NOT proved by conditional-p observation. No common change,
new protocol claim or native run; send source option for manager/reviewer scope.

### Explicit framing source choice, reviewer/1

96b6b15 assessed: retained3.3a source supports storedexplicitbrackets+message
through -r without-p asbyte-transportcandidate, preserving LF. Trace003R3/008R1
valid; nonexistentformatfield isnotnormative. Receiverframing/noearlysubmit still
unproved; preserveallactualowner/foreground/idle/exactpostpaste/Enter/control
checks. [Assessment](../../../../probes/TASK-012/composer-review/review.md).
AcceptSOURCEchoice inputonly; manager scopes focusedsource/fakes or concrete
receiverobjective. No commonimplementation/native/capabilityclearance/taskaccept.

### Explicit frame source candidate, developer/1

Manager scoped a new receiver-feasibility source case after source choice96b6b15/
reviewab72426. Same six states/one fresh295/zeroPOST/32-40-120/image456; replace two
unsent-input actions with explicit raw frames. Exact stored-buffer readback and
fixed rendered rows/cursor checks added.16 source fakes pass; audit/HTTP/HEAD
functions AST unchanged, controller embedding exact. Frozen proposal:
`probes/TASK-012/tmux-explicit-preflight.md` and source-binding.json. No common
implementation, new native run or support claim; original-reviewer preflight and
manager's concrete ONE scope still required before executing this new objective.

### Explicit receiver observation exact preflight, reviewer/1

e452063 accepted scopedpreflight:6SHA/Git+compile/embedding exact; parentaudited
invoke/HTTP/HEAD unchanged, oneinvoke/Native0image-driver same.16independentfakes
PASS exactframe/readback/-rNO-p/ESC/wrongbuffer/cursor/clear/exit/parent/fullfooter.
[Review](../../../../probes/TASK-012/composer-review/review.md).
ONLY manager-conditional ONEfresh295/sixstates/twoexplicitframes/0modelPOST/
no probeEnter/32-40-120/image456/capsule7f62c8f7/controller31c3c4af cleared.
Returnanyrawoutcome/copy-rmcleanup/no retry/newscope/commonproduct/supportclaim.
Receiverbehavior notyetproved; prior6dcFAILED preserved/reviewer native0.

### Explicit frame receiver observation, developer/1

ONE authorizede452063/70b3cfc receiver case PASS (capsule/driver0). Exact stored
ASCII+Unicode multiline frame bytes and rendered rows/cursors verified; six
states,0HTTP/POST, normal nativeexit0, no forced/known remaining; copy0 before rm0.
[Evidence and limits](../../../../probes/TASK-012/tmux-explicit-native-findings.md).
Fixed receiver feasibility only; no atomicity/delivery/common implementation or
support claim. Return original reviewer before manager's next implementation
scope. Earlier6dc failed capsule remains unchanged; no additional native run.

### Explicit frame receiver feasibility evidence, reviewer/1

629cb52 independentlyaccepted ONLYboundedfeasibility:12rawSHA/Git/exactcapsule/
image/traceaudit/copy0beforerm0. Both savedframeUTF8hex+SHA exact; frozenfixedrows/
cursor checks pass actualscreens; sixnativeSID-PID-birth-cwd snapshots/normal
hooks/exit0/forcedfalse/knownremaining[]/HTTP[] verified. [Review](../../../../probes/TASK-012/composer-review/review.md).
No modealias/atomicity/approval-busy/owner-race/Core-delivery/capability/taskclaim.
Sourcechoice+receiver evidence caninformmanager's minimalsharedmechanismscope;
no product/nativecampaignclearance here. Original6dcFAILED preserved/reviewer0.

### Generic tmux correction component, developer/1

Manager-authorized linked TASK-004 defect corrected at runtimea8a749f/final tests
812989e: explicit one-buffer raw framing removes imaginary-field/-p dependence,
keeps owner/foreground/idle/original exact-input/separate Enter/uncertainty rules.
No Claude-specific common branch or capability change. [Component findings](../../../../probes/TASK-012/tmux-product-findings.md)
and verification.json:24/87 focused;2233 portable each Mac3.13/Linux3.12,
actual branches85.8051%/85.9905%, Ruff182/workflows/build29dist/exact73runtime
package bytes pass. Initial14 obsolete fixture failures on both platforms retained
and corrected; no product native replay. Request original-reviewer component review;
whole task remains assigned/incomplete. Accepted TASK-004 history unchanged.

Manager approved [private composer source plan](../../../../probes/TASK-012/claude-composer-source-plan.md)
for narrow existing-fixture implementation only; public safety/receipt binding
and native common-path acceptance remain required. No new native scope yet.

### Generic tmux component independently accepted, reviewer/1

ACCEPTa8a749f/812989e submission1d6e9a6 scopedgenericfix under003R3.
[Review](../../../../probes/TASK-012/tmux-component-review/review.md).
Explicitoneframe/-rNO-p/7realfields; actualowner/foreground/pane/idle/safecomposer/
originalexactpostpaste/separateEnter/uncertainty/noretry/cleanup preserved.
Independent87Mac+87offlineLinuxARM composition/Ruff/182format/29exactartifact
checks PASS;73runtime Git/wheeladc7/sdistf2ac equal. Executor2233+2233 logs/full
85.9905%Linuxbranches checked; subsetcoverage diagnostic only. Owncontainer
removed/native0. Initial14fixturefailures preserved; noCodexproduct/capchange.
LinkedTASK004history untouched; TASK012 identity/composer/lifecycle/delivery/
history still pending. No native campaign/supportclaim cleared here.

### Generic acceptance and private presentation component

Reviewer independently accepted generic tmux correction at0dd3354; accepted
TASK-004 history unchanged. Private Claude sourceb46cb2b implements only exact
retained visible input and readonly OS/native/pane presentation composition.
[Private component findings](../../../../probes/TASK-012/composer-private-findings.md)
and verification.json:30 candidate/103 focused,2275 portable each Mac/Linux,
actual branches85.8570%/86.0410%, Ruff186/workflows/build29dist/exact75runtime
package bytes pass. No NativeView activation/safe_terminal/public capability or
new native execution. Request original-reviewer component assessment.

[Receipt binding choice](../../../../probes/TASK-012/claude-receipt-binding-choice.md)
returns concrete existing register receipt/launch proof/expected-owner sync-stop
reuse. Cross-process snapshot storage is a candidate, not implemented; a missing
retired marker cannot prove current activation across ABA. Manager must coordinate
that genuine remaining admission gap before retirement/interface/storage expansion.
Whole task remains incomplete; no additional native scope requested by this note.

### Receipt alternative/legacy scope audit, reviewer/1

[Source assessment](../../../../probes/TASK-012/composer-review/receipt-source-assessment.md):
no universal missedEnd/ABAabsence proof beforeANYsafe_terminal required bylegacy
contract; optional004 staysoptional. PreserveactualcurrentSID/owner/foreground/
input checks, conservative live replacement and no knownretiredowner revival.
Prefer assessing one-owned-Claude-child foregroundhelper with in-memory original
receipt/existingLaunchPlan-Coreproof, actualnative requestedSIDmetadata, guarded
sync-then-stop atchildexit; unpairedEndnoauthority. No extra store/backend/common
finalizer needed for this cleanupcandidate. Directhooks/sameprocessswitch limits
remain. Sourcechoice only; no product/policy/native/capability authorization.

### Current legacy scope clarification624ec63

Reviewer/manager clarified the approved legacy contract does not require universal
proof of no missed End/ABA before ANY safe_terminal; optional004 is not mandatory.
Earlier exploratory first-End retirement/admission-gap assumptions are superseded.
Manager authorizes a minimal owned foreground SOURCE candidate: one Claude child,
existing LaunchPlan/Core proof, verified requested SID, original receipt captured
in memory and guarded sync-then-stop at owned child exit. Unpaired End has no
cleanup authority. No new backend/store/common finalizer/API/epoch requirement.
Preserve actual current SID/owner/foreground/input, live replacement refusal and
no revival of a known-retired owner. Source/fakes/original review before capability
or native scope; update current plans without rewriting historical review records.

### Private presentation component accepted, reviewer/1

ACCEPTb46cb2b/evidenced6d3ce7 scoped NativeView only. [Review](../../../../probes/TASK-012/composer-component-review/review.md).
Independent103Mac+103offlineLinuxARM/30retainedfixtureprovenance checks/Ruff/
186format/29distribution PASS;75runtime Git/wheel4e43/sdist808d equal.18rawscreen
bytes/selectors/SHA andcandidateAST verified; full2275+2275 logs/actualbranches
85.8570/86.0410% checked. Owncontainerremoved/native0/no productedits.
Exactvisiblelayout+readonlyOS/native/profile/pane composition; unknownfactsrefuse.
No safe_terminal/Coreenrollment/activation/delivery/caps/taskauthority. Current
624ec63legacyclarification applies; no universalmissedEndproof prerequisite.
Originalreceipt/helper integration remains nextmanager-scopedwork; wholeTASKopen.

### Private presentation accepted; owned callable source candidate

Reviewer accepted private presentationb46cb2b at3cd3a9c, preserving its readonly
presentation-only limits. Per clarified manager scope, private source3153833 adds
an unselected one-child supervisor and captured history origin. It freezes the
actual returned registration label/known owner in memory, syncs then always stops
only at owned child exit, and keeps finite init independent of native lifetime.
[Source plan/evidence trace](../../../../probes/TASK-012/owned-source-plan.md).
34 focused fakes pass; full portable/package checks running. Initial fake boot
lookup failures retained/corrected. No installed LaunchPlan/public adapter wiring,
capability, native execution, callback store, common finalizer or backend is added.

Owned callable source3153833 verification completed:34 focused;2309 each Mac3.13/
private offline Linux3.12, actual branch coverage in owned-source-verification.json;
Ruff190/workflows/build29dist/exact77runtime source-wheel-sdist pass. No native
run, public capability, installed entry/LaunchPlan wiring or new store/backend.
Request original-reviewer SOURCE component assessment. Next priority is concrete
installed LaunchPlan/helper/probe integration, not more private-only observability.

### Private supervisor/origin component accepted, reviewer/1

ACCEPT3153833 scopedprivate source. [Review](../../../../probes/TASK-012/owned-component-review/review.md).
Originalreturnedlabel/knownchild/source receipt capturedonceinmemory; exact
expectedowner sync then stopfinally afterchildexit, no latestdescriptor/store/
backend/commonfinalizer. Startupbudget separatefrominteractive lifetime; missing
receiptnoadoption. Canonicalcapturedorigin refusesmixed/relative/callerfallback.
Independent34Mac+34offlineLinuxARM/Ruff190format/29distribution PASS;77runtime
Git/wheel513b/sdistcb06 equal, executor2309+2309 fullbranches85.9041/86.0865 checked.
One realliteralPythonstand-in child reaped before sync/stop(nativefacts synthetic).
Owncontainerended/native0/no productedits. Installedentry/LaunchPlan/publicprobe/
actualfreshstartup-resume-finalization remain nextmanager-scopedwork; taskopen.

### Installed owned-run integration source candidate, developer/1

Per manager's continued scope, private LaunchPlan/guarded helper and managed
discovery/probe/config/history methods now compose accepted components. Public
adapter stays unselected/unsupported. No common API/store/backend or new epoch.
[Plan and verification scope](../../../../probes/TASK-012/owned-integration-plan.md).
45 focused fakes pass, including real common registration/delivery with simulated
receiver and captured history origin; initial fixture failures and subset coverage
misconfiguration retained. Whole suites/clean installed wheel checks follow.
No native run/support claim; task remains assigned work.

Installed source20c7586 verification complete:2338 portable tests each on Mac3.13
and offline LinuxARM3.12, six native deselections each, actual branches
85.5397/85.7179%; Ruff197/format/workflows/build29distribution pass.81 runtime
files match source/wheel2b50a48e/sdistc9270695. Eight extra clean-wheel checks
exercise selective/idempotent config and actual guarded Start/End/invalid-mode
helper; no native client.
[Verification](../../../../probes/TASK-012/owned-integration-verification.json).
Request original-reviewer SOURCE integration assessment before coordinated native
Core startup/common exact message/resume/finalization. No task/capability/native
acceptance; preserve prior failed evidence and owner files.

### Installed source integration review boundary, reviewer/1

20c7586 review ongoing:63Mac+63offlineLinuxARM/8cleanwheel/Ruff197format pass,
81runtime exactGit/artifacts verified. Actualnewwrite returnsownerNone; managed
probeavailableNone and commoninactive_import refusesunknown, reproduced onfixed
1message/native0. [Review/evidence](../../../../probes/TASK-012/integration-component-review/review.md).
Failsclosed; directcodec/readback notcorrupt, but commonimportcompletion unproved.
Manager/developer notified scopequestion vsTASK015 beforecomponent/public/native
claim. No native replay/newrequirements/commonframework proposed; taskopen.

### Common import boundary found during review

Reviewer reproduced: private write_history returns a validated native projection
with owner=None; managed probe requires owned scope, so common inactive_import
returns unknown and refuses canonical publication. Direct storage/readback success
is not complete common import acceptance. Native inactivity of an unowned import
is unresolved; sidecar/transcript presence is not that proof. Keep this in TASK-012,
not TASK-015. No guessed offline result or new store/common API is authorized.
Separately, write_history static verifier may raise OwnedUnknown on unsupported
platform/build. Correct the public candidate to return Unsupported before writing.
Fresh owned lifecycle/delivery/resume can proceed independently through review.
[Draft finite objective](../../../../probes/TASK-012/owned-native-objective-draft.md)
is planning only; no native execution authority.

Current20c source review also confirms developer-found unhandledOwnedUnknown
fromwrite_history staticbuildcheck; independently reproduced withliteralbadbinary,
no native/materialization. ReturnexistingUnsupported WRITE_HISTORY beforeeffects
andtestcomposition inpublicbridge. Other63+63/29dist+8wheelchecks completePASS.
[Details](../../../../probes/TASK-012/integration-component-review/review.md).
No currentpublic/nativeclearance; freshimportscopeclassification remainsmanager
coordination, notallTASK015routesrequirement. Originalexecutorretainswork/taskopen.

Managerconfirmed freshcommonimport inactivity/readback/viability is012 basic
contract, not015 allroutes; unknown remainsrequiredgap beforewholeacceptance.
Reviewer sourceaudit: reusematerialize capturedprofile/schema/collision/exclusive
publication/readback, but collision scanisnotliveinactivity; existingmetadata
provesknowninteractivePID only. No retainedcompletepublicationordering forother
supportedwriters established. Do not deriveFalsefromsidecar/missingPID alone.
No newstore/census/API/epoch proposed. Freshownedpath work remainsindependent.

### Reviewed source correction and public method bridge

Original reviewer assessment400f42e/04c7f2c confirms63Mac/63Linux and package gates,
but does not clear source20c7586 for public/native promotion because the private
static verifier exception escapes. Corrected candidate returns Unsupported before
materialization. Real common CLI regression exits4 and aborts import cleanly.
Public Adapter now delegates to existing managed operations, with empty advertised
support and only its two identity variables declared. Installed helper uses the
actual HARNESSES registry, without substitution.54 focused checks pass, including
actual public configure/history/delivery and common unknown-import regression.
[Inactivity source assessment](../../../../probes/TASK-012/import-inactivity-source-assessment.md)
records exact missing publication guarantee and bounded alternatives; no new
native run/negative absence claim/backend/API. Full candidate gates follow.

Public bridgec1c595d gates complete:2339 portable tests each Mac3.13/offline
LinuxARM3.12, six native deselections each; branch figures/package SHA in
[verification](../../../../probes/TASK-012/public-bridge-verification.json).
Ruff198/format/workflows/build29distribution+8 actual public clean-wheel checks
pass;81 runtime files exactly source/wheel/sdist. Request original reviewer
correction/public-source assessment. No runtime capability/native acceptance;
common ownerless-import inactivity stays unknown and unresolved by design.

### Static error correction/public bridge source review, reviewer/1

ACCEPTc1c595d/evidenceb52c347 scopedsourcebridge for nextownedfixtureprep.
[Review](../../../../probes/TASK-012/public-bridge-review/review.md).
400f42e R2closed: actualpublicCLI unverifiedbuild Unsupported/exit4/abort/no files.
Basicimport R1remainsOPEN: validwrite/probeunknown/exit5 pendingverified viaactual
commonCLI, notfulfilledTASK012import. Publicdelegation/realHARNESSEShelper and
identityenv preserveownedguards; no caps/testversions advertised orregistrymock.
Independent72Mac+72offlineLinuxARM/Ruff198format/29dist+8publicwheelchecksPASS;
81runtime exactGit/wheel11a4/sdist577c verified; executor2339+2339/fullbranches
85.5906/85.7434 checked. Owncontainerended/native0/ownerfilesuntouched.
CLIconfigremainscap-gated; wheelconfigproof actualpublicAPI only. Nextnativecase
requiresconcreteactualpublicsource/preflight; no native/capability/wholeacceptance.

### Public bridge accepted and finite native source prepared

Reviewer accepted correction/public bridgec1c595d at50b8390, with72 relevant
Mac/72Linux/29distribution+8actual public clean-wheel checks. R2 static-error
integration closed; R1 basic import inactivity remains open in TASK-012.
[Review](../../../../probes/TASK-012/public-bridge-review/review.md).
Executable fixture source now targets actual installed Core/public methods for
fresh startup, one turn/title auxiliary, common exact message and busy/unsent
refusal, cold resume, clear different-SID refusal and original finalization.
No registry/native fact substitution; config setup is actual public API because
CLI config remains capability-gated.13 source fakes pass; initial failures kept.
[Objective](../../../../probes/TASK-012/owned-native-objective-draft.md).
Native-zero staging follows; actual execution needs exact preflight/ONE scope.

Native-zero installed staginge492a23 passes: exact wheel11a44900, all81 installed
runtime files, frozen source support archive4252bf64, image456eb1b, networknone,
no mounts, zero native execution attempts, actual container removal exit0.
[Stage report](../../../../probes/TASK-012/owned-installed-native0/driver.json).
Request original reviewer exact finite native preflight for the frozen driver,
controller, provider classifier and wire provenance. No native execution yet.

Manager found a fixture driver failure path before native execution: a timed-out
Docker exec reached removal without evidence export. Native execution is held.
Correct the driver to capture partial output and attempt bounded export in its
mandatory finally path before removal, preserving primary/export/cleanup failures.
Add driver fakes for success, native failure, exec timeout, copy failure/timeout,
and removal failure. Manager conditionally approves the existing two-view,
one-user-plus-one-title scope only after original reviewer clears the corrected
exact freeze. Execution/model budgets remain unchanged; no native run occurred.

### Installed/Core fixture preflight return, reviewer/1

e492a23/f2671aa NOTcleared. R1freshnew-session uses-N which3.3a forbidsserver
startup; R2manager-found exec-timeout skipsevidencecopybeforeRM confirmed;
R3cleanupignores90sdeadline (exactfake90-&gt;97 with3PIDs). [Review/repro](../../../../probes/TASK-012/owned-native-review/review.md).
13oldfakesPASS butomitthesepaths; resource/driver/sourcearchive/wireSHA/Git,
Native0installed81/remove0 verified. Correctfixturecreation/finallyexport/bounded
cleanup+meaningfulfakes/newfreeze. Rawcommonbuffer/realworkerstop notobservedby
currentcase; qualifyclaims orcoordinate minimalexistingcheck. Same2views/1USER+
1knownTITLE/2modelcalls/90-103-115; no extraNative/product/budget/ownerapproval.
Productsource50b8390 stands/importinactivitystillopen/reviewer nativeDocker0.

### Native preflight return8547e4f corrected in source

Returned before execution: intentional fresh tmux creation incorrectly had -N;
exec-timeout skipped export; cleanup used per-PID waits outside controller budget.
Correction permits server startup only on explicit creation, exports in mandatory
finally before removal on every exec outcome, preserves partial output and separate
copy/rm failures, and clips cleanup to absolute90s (protocol85s/cleanup5s reserved).
Existing103/115s audit/exec bounds and2 model calls stay unchanged.29 source/driver
fakes pass; initial source/test failures retained. Manager conditionally approves
ONE run only after exact corrected original-reviewer preflight, with one approved
nonfiring public1h timer in fresh phase to verify actual original-owner stop.
No raw-buffer syscall capture claim is made; provider exact text/common outcome
and prior separate framing evidence are distinguished. Product source/wheel
remain acceptedc1c595d/11a44900. No native client has executed in this fixture.

Corrected fixturec3f5af4 native-zero staging passes: exact81 installed wheel11a44900
files, unchanged image456eb1b/no mounts/networknone, attempts0 and removal exit0.
[Corrected readiness](../../../../probes/TASK-012/owned-installed-native0-r1/driver.json).
Driver SHA9bd50bb3, controllerfde0c3fd, probe3d468e3a, wirebb1cec11 and frozen
support archive4252bf64 are recorded there. Resubmit exact corrected preflight to
original reviewer. Conditional manager ONE scope remains gated on that clearance.

### Corrected installed/Core exact preflight accepted, reviewer/1

c3f5af4/readinessd087 R1R2R3closed.29independent creation/readonly/deadline/128live/
10driver-outcome+timer/source fakesPASS. Exactresource-driver SHA/Git/compile,
c1supportarchive/wireSHA/parser-response ASTsame, Native0installed81/commands0/
rm0 verified. [Review](../../../../probes/TASK-012/owned-native-review/review.md).
ONLY managerconditional ONEtwo-view/oneUSER+oneknownTITLE/2modelcalls/ONEfresh1h
timer, c1/11a449/image456/controllerfde0/probe3d46/driver9bd50 cleared.
Work85+cleanup5 total90/audit103/exec115; boundedfinallyCPbeforeRM anyoutcome;
actualpublicregistry/no nativefactpatch/ordinaryconsent. No newpermissionmode/
retry/nativebudget/product/caps/taskclaim; unknownimport remainsOPEN. Reviewer0.

### Exact native scope cleared and starting

Reviewer04cd299 clears correctedc3f5af4/readinessd087b7e, R1/R2/R3 closed.
Manager confirms execute ONE exact scope: two Core views, one USER plus one known
TITLE (2fixed mock calls), one fresh nonfiring1h timer, c1 source/wheel11a44900/
image456eb1b/controllerfde0/probe3d46/driver9bd50. Pre-execution hashes rechecked.
Total controller90/audit103/exec115; no retry/extra scope. Result returns original
reviewer regardless of outcome. Basic import inactivity/capabilities/task stay open.

The first driver invocation omitted --execute-native and truthfully completed
staging only (native-owned-core295/driver.json, attempts0/removal0). This is not a
native result or replay. Preserve it; execute the authorized ONE actual case with
explicit flag into native-owned-core295-run. No model/native budget was consumed.

### First actual installed/Core case failed before registration

Exact cleared fixture executed ONCE into native-owned-core295-run; FAILED.
Fresh ordinary default manual prompt observed at3.2738s, then fixture's first
read_registration hit unpublished target (GitHarnessError caused FileNotFoundError)
and aborted. No owner/probe view verified. Timer/message/resume/clear not reached;
model requests0/HTTP0. Forced cleanup0.5732s/knownremaining[], audit+denial pass,
export0 then removal0. Native init success/failure beyond that moment is unknown.
[Findings and limits](../../../../probes/TASK-012/native-owned-core295-findings.md),
[raw hashes](../../../../probes/TASK-012/native-owned-core295-run-manifest.json).
Native session/Core metadata snapshots were not captured before this gap and are
unavailable after removal. Preserve raw failure; no automatic retry. Prepare
bounded startup-wait and readonly known-PID/selected-proof capture fixes/fakes,
then return original reviewer/manager before another scope. Capabilities/task/import
inactivity remain unaccepted. Stage-only invocation without execution flag is
separately preserved truthfully (attempts0), not relabeled as a native run.

### First actual Core case qualified failed, reviewer/1

2c34751 independently11rawSHA/Git/14screens/exactclearedsource/wheel/traceaudit,
copy0BEFORErm0 verified. Lastscreenmanualempty3.273809s, then actualunpublished
registration error escapesfrozenwait (realmissing-file fake reproduces cause).
No owner/probe/timer/message/resume/clear verified; HTTP0. Forced0.573s/known[]
NOTnormalfinalization. Productinit unknown (abortbefore15s, no metadata snapshots).
[Assessment/repro](../../../../probes/TASK-012/owned-native-review/review.md).
Stage-onlyaccidentalflagomissionattempts0 preservedseparate. Preflightmissedstartup
publicationwait; source-onlyboundedmissing/deadpredecessor wait +readonlyknownPID/
selectedproof snapshotfakes/newfreeze beforeanymanager-coordinatedrun. No replay/
productguess/caps/task/importaccept; reviewer native0/oldfailureimmutable.

### Startup-publication source correction

Original reviewer qualified failed case9ecfbc8; no product init conclusion. Source
wait now requires actual Core launch proof/live child before treating missing
registration or exact dead predecessor as pending; invalid/foreign/dead/unknown
proof errors remain fatal. Actual public probes/owner ancestry/endpoints required.
Small read-only selected Core/known-PID snapshots retain raw bounded bytes and OS
birth metadata before cleanup, exclude auth/config stores, and preserve failure
if capture is incomplete. Actual pane output/dead status is captured before signals.
Cleanup is also at most5s from early failure, within original total90s; no budget
increase.44 offline fakes pass. Product source/caps unchanged.
[Correction and precise limits](../../../../probes/TASK-012/owned-native-publication-correction.md).
Freeze/readiness/original review precede any newly coordinated case; no auto retry.

Publication correction27fa263 native-zero staging passes: controller02c51f2d,
unchanged driver9bd50/probe3d46/wirebb1c/c1source/11a449wheel/image456/support4252;
all81 installed runtime files match, attempts0, no mounts/networknone/removal0.
[Readiness](../../../../probes/TASK-012/owned-installed-native0-publication/driver.json).
Resubmit original reviewer for exact corrected source/preflight; no actual native
execution authority follows from this staging result or from consumed04cd299 scope.

### Publication-wait corrected exact preflight, reviewer/1

ACCEPT27fa263/readinessc6cd6fb scopedfixture.44independentfakes +realtempfile
publication/fakeview transition PASS; no fabricatednativefacts. Narrowpending
requiresselected Coreparent/birth/boot/harness/SID/predecessor/livechild; corrupt/
foreign/dead/unknownfatal, actualpublicprobe/paneowner stillrequired. Boundedraw
selectedCore/knownPIDfiles64KiB +birth/stat, noauth/config/census, captureerrorfail.
SHA/Git/compile/archive/Native0runtime81/commands0/rm0 verified; controller02c51f2d.
[Review](../../../../probes/TASK-012/owned-native-review/review.md).
ONLYmanager NEWconditional SAMEtwoCoreviews/1USER+1knownTITLE/2modelcalls/1fresh1h
 timer,85work+<=5cleanupTOTAL90/103audit/115exec/c1-11a449-image456 cleared.
Anyrawoutcome/noretry/newscope/budget/caps/taskclaim; prior2cinitunknown/import
inactivityOPEN. Reviewer native0/ownerfilesuntouched.

Before executing the newly cleared27fa263 case, an additional fixture-only source
regression shows view could track a runtime-text helper PID even after an unknown
probe without requiring that PID/birth in the observed owned tree. No actual
native case has been repeated. Add the membership guard before tracking;45 offline
checks pass. Preserve initial malformed-test setup and valid reproduction failures.
This does not change runtime/product/caps, input flow, provider budget or timings.
Withdraw the older exact controller freeze for execution and submit the small
corrected freeze/readiness to original reviewer before manager scope coordination.

Final helper-membership guard also refuses an unobserved PID with null birth;
46 offline fakes pass. No execution of cleared27fa263 occurred; its exact controller
freeze is superseded for source review. Same runtime/wheel/image/provider/timer and
fixed budgets; new exact source/readiness must precede the conditional ONE case.

Membership delta7aee3b4 native-zero readiness passes
owned-installed-native0-membership-r1 (controller
b1b35c22b5b92ee7704d6f9ddbe99811ca405c10d182b718643be0337729346f,
unchanged81 runtime/wheel/driver/probe/wire/image, attempts0/removal0).
The newly approved second Core case is NOT STARTED (actual attempts0). Cleared
27fa263 snapshot remains preserved; first failed2c34751 is the only actual Core
case so far. Request original-reviewer minimal DELTA clearance, no new scope.

### Minimal helper-membership delta clearance, reviewer/1

7aee3b4/readinessda1db reviewedONLYdelta vs27fa/faaf: helperPIDmustalreadybeobserved
Coretree member/exactbirth beforetrack; foreign400/null twofocusedfakesPASS.
ControllerGit/compile/SHAb1b35c22 verified; Native0rawGit/commands0/runtime81/rm0,
source-wheel-image-driver-probe-wire unchanged. [Record](../../../../probes/TASK-012/owned-native-review/review.md).
Same existingmanagerconditional ONEcase2views/1USER+1knownTITLE/2modelcalls/1fresh
1htimer/85+<=5TOTAL90/103/115 clearedforEXACTnewcontroller. No broadrecheck/native
byreviewer/newscope/budget/cap/taskaccept. Oldsnapshot/failure preserved/importOPEN.

Reviewer minimal delta clearanceaabfdae verifies7aee3b4/controllerb1b35c22 and
readinessda1db7f. Manager's same conditional second ONE scope is now satisfied.
All current script/wheel hashes rechecked; starting explicit --execute-native
into native-owned-core295-publication. Same two views/2fixed calls/one1h timer/
85+<=5 total90/audit103/exec115; return any outcome, no retry.

### Second actual Core case failed after successful registration

Exactb1b35/aabfdae conditional ONE scope executed once into
native-owned-core295-publication: FAILED at terminal-input safety. Registration
DID publish (relevant-lizard-1xa3, SID7d749393-44f1-4b62-9210-1407b9093b9f);15 real
public probe views report available=true/statusunknown/safe_terminal=false, reason
owned input cannot compare exactly. Cached startup_pending_error records an EARLY
transient only; it is not the final cause. Core/native/proof snapshots retained.
30screens, last14.5301s; cleanup capture15.109s. Model/HTTP0, timer/message/resume/
clear not reached; no Core CLI check called. Forced cleanup0.4687s/knownremaining[],
export0 BEFORE removal0. Offline actual visible matcher accepts last3 raw empty
prompts; remaining observation/foreground/geometry guard is unresolved. No source
relaxation/cause guess or native retry. Original-reviewer qualified assessment next.
[Raw SHA manifest](../../../../probes/TASK-012/native-owned-core295-publication-manifest.json).

### Second Core case qualified failed, reviewer/1

3367e78 independently12rawSHA/Git/30screens/31metadata rows/exactcontroller/
traceaudit/copy0BEFORErm0 verified. Registration SUCCESS,15realpublicviews
availabletrue/unknown/safeFalse inputcannotcompare; finalwaittimeout, cachedmissing
error EARLYonly. NativePID83 idle2.1.295/sameSID/birth, UID0/mode0700 captured.
Last3externalframes matchpurefunction butNOTinternalcaptureframes/geometry; no
specificinnerguardcause established. [Review](../../../../probes/TASK-012/owned-native-review/review.md).
No timer/check/message/resume/clear/HTTP; forced0.4687s/known[] NOTnormalfinalizer.
Source/literalPython-OS narrowing only, no fabricatedfacts/guardrelax/native retry.
Task/caps/importinactivityOPEN, previousfailureimmutable/reviewer native0.

### Confirmed common foreground observer defect

Authorized literal Python/OS diagnosis (no native client/model) reproduces outside
observer tcgetpgrp ENOTTY25 on a verified foreground PTY; actual installed common
_foreground returnsFalse while child-side query and kernel pgrp/tpgid agree.
This is a sufficient pre-composer blocker for the outside-probe path, not a claim
all other predicates pass. Child reaped/containerremoved/networknone/no mounts.
[Evidence and minimal correction proposal](../../../../probes/TASK-012/foreground-os-findings.md).
Propose Linux known-PID proc-stat foreground proof preserving device/group/birth/
ancestry/stability checks; no public API/dependency/harness branch or guard relaxation.
Source implementation/review and new native scope must precede further acceptance.

### Common foreground OS defect qualified, reviewer/1

bb414b3 source/rawGit verified; independentprivateDocker/literalPython child34
confirmsinsidepgrp=tcgetpgrp=proc tpgid34, outsideobserver ENOTTY25/common_foreground
False despiteactualforeground. PrimaryLinuxAPI/proc docs checked. [Review/raw](../../../../probes/TASK-012/foreground-review/review.md).
SufficientgenericLinux blocker, NOTproofalllaterClaude predicatespass. Manager
minimalgenericPID/device/group/birth/ancestry/stability sourcefixscope appropriate;
no unknown=&gt;safe, harnessbranch/API/deps/census/epoch. Needconcretesource/tests/OS
review beforeanynativecase; no productedit/nativeharness byreviewer; literalchild/
containerremoved. Priorfailures/import/task/capsOPEN.

### Common Linux foreground source correction

Manager authorizes minimal generic implementation after OS reprobb414b3, independently
verified86c0db6. Linux uses bounded known-PID kernel state bound to actual character
TTY/device, foreground group, stable birth/terminal/ancestry; outside sender no
longer needs the receiver's controlling terminal. No API/dependency/harness branch/
requirements or timeout change; non-Linux stays conservative.126 focused tests pass
with26 new meaningful refusal/parser cases. [Plan](../../../../probes/TASK-012/foreground-product-plan.md).
Full portable/package/literal OS checks and original review follow before any new
native scope. Prior Task004/failures remain unchanged; no later Claude guard claim.

Foreground source4268859 gates complete:2365 each Mac3.13/offline LinuxARM3.12,
six native deselections each, actual branches/package SHA in
[verification](../../../../probes/TASK-012/foreground-product-verification.json).
Ruff199/format/workflows/build29distribution+8 public clean-wheel checks pass;
all81 runtime source/wheel/sdist bytes exact. New installed wheel's literal PTY
probe now returns commonforegroundTrue, outside ioctl still ENOTTY25, child-side
and kernel groups agree; no native harness/model, child/container removed.
[Actual OS proof](../../../../probes/TASK-012/foreground-os-candidate/result.json).
Request original reviewer common SOURCE correction assessment. Public Claude
caps/import inactivity/later visibility and native full Core outcomes remain open.

For the next ordinary installed/Core fixture, propose only a tiny test-only
standard Python profile callback observing actual return/primitive local values
of common foreground and Claude geometry/capture functions. This would retain
internal cursor_flag and stability outcomes without changing functions, registry,
native facts or public results. No extra native objective/model/time budget or
product logging API. This is a proposal, not implemented or execution authority;
external-frame matcher success does not prove internal capture values. Physical
cursor visibility is not an explicit FEATURE-003 input contract requirement, but
the existing guard stays unchanged until actual/source evidence justifies changes.


### Common foreground source component accepted, reviewer/1

Exact4268859/evidencea503f35 independently verified:50 focused Mac+50 offline
LinuxARM tests,26 new cases, exact81 source/wheel/sdist runtime bytes,29distribution
and8 clean public-wheel checks pass. Executor2365 each/6native excluded and actual
branch85.6091%/85.7614% evidence checked. Independent installed literal PTY child33
has kernel/inside foreground33, outside ioctlENOTTY25, actual commonforegroundTrue;
child/containerremoved/native0. [Review and raw evidence](../../../../probes/TASK-012/foreground-review/review.md).
Accept minimal common source correction only. Later Claude visibility/native Core
outcomes and R1fresh-import inactivity remain open; both failed runs/caps/task
history preserved. No new native clearance or product edits by reviewer.

### Test-only probe observer prepared, developer/1

After common source acceptance7587ead, prepared the manager-authorized minimal
profile observer outside product files.53 focused fakes pass; exact installed
native-zero staging verifies81 runtime files, synthetic observer smoke and container
removal. No native client invoked. [Exact preflight and hashes](../../../../probes/TASK-012/owned-probe-observer-preflight.md)
links the frozen fixture resources and unchanged finite case bounds. Request
original reviewer exact preflight; fresh manager ONE-case scope still required.
No cursor guard/result/registry/native fact change. Import/task/caps remain open.


### Observer source and installed preflight accepted, reviewer/1

Exact1631340 independently inspected;53 frozen synthetic tests and unchanged
installed driver Native0 staging pass,81 installed bytes/origins exact; native0/
networknone/no mounts/containerremoved. [Review and pins](../../../../probes/TASK-012/observer-review/review.md).
No product edits/guard changes/results or nativefacts patched. Manager ONE
conditional same ordinary Core case scope now has its required exact preflight;
execute only frozen resources/wheel276/image456/2views/1USER+1TITLE2calls/1fresh1h
timer/85+atmost5TOTAL90/audit103/exec115, preserve any outcome/no automatic retry.
Neither staging nor source review proves actual native visibility/delivery. Both
failed cases/R1 import inactivity/publiccaps/fullTASK012 remain open.

### One exact installed/Core observer case cleared

Original reviewer preflightb834398 accepts exact1631340/53 fakes plus independent
installed-native0 parity/origin/synthetic smoke. Manager explicitly authorizes ONE
conditional same finite case; condition met. Exact driver/four resource hashes
match staged report immediately before execution. Execute once into
probes/TASK-012/native-owned-core295-observer with --execute-native, unchanged
pins, scope, budgets, audit/denial and cleanup. Any outcome returns to original
reviewer; no automatic retry. No import/capability/task acceptance inferred.

### One observer Core case failed, developer/1

Executed cleared exact1631340 ONCE. Registration succeeded,14 actual public probes
availableTrue/unknown/safeFalse. Observer commonforegroundTrue all14; geometry
raw120x40/cursor2,37/flag0 causes actual _geometryNone before internal frames;
observererrors[]. Final empty-readiness timeout, no model/HTTP/timer/message/
resume/clear. Forcedcleanup0.48751s/known[], export0 before removal0, no normal
finalizer acceptance.29screens/30metadata/61raw hashes retained and verified.
[Qualified findings/raw manifest](../../../../probes/TASK-012/native-owned-core295-observer-findings.md).
Original reviewer assessment requested; no native retry scope remains. Existing
cursor guard/later predicates/import/task/caps unchanged and open.


### Third native failure independently qualified, reviewer/1

Evidence4aa9c2c:14 manifest Git/SHA files+61 raw snapshot hashes verified;
14 internal foregroundTrue then geometry120/40/2/37/flag0 rejected by actual
_geometry before internal frames.14 publicUnknown/safeFalse; finalreadiness timeout,
earlymissingpublication notfinalcause. Later matcher/stability remains unverified.
No CLI/timer/message/model/resume/clear; forcedcleanup.48751s/known[], audit/denials
pass/export0 before rm0. [Review/raw qualification](../../../../probes/TASK-012/observer-review/review.md).
FAILED fullcase; prior failures/task/R1import/caps preserved. Manager minimal
known0/1 cursor-visibility source scope consistent with003/008; correction/tests/
portable/package review still required before any new concrete native scope.

### Cursor geometry source correction prepared

Manager authorized minimal known0/1 physical cursor drawing source correction;
third failure independently qualified4da60b8. Productb89b6c1 preserves exact input/
position/native/owner/stability checks and validates geometry/coordinates.20 new
cases,62 focused pass; initial focused global-coverage failure retained honestly.
[Plan and verification scope](../../../../probes/TASK-012/cursor-geometry-plan.md).
Full portable/package gates running before original SOURCE review. No native
execution scope or capability/import/task acceptance inferred.

Cursor correctionb89b6c1 full gates pass:2385 each Mac3.13/offlineLinuxARM3.12,
6native deselected each, actual branches85.6164%/85.7686%; Ruff/format/workflows,
build29distribution+8 public clean-wheel checks pass. All81 source/wheel/sdist
runtime files exact; wheel3079e68d. [Verification](../../../../probes/TASK-012/cursor-geometry-verification.json).
Request original reviewer exact SOURCE correction assessment, native0. No later
native guard/finalization/import/capability acceptance. Updated finite fixture
preparation follows independently; no native execution scope remains.

### Next same Core fixture staged without native execution

Only driver source/wheel pins and synthetic geometry-result expectation changed;
controller/observer/probe/wire unchanged.53 fakes/Ruff/format pass; exact81 installed
runtime/origin smoke, nativeattempts0/containerremoved. [Exact fixture preflight](../../../../probes/TASK-012/cursor-owned-fixture-preflight.md).
SOURCE acceptance plus exact original preflight and fresh manager ONE-case scope
are still required. No extra native objective/time/model/UI or automatic retry.


### Cursor geometry source component accepted, reviewer/1

Exactb89b6c1/evidence7656251 independently reviewed. Knownvisibility0/1 with
positivegeometry/inboundsASCIIdecimal coords preserves input/owner/foreground/
idle/stability guards.62Mac+62offlineLinux focused,20new cases,81runtime exact
Git/wheel3079e68d/sdist50b7760b,29distribution+8cleanwheel pass. Executor2385each/
6nativeexcluded actualbranches85.6164%/85.7686% checked. [Review/raw](../../../../probes/TASK-012/cursor-review/review.md).
SOURCE component only; actual later captures/matcher/stability/fullCore remain
unverified. Need updated exact fixture/installedNative0 preflight and freshmanager
ONEcase scope. No native execution/reviewer productedit; R1import/caps/taskopen.


### Updated cursor fixture preflight accepted, reviewer/1

Exact4c56296/acceptedSOURCE5df263f verified:53 independentfakes+unmodifieddriver
Native0 installed81/origins/syntheticgeometry0 tuple/networknone/noMounts/removal
pass. Four resources unchanged; driver8773341b/supportbbb1d149 exact.
[Review and hashes](../../../../probes/TASK-012/cursor-review/native-preflight/review.md).
Manager ONEconditional sameCore scope conditions met: b89/wheel3079/image456,
2views/1USER+1knownTITLE2calls/1fresh1htimer/85+atmost5TOTAL90/audit103/exec115,
unchangedaudit-denials/publicCore/nativefacts/exportbeforeRemoval; returnANYoutcome
withoutautomaticretry. No laternative successclaim/import/caps/taskacceptance.

### One corrected-cursor Core case cleared

SOURCE accepted5df263f, exact fixture preflight54a0138; manager conditional ONE
same-case scope now satisfied. Exact staged driver/resources rehashed before
execution. Run once into native-owned-core295-cursor with explicit --execute-native;
all objectives/budgets unchanged. Return any outcome to original reviewer, no retry.

### Corrected-cursor Core case: overall failure after cold resume

ONE cleared4c56296 run verifies actual fresh safe input, unsent/busy refusals,
Unicode multiline common delivery, exact2modelcalls, sync2canonicalevents,
normalfreshCore0+originaltimerstop+prefixpreservation. Cold resume sameSID/newlabel/
capturedhome reaches actual idle/safeTrue and native prior payload/reply. Then bare
AssertionError before clear; retained screen falsifies literal multiline PAYLOAD
substring due native two-space continuation indentation. [Qualified findings](../../../../probes/TASK-012/native-owned-core295-cursor-findings.md)
links raw SHA manifest;41metadata/90verifiedraw hashes. Forcedresume cleanup.50477s/
known[], copy0 before rm0. No postresume canonical/clear/resume finalizer acceptance.
Original reviewer assessment requested; propose only test oracle correction. No
native scope remains; import/caps/taskopen, no automatic retry.

### Minimal resumed rendering oracle corrected

Manager authorizes test-only exact native rendered history assertion. Controller
compares known prompt/continuation lines plus fullreply; payload/canonical exact
comparisons unchanged.7 regressions from retained SHA-verified actual resumed
screen,60 fixturefakes pass/Ruff/format. No product/observer/driver/probe/wire
change or native invocation. [Exact source delta/preflight](../../../../probes/TASK-012/resume-oracle-preflight.md).
Original reviewer failure qualification+exact delta clearance condition manager's
ONE coherent same-case scope; no automatic retry, extraUI/model/time.


### Corrected cursor native case qualified, reviewer/1

Exact1ffb3e9 overallFAILED;18manifestGit/SHA+90rawhashes/40screens/6internal
probes verified. Freshactualcheck/timer/unsentdefer/commonUnicode message/busydefer/
HTTP2exact title+main/checkpoint2events/normalCore0/originaltimer cleanup/prefix
pass. ColdsameSID/newlabel/capturedhome+actualsafeidle reached. Retained native
screen adds two-space continuation; literalPAYLOAD assertion demonstrablyfalse,
originalbareAssertionError has no trace. Latercanonical/clear/resumefinalizer
unverified. Forcedcleanup.50477s/known[]/copy0before rm0. [Qualified review](../../../../probes/TASK-012/cursor-review/review.md).
Minimal testoracle sourcecorrection/regression scope appropriate; exactdelta
review stillrequired. Fullcase/import/caps/taskOPEN; no reviewer native replay.


### Resumed screen oracle delta preflight accepted, reviewer/1

Exactad6194a PASS after failedevidence qualificatione9d1f56.60independentfrozen
fakes incl7 actualsaved-screen regressions; exactfullrenderedlines/fullreply,
no payload/canonicalnormalization. Controllerb638e3ee only changedbinding;
othersunchanged from54a0138. [Review/pins](../../../../probes/TASK-012/resume-oracle-review/review.md).
Managerconditional ONEcoherentSAMECorecase conditionsmet:2views/1USER+1TITLE2calls/
1fresh1htimer/85+atmost5TOTAL90/audit103/exec115/sourceb89/wheel3079/image456.
Purposepreviouslyunreached clearSIDrefusal+normalresumefinalizer; retainexactpayload/
canonicalprefix/owners/stages/exportBEFORErm. ANYoutcome returns/noautomaticretry.
No newNative0/fullproductrepeat needed for unchangedbindings; reviewer native0.
Allfailures/R1import/caps/fulltaskstayOPEN.

### One coherent corrected-oracle case cleared

Original failure qualifiede9d1f56, exactoraclepreflightedc2e96 acceptsad6194a60fakes.
Manager conditional ONE samecase scope satisfied. Exact bindings rehashed before
execution. Run once into native-owned-core295-resume-oracle with --execute-native,
remaining clear/refusal/normalresume finalizer objectives and coherent preceding
fresh path unchanged. Return any outcome to reviewer; no automatic retry.

### Actual installed/Core finite case passed, developer/1

ONE clearedad6194a run passes actual freshsafeinput/unsent&busyrefusals/Unicode
commonmessage/exact2fixedrequests/sync2events/normalfreshCore0/timerstop/prefix.
Coldresume sameSID/newlabel/capturedhome/exactnativehistory+canonicalprefix passes;
clear changesSID, oldregisteredSID probe unsafeunknown/messageexit5, originallabel
retained. NormalresumedCore0+prefix/sourceSID preserved. No forcedcleanup/known[],
copy0 BEFOREremoval0; audit/denials pass, observererrors[].48screens/49metadata/
109rawhashes verified. [Qualified results/raw manifest](../../../../probes/TASK-012/native-owned-core295-resume-oracle-findings.md).
Original reviewer evidence assessment requested. No further native scope. R1fresh
commonimport inactivity/fulltask/capabilities/TASK-018 remain open; four failures
preserved unchanged. Do not treat this partial task evidence as full acceptance.


### Finite ordinary installed/Core objective accepted, reviewer/1

Exact1c271c4/ad619bindings independently verified:18manifestGit/SHA+109rawhashes+
12internalframehashes,49metadata/48screens/8publicprobes. Actualfreshsafeinput,
unsent/busydefer3, exactUnicodecommonmessage0/twofixedHTTPcalls, sync2events,
normalfreshCore0/originaltimerfinalizer/prefix pass. ColdsameSID/newlabel/captured
home/native+canonicalprefix, clearnewSID/originalSIDunknownunsafe/message5,
normalresumeCore0/originalsourceSID+label/prefix pass. No forcedcleanup/known[],
cleanup.02041/copy0BEFORErm0/audit-denials pass. [Independent scoped acceptance](../../../../probes/TASK-012/resume-oracle-review/review.md).
Accept bounded ordinary LinuxARMClaude2.1.295 Coreobjective ONLY. Fourfailedbundles
immutable; R1freshimport/publiccaps/fullTASK012/018/routesOPEN. No reviewer native
replay/productedit/taskmove. Next work is source-backed remainingimportscope audit.

### Bounded remaining import boundary

[Follow-up](../../../../probes/TASK-012/import-inactivity-bounded-followup.md)
corrects earlier ALLwriter framing to approved known-reference rules (no arbitrary
client census). Concrete gap is ownerless fresh candidate probe requires owned
scope and returnsunknown, so commoninactive_import cannotpromote. Existing
publication l7 list is not separatewriterlock proof; retain actualknownwriter
checks. Alternatives: source-supported narrow fresh-import branch with positive
backend observation, or honest unresolved boundary. No commonpolicy/store/API/
productchange, nativeexecution or expanded universalproof requirement.

Manager requests original reviewer SOURCE decision for exact fresh sealed projection
plus bounded stable native sameSID publication/currentknownreference snapshot:
live=>active, malformed/unknown=>unknown, no known replacement=>knownabsence for
neverstartedcandidate. No sidecar-alonefalse/cache/globalcensus/newstore/API/common
relaxation. See bounded follow-up concrete decision; await assessment before code.


### Remaining fresh-import source scope decision, reviewer/1

FiniteCore accepted6787599; R1 remains exactownerlessfreshcandidate probeUnknown
at commoninactive_import. Reviewed005R4/R5/008 plus materialize/read/probe/common
history/launchguard and334f7a5. [SOURCE scope decision](../../../../probes/TASK-012/import-scope-review.md).
Approve narrowsealedfreshprojection branch combining exactorigin/sidecar/fullprefix
with boundednativepublishedmatchingSID+knownreplacement snapshot; live=>active,
unresolved=>unknown, exactknownabsence=>inactive atobservation. Not sidecaralone/
absentPIDalone/cachedpostextension. Preserveallknownrefs/common/ownedguards.
UniversalALLwriter publication/census/lock is not approvedcriterion; no actual
supportedknownconcurrency case requiringit identified. Concreteimplementation/tests/
review stillrequired; no newnative/genericpolicy/store/API/ownerapproval request.
R1/publiccaps/fullTASK012 OPEN pending actualcommonimport/readback/reuse/viability.

### Ordinary current-runtime gate promoted in source

Reusable tests/native/test_claude.py uses current package/private LinuxARM295 pins,
not archived product. Controller AST exact after3privatepath changes, observerbytes
and fixedwire shapes exact; 63focused/collection/Ruff/format pass, native0.
[Promotion/bindings](../../../../probes/TASK-012/ordinary-gate-promotion.md).
Partial acceptance mapping/docs leave nativeadmission/busyqueue/nested/routes/import
open; runtimecapabilities unchanged. Original source review requested; no native
replay for promotion. R1 sourcechoice8eed8e3 approved minimal implementation next.


### Ordinary current-package native gate source accepted, reviewer/1

Exact80f9efa PASSsourcepromotion; controllerAST sameacceptedfixture after3private
path substitutions/observerexact/providerclassifierAST+wireexact. Currentpackage
origin/hashes/pins/privateLinuxARM-beforelookup; no archivedruntime/report.
Independent70portablechecks/Ruff/nativecollection1 pass withnative0. Partialfull
acceptance resolver still refuses3cases+3routes. [Review/rawbindings](../../../../probes/TASK-012/ordinary-gate-review/review.md).
No completednative replay; promotedgate itself notexecuted. Only sourcecomponent
accepted, actualfiniteordinaryevidence6787599 preserved. R1import/caps/full012/018/
routesOPEN; peerboundedimportimplementation andownerAGENTS/LICENSE preserved.

### Fresh import activity implementation prepared

Producte1f7e75 implements approved8eed8e3 bounded known-reference design.44focused
source/common tests pass incl actualCLI promotion/reuse/unknown/recover samecandidate;
no native invocation. [Implementation and retained initial failures](../../../../probes/TASK-012/import-activity-implementation.md).
Full portable/package gates running; original source review before fresh native
import objective. Publiccaps/taskR1 nativeproof remainopen; ordinary gate accepted
80c9b4d, no replay. Owner AGENTS/LICENSE remain unstaged.

Fresh-import sourcee1f7e75 gates complete:2412 each Mac3.13/offlineLinuxARM3.12,
7native deselected each, actual branches85.5528%/85.7035%; Ruff/format/workflows,
build29distribution+8 publiccleanwheel checks pass.82runtime files exactsource/
wheel45be345d/sdist28d03805. [Verification](../../../../probes/TASK-012/import-activity-verification.json).
Request original reviewer exact SOURCE assessment. Nativeimport/resume proof and
capability/fulltask acceptance remainopen; no newnative scope. Ordinarygate80c9b4d
source accepted and actualordinary6787599 preserved without repeat.


### Bounded fresh-import SOURCE component accepted, reviewer/1

Exacte1f7e75/evidence2a64155 PASS under8eed8e3. Completebranch/44tests reviewed;
44Mac+44offlineLinux pass; actualcommonCLI freshpromotion/reuse/unknownafterpublish/
SAMEcandidate recovery withoutrepeatwrite verified. Sealedfullprojection+two stable
nativepublishedsnapshots/knownPIDbirth checks; no cache/unknown=>offline/commonrelax.
82runtime exactGit/wheel45be345d/sdist28d03805,29distribution+8cleanwheel pass;
executor2412each/7nativeexcluded/recomputedactualbranches85.5528/85.7035 checked.
[Review/raw](../../../../probes/TASK-012/import-activity-review/review.md).
PriorR1 SOURCErefusal closed; actualfreshnativeimport/load/addturn/prefix/reuse
viability stillOPEN before fulltask/caps. Need concretepreflight+managernative
scope; no ordinaryreplay. Reviewer native0/productedits0, no taskmove.

### Native IMPORT-only fixture prepared for exact preflight

Sourcee1 accepted2c450df. [Finite objective](../../../../probes/TASK-012/import-native-objective.md)
uses explicit file-only canonical seed, actual public write_history pendingcandidate,
commonCLI admission/reuse/readback and ONE importedTUI/newturn/orderedpriorcontext/
prefix/normalfinalizer. Max1main+1knowntitle, no extraordinary pair/timer/source
server/ownership or registry patch.79fakes/Ruff/format/native0 exact82 installed
origin/parity/removal pass. FINALstage exactresources in import-installed-native0-final.
Original reviewer exactpreflight and fresh manager ONEscope required; no nativeyet.


### Import-only exact native preflight accepted, reviewer/1

Exact0d3c74c PASSafterSOURCE2c450df.79 independentfakes/publiccommonseedpending
admission/reuse+strictorderedcontext/driverfailurechecks pass. Unmodifieddriver
Native0 verifies82installedorigin/bytes/smoke/networknone/noMounts/removal/native0.
[Review/fullpins](../../../../probes/TASK-012/import-native-review/review.md).
ManagerONEconditionalIMPORT-onlycase conditionsmet: e1/wheel45be/image456,
ONEimportedTUI/ONEnewUSER+atmost1knownTITLE/max2fixedcalls/85+atmost5TOTAL90/
audit103exec115. File-onlyAfixture/publicwriteB+commonrecovery/SAMEBreuse/native
loadorderedcontext/newturn/prefix+2/normaloriginalfinalizer/postexitreuse. No
ordinarypair/timer/sourcebackend/factpatch; returnANYoutcome/noautomaticretry.
R1nativeviability/fulltask/capsOPEN until independentactualevidence assessment.

### One native IMPORT-only case cleared

SOURCE2c450df/exactpreflight9546de0 accept frozen0d3c74c; manager conditional ONE
import-only scope satisfied. Final driver/resources rehashed before execution.
Run ONCE native-imported-core295 with explicit --execute-native, unchanged finite
oneTUI/oneUSER/optionaltitle/bounds. Any outcome returns original reviewer; no retry.

### First IMPORT-only actual case failed at fixture proof expectation

ONEcleared0d3c74c run: PUBLICBoffline, commonrecover+SAMEreuse pass, nativeTUIshows
importedpriorcontext; HTTP/model0. Fixture pending_launch expectsSIDNone with no
previousregistration, while actualcommonmapped launch correctly requestsB.
[Qualified raw findings](../../../../probes/TASK-012/native-imported-core295-findings.md).
Raw parent/helper/birth/boot/previousnull/requestedB retained; no ownedprobe/newturn/
normalfinalizer acceptance. Forcedcleanup.63981s/known[]/copy0BEFORErm0. Propose
minimal expectedSID fixtureaccessor+regressions, all otherproofguardspreserved.
No native scope/retry remains; originalreviewer qualification+managercoordination.


### First import-only failure qualified, reviewer/1

Exact8aacb34/count4b2f1b3:15manifestGit/SHA+15rawhashes/16metadata15screens verified;
publicBoffline/commonrecover+SAMEreuse pass, nativepriorcontext visible. Actual
launchintentSIDB/previousnull vs basefixtureexpectedNone is sufficienttestoracle
blocker; otherproofguards preserved, no productdefectinferred. Ownedviews/model0;
newturn/prefixafter/normalfinalizer unverified. Forcedcleanup.63981/known[]/copy0
BEFORErm0/auditdenials pass. [Qualification/raw](../../../../probes/TASK-012/import-native-review/review.md).
Minimaltest-only expectedSIDaccessor fixedfromPUBLICwritten+admittedB scope
appropriate; ordinarypreviousSID/None unchanged. Need exactdelta/fakes/bindings+
freshmanagerONEimportscope. OverallFAILED/no automaticretry/taskcapsOPEN.

### Minimal imported expected-SID oracle corrected

[Correction/bindings](../../../../probes/TASK-012/import-launch-sid-correction.md):
ordinary previousSID/None unchanged; import exact PUBLICwritten/commonadmittedB
fixed beforelaunch, missingcandidate/prior descriptor refused. All otherproofguards
unchanged.86fakes incl7actualSHA-bound regressions/Ruff/format pass; native0/no new
container, product82/pins unchanged. Exact original failurequalification+delta
clearance condition manager's ONEsameIMPORT-only scope. No automatic execution.


### Imported launch SID oracle delta accepted, reviewer/1

Exactc305e38 PASS afterfailurequalification1a994f9.86 independentfakes including7
actualSHAlaunch checks; baseordinarypreviousSID/None unchanged, importedexpectedB
fixedfromPUBLICwrite+commonadmission BEFORElaunch. Otherproof/owner/inputguards
unchanged. Onlybase3b0b1592/import7defd479 controllerbindings change; allotherpins
match9546de0. [Exactdelta review/pins](../../../../probes/TASK-012/import-native-review/sid-delta/review.md).
ManagerONEconditionalSAMEimportcase conditionsmet:1B TUI/1newUSER+<=1knownTITLE/
max2fixedcalls/85+<=5TOTAL90/audit103exec115/e1wheel45beimage456. ReturnANYoutcome,
exportsBEFORErm/noautomaticretry/ordinaryreplay. NoNative0/fullproductrepeat
needed; reviewer native0. Importnative/fulltask/capsOPEN untilactualassessment.

### One corrected-SID IMPORT-only case cleared

Failure qualified1a994f9, exactdelta c305e38 accepted27690d2. Manager conditional
ONEsame-import scope met. Rehashed finaldriver/resources before execution. Run
ONCE native-imported-core295-sid --execute-native, unchanged oneTUI/user/bounds.
Return any outcome originalreviewer; no automatic retry or ordinary replay.

### IMPORT-only actual installed/Core case passed

ONE clearedc305 run passes PUBLICwriteB/probeoffline/commonpendingadmission+SAMEreuse,
ONEimportedBTUI/capturedhome/ownerlessactivecandidateNOTFalse/receivingMAIN exact
orderedpriorUSER+ASSISTANT+newUnicode/commonmessage0/fixedreply. Common sync2->4
canonicalevents preservesfirst2 and1061nativebytes exactprefix of233670bytes.
NormaloriginalnativeCore0/known[]/forcedFalse/postexitSAMEreuse;1modelHTTPonly/
auditdenials/observererrors[]/copy0BEFORErm0.27screens28metadata48rawhashes8frame
hashes verified; actualnative/canonicalbeforeafter exported. [Qualified findings](../../../../probes/TASK-012/native-imported-core295-sid-findings.md).
Original reviewer evidence acceptance requested; no native scope/retry remains.
FixtureA is explicitfile-onlycanonicalseed/no sourceowner or all-route claim.
Fulltask/caps await reusableimportgate/docs/finalpackage review;015routes/018open.


### R1 finite native import viability accepted, reviewer/1

Exacte915981/c305bindings independently verified:22manifestGit/SHA+48raw+8frame
hashes/28metadata27screens. PUBLICwriteB/offline/commonrecover+SAMEreuse; actual
ONEBTUI/capturedhome/ownerlessduringnativeUnknownnotFalse; providerMAIN exactordered
priorUSER+ASSISTANT+newUnicode,1HTTP/model/no title/proxy/rejection. Exportedcanonical
2->4 exactfirst2/new2 and native1061-byte prefix of233670-byteafter verified.
NormalCoreimport0/forcedFalse/known[]/.00885/postexitSAMEBreuse/audit-denials/
copy0BEFORErm0 pass. [Independent acceptance](../../../../probes/TASK-012/import-native-review/review.md).
R1 SOURCE+finite nativeviability boundary CLOSED. FullTASK012 stillinwork pending
final currentruntimegate/caps/docs/package submission/review; allroute015/018/allOS
notimplied. Failedimport+fourordinaryfailures preserved; no reviewer native/replay.

### Native import evidence accepted; final source composition

Original reviewer6cce06f accepts finite actualIMPORTe915981; ordinary6787599 and
R1source2c450df remainaccepted. Finalsourcec8f219a promotes currentpackage importgate/
exactscope metadata/docs/requirementmap; sourceAST/observer/classifier/wire bindings
verified.48focused/Ruff209/nativecollection2 pass native0. [Closure scope](../../../../probes/TASK-012/final-claude-closure.md).
Fullportable/package gates running before atomic original-reviewer submission.
Partialnative matrix unsupportedadmission/queue/nested/routes/018 remain explicit;
no completednative replay or whole-task selfapproval. Ownerfiles untouched.

### Final verified submission to original reviewer/1

Finalproductc8f219a; prior actualordinary accepted6787599 and actualIMPORT accepted
6cce06f, sourceR1accepted2c450df. Current-runtime ordinarygate accepted80c9b4d;
finalimportgate/pinmetadata/docs source promotion and complete composition now
submitted. No additional completednative loops.

2415 each Mac3.13/offlineLinuxARM3.12 pass,8native deselected, actualbranches
85.5528%/85.7035%. Ruff209/format/workflows,build29distribution and8 publiccleanwheel
checks on EACH platform pass. All82source/wheel/sdist/installedLinux bytes exact;
wheel e979dc694c205c6a075ca90ed2ce28dc57d9da79a28619e7aa9ca4deb9820810,
sdist b85cb1ead33e98ea658d069fc24e7ec61c0ab2040d0ab3ef7bb42c71114a101d.
[Final verification](../../../../probes/TASK-012/final-claude-verification.json),
[closure/traceability](../../../../probes/TASK-012/final-claude-closure.md) and gate
AST/source binding evidence retain exact pins/provenance/current-package scope.
Both nativecasescollect; no archivedruntime/report is an executable gate source.

Limitations: verified Linuxaarch64/glibcClaude2.1.295 only; native admission/SEND
and busy queue unsupported, common safe idle120x40 tmux fallback with busy/unsent
refusal. Directhooks delegate no cleanup authority; originalowninghelper only.
Nestedlayout/all12native migrationroutes/otherplatforms/hostedreleaseTASK-018 are
not claimed. Explicitfile-only canonical fixture is not a native source server.
Four ordinary failures and firstimport failure remain immutable/qualified. No
paid inference/hostnative/profile access/publish/push/merge/tag. Owner rootAGENTS/
LICENSE preserved unstaged. Acceptance remains with original independent reviewer.


### Final independent acceptance, reviewer/1

ACCEPT submissionac56088/productc8f219a. Alltaskcriteria verified; R1freshimport
andR2unsupportederror closed, allpriorhistory preserved. Independent2415Mac+2415
offlineLinuxARM pass/8nativeexcluded, actualbranch85.5528%/85.7035%; Ruff209format/
workflowlint/29distribution+8cleanwheel EACHplatform/82exactGit-wheel-sdist and
installedLinuxorigin pass. Actualordinary6787599 andimport6cce06f evidence remain
accepted; currentgates AST/sourcebinding verified withoutcompletednative replay.
[Finalreview/raw](../../../../probes/TASK-012/final-review/review.md).
Verified Linuxaarch64/Claude2.1.295 sixcapabilities, nativeSEND/queue unsupported,
allowed safeidletmux/busyrefusal documented. No inventednativeAPI/queue requirement;
partialrelease labels/routes/018/otherplatform remain outside thisacceptance.
Executor developer/1/originalreviewer reviewer/1/dependencies/failedbundles retained.
Move to tasks/done/developer/. OwnerAGENTS/LICENSE andpeerchanges preserved;
reviewer productedits/nativeinvocations0/no publication. Manager notified aftermove.
