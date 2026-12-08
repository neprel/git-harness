---
id: TASK-013
title: Implement OpenCode adapter
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-009", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010", "TASK-023"]
---

# Implement OpenCode adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-013/`.

Implement TUI plugin lifecycle, API transport and official history transfer.

## Acceptance criteria

- [x] Plugin registers resumed session and actual target.
- [x] Queue behavior and no implicit service launch verified.
- [x] Native import/export and resume tested.
- [x] TUI cleanup and nested discovery documented.
- [x] Viewing a verified child preserves the root registration/ID/triggers and messages address the root; unrelated root switches still retire the old activation.

- [x] Implement all common Harness methods in works/src/git_harness/harnesses/opencode/adapter.py; keep plugin.ts and native history conversion in that package.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [x] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Current executor acceptance map

Checked boxes record executor verification for Linux2.0.23 (native ARM64 evidence), not independent acceptance. This is an execution map for independent review. Historical
component records below retain their original source/failure qualifications.

| Criterion | Verified implementation/evidence | Remaining scope |
|---|---|---|
| Resumed session and exact target | [Launch](../../../probes/TASK-013/launch/findings.md), [normal resume](../../../probes/TASK-013/launch/normal-resume-findings.md), [cold Core resume](../../../probes/TASK-013/backend-startup/implementation/findings.md) | Cold component independently assessed713e09e; no correction. |
| Queue, no probe/send service launch | [Installed idle/busy/retired receipt checks](../../../probes/TASK-013/send/findings.md), [independent review](../../../probes/TASK-013/send-review/review.md) | No new gap identified by executor. |
| Native import/export and resume | [Public import recovery](../../../probes/TASK-013/public-write/findings.md), [native absence restore](../../../probes/TASK-013/missing-history/restore-findings.md), [cold export/import/resume](../../../probes/TASK-013/backend-startup/implementation/findings.md) | Actual different-harness routes belong to TASK-015; not claimed here. |
| Cleanup and nested discovery | [Public wiring](../../../probes/TASK-013/public-wiring/findings.md), [nested/default/custom launch cases](../../../probes/TASK-013/launch/cases-findings.md), [send retirement](../../../probes/TASK-013/send/findings.md) | Native TUI quit may not await callback; explicit stop/reconcile limitation documented. |
| Root/child policy and unrelated root retirement | [Native root family](../../../probes/TASK-013/root-family/findings.md), [corrected unresolved ancestry](../../../probes/TASK-013/root-family-r1/findings.md), [independent correction review](../../../probes/TASK-013/root-family-review/round2/review.md) | No new gap identified by executor. |
| Harness methods and package boundary | Linux capabilities PROBE/CONFIGURE/SEND/LAUNCH/READ_HISTORY/WRITE_HISTORY; adapter-local native logic, exact62 runtime source/wheel checks | Shell discovery without owned plugin channel is explicitly unsupported; macOS native capability is not advertised. |
| Unit/synthetic regressions | Final631e0981676 Mac/Linux tests, branch floor met, lint/build/29distribution checks; [verification](../../../probes/TASK-013/backend-startup/implementation/verification.json) | No required portable skip; one deliberate native deselection. |
| Pinned native acceptance tests | Actual installed pinned lifecycle/delivery/history oracles above use local mock provider and verified isolation | Promoted current-source opt-in tests and OpenCode case manifest independently source/dispatch assessed. Three actual815 passes plus correctedcf5 cold pass are separately qualified; outer artifact-export failure is preserved below. Incoming native routes stay empty for TASK-015; hosted gate integration stays TASK-018. |

FEATURE-011 R7/R8 requires macOS native verification before advertising that
support; optional local smoke is not a Linux task acceptance prerequisite.
macOS remains an explicit unsupported/local verification gate, without waiving
support or release requirements. TASK-015 owns all-route integration and depends
on this task; all-route completion is not an invented dependency of TASK-013.
No paid inference or user credentials/configuration are used in any native proof.

## Execution

Assigned by manager/1 as next independent implementation after TASK-012 completes current error-boundary/final verification and commits an immutable clean evidence checkpoint. Dependencies TASK-001/TASK-004/TASK-009/TASK-010 are accepted; TASK-011/TASK-012 remain incomplete and are not dependencies. Keep one implementation active. Verify exact pinned OpenCode v2 CLI/plugin/API and public source against TASK-001 evidence; do not confuse legacy opencode-ai schema or observed newer installed client with the pin. Keep native logic/plugin/resources/history inside its package, preserve license provenance and use official export/import (no direct database writes). Prove active route, resume/session switch, actual dispose/cleanup versus server remaining alive, nested discovery, bounded queued delivery and no service launch during probe/send. Use private pinned-client mock-provider fixtures with mandatory positive child syscall audit, external denial and cleanup; no user state, inference, trust bypass or guessed socket/path/body. Full native evidence and unsupported boundaries remain explicit. Any verified extension-owned runtime generation contract requires concrete evidence and manager coordination before common edits; do not reuse falsified inode authority, timestamp identity or current-owner callback guesses. Record probes/TASK-013/ and submit original reviewer/1 only after criteria verified. TASK-006 policy/TASK-018 stay open; preserve owner LICENSE and prior adapter checkpoints.

## Review

Record independent findings and acceptance or rejection.

### Initial investigation, developer/1, 2026-11-28

Started as sole implementation after final Claude checkpoint8395c5c and manager
assignment. Dependencies001/004/009/010 accepted. Read approved specs/TASK-001;
existing2.0.23 lock contains ARM artifact, but provisioning does not permit this
client on ARM yet. No native execution/product change/support claim. Record
source/pin/protocol evidence and strict test prerequisites in
[findings](../../../probes/TASK-013/findings.md).

Official npm root/ARM/x64 metadata/SRI match unchanged2.0.23 lock. Actual ARM
archive contains expected native bin/opencode, verified SRI/ELF183/SHA without
extraction/execution; TASK-001 MIT sources hash-match. Request manager approval
for narrow existing-lock ARM executable selection, keeping Node/pins/locks/others
unchanged. Source release/API compatibility investigation continues independently.

### OpenCode Linux arm64 test provisioning approval, manager/1, 2026-11-28

Approved only the existing Linux aarch64 executable selector
node_modules/@opencode/cli-linux-arm64/bin/opencode for locked2.0.23. Manager
checked unchanged lock SHA and recorded root/ARM/x64 official version/URL/SRI
matches; archive report identifies ELF183 and expected binary SHA256. Keep all
versions, Node22.19.0, lock bytes, other clients and x64 behavior unchanged. Verify
actual installed binary/hash/architecture before use, during disposable setup.
No native execution until fresh mandatory positive child syscall audit, external
IPv4/IPv6/DNS denial and strict loopback mock-provider confinement pass. Preserve
failed/inconclusive probes and cleanup. This selects a test artifact, not API/plugin
compatibility or support approval. Verify exact native source/tag separately from
the session-migrate reference revision. No new runtime dependency/common change;
original reviewer verifies final native evidence, TASK-018 stays open.

### Native confinement and trace privacy checkpoint, developer/1, 2026-11-28

Test-only ARM selector23e4660 passes38 focused/1082 portable tests; exact binary/
private image provisioned without native execution, then no-client audit passes.
Native version/help pass, fixed run fails external DNS audit (retained/redacted
trace, no acceptance). Pause further native calls. Synthetic controls prove
effective-v/-s0 hides all payload bytes while retaining full socket metadata;
external attempts bothfamilies/UDP/DNS and missing/empty/malformed evidence refuse.
All control containers removed, artifact credential scan passes.
[Findings](../../../probes/TASK-013/findings.md) distinguish invalid early
oracles and final proof. Generic foundation adoption awaits manager review.

### Metadata-only trace option approval, manager/1, 2026-11-28

Manager inspected synthetic control6 report, effective argv (21 invocations),
allowed traces and control source at the actual strace hash. Approved the narrow
generic test-foundation change to effective -v -s0, with no sanitizer or audit-rule
relaxation. It suppresses all nonaddress quoted bytes while expanding full
sendmsg/sendmmsg arrays. Retain address/port/fd/length/error/PID metadata, positive
grandchild control, actual IPv4/IPv6/UDP/DNS denial and external-attempt rejection.
Add meaningful regression assertions, including mixed message arrays with a later
external destination, payload first-byte absence, and exact option precedence.
Missing/empty/malformed controls here test the positive preflight; do not claim
that a legitimate zero-network version command must itself have a nonempty trace.
Native operations with provider traffic still need observed native loopback trace
evidence as well as provider records. Verify new exact source synthetically before
native reuse, scan pending artifacts without printing payloads, preserve failed
controls/redacted initial trace and immutable proof. Reviewer independently checks
this TASK-018-relevant infrastructure snapshot; no runtime/public capability change.

Manager-approved generic test-foundation35c8e36-v/-s0 passes exact-source full
synthetic controls (including later-external mixed batches),40 focused/1084
portable checks and lint/format. No runtime/common guard/capability change.
Positive precheck must have traffic; version-only command may have none. Provider
probes require actual loopback trace plus provider evidence. Native2 script is
prepared with source-verified models-fetch disable; earlier native failure stays
failed. Notify manager with immutable infrastructure snapshot before reuse.

Native-initial2 now passes exact-pin help/version and fresh standalone fixed
turn, strict no-payload full child audit, actual provider-port trace/two auxiliary+
main requests/no rejects and container removal. Source-verified catalog-fetch
disable is fixture-only. No TUI/plugin/queue/lifecycle/history acceptance yet.

Recorder TUI, explicit persistent-backend/two-view same-ID replay, and busy
HTTP queued-follow-up probes now pass with actual local provider/socket proof.
View cleanup differs from backend shutdown; replay adds no inference; queue
admission while held adds no model call and follow-up completes after release.
Native public export retained. Exact scope/limits in findings; no activation
authority, public adapter wiring or task acceptance.

Official transfer protocol probe passes fresh-ID import/readback, conflict409
without replacement, same-ID real TUI continuation/prefix and provider context.
Corrected recorder-only A->B->A phase probe passes with distinct frozen extension
callback UUIDs across same-native-ID reentry. Earlier optional-command failures
stay failed. Closure observation is not durable revocation/attestation; no common
change or public adapter capability. Findings document remaining proof gaps.

Private pure2.0.23 transfer codec now passes actual official import/export plus
rich/summary TUI resume, repeated text, image and colliding tool linkage,
duplicate409/no-model import and incremental-prefix checks. Failed compaction
normalization assertions are retained; corrected output matches native schema.
Actual sanitized native fixtures and strict malformed/pending/cursor tests are
included. Verification/checkpoint details remain in
[findings](../../../probes/TASK-013/findings.md). Public adapter/capabilities
remain empty; no generation/ownership/common/API-storage contract approved.
TASK-013 remains assigned and incomplete.

Codec checkpoints07ead1f/6e592f0 pass1144 portable tests on macOS/Linux,
actual branch86.1744%/86.4718%, lint/format/build and29 installed checks.
Exact final-module native-codec5 official import/resume/context probe passes;
all owned containers removed. Full task and activation authority remain open.

Recorder-only exact-witness HTTP checks now pass actual ABA/hot reload and
concurrent-view/abrupt-death phases; native backend remains separately alive/busy.
This is not exclusive logical-writer authority, authenticated response origin or
registered-label protection. Unknown after endpoint loss stays unknown; no
neutral contract proposal/common/public capability change. Corrected actual
root-plugin discovery from both nested launch directories passes; failed
accumulated-row oracle is retained. Findings record source-level origin and
handoff/platform gaps. Task remains incomplete pending those interfaces.

Private protocol b791be6 adds explicit literal-loopback, no-autostart/retry,
bounded-budget API activity/queue/export/official fresh import with exact native
readback. It passes72 focused/1216 macOS portable checks and native-api3 with
held busy queue, rich/summary import/resume, duplicate409 and closed-server
unknown/no launch. Earlier fixture failures are retained. This is consistency
checking, not authenticated peer/activation/writer authority; no projection
sidecar or missing-history attestation. Linux exact-revision check passes1216 tests, actual branch86.5924%; macOS86.3020%. All owned containers/checks ended. Lifecycle authority, authenticated peer/helper handoff, live-process unknown cleanup and logical-writer exclusion remain unproved; manager scheduling/decision coordination is required before public integration.

Manager-requested source-only peer feasibility: HTTP witness listener runs in
the real native TUI plugin (Python is its client). Exact source/SDK declares
builtin Unix Bun.listen without a new dependency/daemon. Exact binary AF_UNIX,
SO_PEERCRED TUI binding and immutable helper acknowledgement are unverified;
no native control started. [Report](../../../probes/TASK-013/peer-feasibility.md)
bounds next experiment and retains unknown/reload/logical-writer limitations.

## Manager scope: peer-bound control

Source-only checkpoint `2342092` supports one private Linux ARM experiment; see
[feasibility](../../../probes/TASK-013/peer-feasibility.md). Use the exact
pinned native binary in the existing isolated Docker fixture. The real TUI
plugin must own a private pathname AF_UNIX listener (0700 parent, 0600 socket),
using existing runtime APIs, no dependency or helper daemon. Preserve mandatory
positive child audit, external denials, fixed provider and normal native consent.

Verify actual bind/accept/close and kernel SO_PEERCRED against independently
expected native TUI PID, UID, OS birth, namespace and executable hash; recheck
identity around each bounded exchange. Require immutable expected view/token/SID
in requests and helper acknowledgements. Capture old callback values before any
gate; never obtain their owner identity from a newer descriptor or current label.
Test same-process A-B-A, plugin reload, concurrent views, abrupt death, a wrong
process listener returning forged current, unknown tokens, mismatched/replayed
acknowledgements and malformed/oversized/timed-out frames. A replay must not
authorize a different activation. Endpoint loss remains unknown. Record explicit
limits if a case cannot be proved. Separate native logical backend writer/busy
state from view revocation throughout. Remove owned sockets/processes/containers.

This scope permits probe artifacts only. Do not implement registration, stop,
lease replacement, common contract changes or public capabilities. Do not claim
exclusive writer authority or macOS support. Submit an immutable evidence
checkpoint for independent review before any proposed product integration.

Scoped peer experiment completes defined assertions with actual native Bun Unix
listener, kernel TUI peer identity, frozen old callback/helper acknowledgement,
ABA/reload, concurrent/abrupt-death and malformed/oversized/timed-out frames.
Replay checks use actual acknowledgements in the validator; wrong-process forged
current is configured but rejected before any request/response is delivered.
Endpoint loss stays unknown and backend remains separately alive/busy. Concrete
limits and reproduction: [peer findings](../../../probes/TASK-013/peer-bound/findings.md).
Prepare immutable snapshot for original reviewer independent evidence review;
no task completion, neutral proposal or product integration is claimed.

### Independent peer-bound evidence review, reviewer/1, 2026-11-28

Verified exactb433be6 scoped evidence. Independent exact-script native replay
passes12 first-view/14 concurrent/death controls. A separate test-plugin-only
on-wire attack run refuses stale challenge, foreign token, duplicate key and old
activation acknowledgements from the verified native peer. Strict audit/denial,
five fixed provider requests per run and complete owned cleanup pass.
[Assessment and reproducible raw evidence](../../../probes/TASK-013/peer-bound-review/review.md).
No correction requested to the qualified evidence. This is not registration/stop,
neutral-contract, adapter or full-task acceptance. View exchange remains separate
from logical writer activity; integrated origin/label/mutation/cleanup/platform
boundaries remain unproved. Task stays assigned/incomplete; reviewer native runs
have ended and both containers are removed. LICENSE preserved.

### Source-only next bridge scope while TASK-023 is reviewed

Optional Core interfacea07b4e1 mapped to existing pinned peer fixtures in
[findings](../../../probes/TASK-013/findings.md). Smallest candidate is one
private real-Core enrollment bridge with native closure-owned helper/channel,
full final label/transaction binding and exact immutable callback receipts.
Actual helper-origin/channel and installed-code provenance remain first proof
gates; existing server-peer witness alone does not establish them. Durable
route/recovery/resource/trigger gates and quit-ordering limitation are explicit.
No native run/product/common/config/capability change now. TASK-023 corrections
take priority; implementation waits for its acceptance and concrete manager scope.

## Next implementation scope after TASK-023 acceptance

Owner clarified: implement the specified local harness interaction simply; do
not expand the project into security research or authentication infrastructure.
This scope supersedes the earlier elaborate probe plan, preserved in Git.
TASK-023 must be independently accepted before this integration starts.

Implement the smallest real OpenCode plugin-to-Core registration bridge using
the existing native lifecycle/subprocess APIs and approved optional contract.
Use actual native session/route, fixed target, process identity and captured
activation token. Verify context from the running native integration; do not
accept arbitrary copied JSON as current-session evidence. Bind the final Core
label/transaction back to that activation and retain it immutably for callbacks.
Prefer ordinary owned subprocess pipes and existing mechanisms; add no separate
broker, credential store, daemon or generic authentication framework.

Verify the required application behaviors: current-session init, repeated init
preserving its label, session switch only after exact old activation revocation,
and delayed old cleanup leaving a newer owner untouched. Missing state remains
unknown; preserve deadlines, restrictive endpoint permissions and bounded I/O.
Keep backend writer/history rules separate. Do not claim automatic quit cleanup,
reload handling or delivery capabilities until their actual behavior is verified.

Use pinned native Linux Docker fixtures, normal native trust and existing test
isolation/audit controls. Registration tests need no inference. Record exact
version/source/module/image and normal exit/cleanup evidence; retain failed
runs. Tests should verify stated behavior and concrete regressions, not explore
additional hostile-code threat models. No public capability claim from synthetic
fixtures alone, no weakening of common checks to make native tests pass.

Return the concrete native integration and evidence to reviewer/1. Independent
review remains required, with no extra owner approval for routine implementation
within already approved CHANGE-004 and this clarified scope.


### Bridge source checkpoint; manager redirected to cleanup scope

TASK-023 accepted0f93f87, dependency satisfied. Started clarified minimal owned-
pipe bridge source: native captured route/token, ephemeral Python Core helper,
final enrollment/receipt and immutable delayed cleanup. Before any native run,
manager redirected developer to source-only TASK-024 GC assessment. Unverified
drafts preserved at probes/TASK-013/registration-draft/; they are not product
code or verified native behavior. Only Python import/Ruff checks ran; no tests,
TS compilation or native behavior verified. Public adapter/plugin/capabilities
unchanged. Pause this integration until manager resumes it after cleanup work.

Manager resumed this minimal integration after TASK-024 submission `fa78199`
for independent exact-snapshot review. TASK-023 dependency is accepted. Native
resources are clear; no additional owner approval is needed. TASK-024 review
corrections take priority at a safe, separately committed checkpoint.


TASK-013 resumed briefly after024 submission; no native client launched. Private
source drafts restored, adding one shared exchange deadline and deeply frozen
captured enrollment/receipt. Before tests/native execution, reviewer024 R1
returned; manager prioritizes correction. Updated unverified sources moved back
outside works/ to probes/TASK-013/registration-draft2/. Only import/Ruff checks
from prior source checkpoint; no new tested/native/adapter claim. Resume013
after corrected024 review handoff/manager schedule. LICENSE preserved.


### Minimal native Core registration component checkpoint

Product3ecf99147b76645e62d68ece486be2b77ec40802 uses actual native TUI route/
context and owned bounded helper streams to enroll final Core labels/receipt.
Pinned2.0.23/LinuxARM verifies register, repeat preserving label, same-process
A→B only after old revocation, and captured old cleanup refusing newer owner.
Zero provider calls; normal TUI0/backend retained then server0, audit/denial and
container cleanup pass. Earlier failures retained; actual Bun socketpairs
required the routine FIFO/socket stream fix. No auth framework/common change.

1441 macOS/Linux portable pass, actual branch85.6410/85.8242%; lint/format/
workflows/build/29dist and all package source bytes match the native-tested
revision. [Evidence, commands and qualified limits](../../../probes/TASK-013/core-bridge/findings.md),
[verification](../../../probes/TASK-013/core-bridge/verification.json).
All own checks/container ended; owner AGENTS/LICENSE edits preserved. Request
original reviewer/1's component assessment, not full-task acceptance. Task stays
assigned/incomplete; public registry/caps/config, external check/send, native
writer/recovery/reload/automatic quit gates remain unclaimed.

### Independent private Core bridge assessment, reviewer/1

Exact product `3ecf991`/evidence `d1e0773` qualified observations verified; no
correction requested. One unchanged pinned native LinuxARM replay passes real
Core init/repeat label, old-revoked A→B new label, delayed immutable old callback
refusal, TUI0/backend-retained then server0, provider0 and full audit/cleanup.
Independent1441 macOS portable tests and Ruff/format pass; all52 native product
hashes match exact commit. [Assessment and evidence](../../../probes/TASK-013/core-bridge-review/review.md).
Private component only: no public capability/config/external check/send/admission/
quit-cleanup/history-writer/reload/race/platform acceptance. Task stays assigned
and incomplete; original failures and native limits preserved. Reviewer checks
and container ended; developer native resource released. AGENTS.md/LICENSE
and peer work untouched.

### Owner clarification: smart target/from references

Owner requested bounded completion of omitted .harness/agent.json for target
and from paths, including absent candidates. Current FEATURE-002 R1/FEATURE-003
now define completion, explicit-file preservation, configured names and normal
missing-registration errors without side effects. Apply the reviewed existing-
registration context interpretation: canonical file aliases inspect the exact
validated captured runtime context, without changing NEW discovery/launch rules
or recovering positive ownership from retained ledgers. This resolves the
reported file-alias ambiguity; no new fields/protocol are authorized.

Implement this shared reference-resolution correction within current TASK-013,
with ordinary regressions for directory/file aliases, from-based replies,
configured names, missing paths, current/unknown exact proof and unchanged new-
launch semantics. Include worker/GC consumers where their same-file lookup is
affected; do not simply remove launch checks globally. Reviewer's normal source
assessment remains required before acceptance. No new task/change artifact.


### Private external binding/check component checkpoint

Product3ea7dcb40a817dda0ce2aa89c2747fe91c474bc3 reuses native-owned state and
read-only Unix witness for exact challenged enrollment verification; existing
API provides separate captured-backend activity, with no stored credentials.
Actual pinned Linux TUI verifies external common check via private test adapter,
B worker gate/stale-A callback preservation, witness loss→unknown/refused new
worker/deferred existing worker, unchanged registration bytes and normal cleanup.
Native provider0/full audit pass. Incorrect first fixture exception oracle is
preserved failed; existing Core unknown behavior is retained unchanged.

1444 macOS/Linux portable pass, branch85.2666/85.4827%; lint/format/workflows/
build/29dist and53 package-source byte matches. [Evidence and scope](../../../probes/TASK-013/core-witness/findings.md),
[verification](../../../probes/TASK-013/core-witness/verification.json).
Original reviewer component assessment requested, not full-task acceptance.
Task remains assigned/incomplete and public caps/config/registry unchanged.
Directory-target proof only; direct-file captured-context conflict reported to
manager, no common/spec correction or weakened launch guard. All own checks/
containers ended; owner AGENTS/LICENSE preserved.

### Independent external witness component finding, reviewer/1

Exact `3ea7dcb`/evidence `803527b` requires R1 correction: owned-helper verify
returns revoked when exact enrollment remains but endpointCurrent is false;
external listener correctly returns unknown. Core automatic cleanup accepts
revoked. Submitted dispose-based loss fixture does not cover this running-helper
path. [Concrete source evidence and small correction](../../../probes/TASK-013/core-witness-review/review.md).
Independent8 bridge/witness tests/Ruff pass;53 native source hashes exact.
No independent native run, product/spec edit or task move; no new owner decision.
Original qualified observations and failed runs preserved; TASK-013 remains
assigned/incomplete. Native resource clear, AGENTS.md/LICENSE untouched.

### Witness R1 correction, developer/1, 2026-11-28

Reviewer6dd28dc helper endpoint-loss classification corrected at product
`51b352faf3fef5e368b0f50ffe6811e0e21874db`; shared endpoint check returns unknown
for missing/replaced socket before captured callback cleanup. Ordinary actual-TS
helper regression fails on original3ea7dcb and passes corrected source;8 focused
Python tests/Ruff pass. [Evidence](../../../probes/TASK-013/core-witness-correction/findings.md).
No native replay or change to prior qualified native reports, common protocol,
manual explicit stop or public capabilities. Return this component to original
reviewer; TASK-013 remains incomplete/work. Smart-reference work is separate.

### Independent witness R1 correction assessment, reviewer/1

Exact `51b352f` resolves `6dd28dc` R1: helper uses the same positive endpoint
guard as external verification. Unchanged actual-TS/local-Bun fixture passes
current/missing/replaced callback checks; exact old3ea7dcb control fails.
Independent8 Python tests/Ruff pass. [Review and exact results](../../../probes/TASK-013/core-witness-review/round2/review.md).
No further scoped correction requested; no native replay/full-task/public
capability acceptance. Prior native evidence stays qualified at its exact
revision. Task remainswork/incomplete; smart-reference changes separate.
Native resource clear; AGENTS.md/LICENSE and peer work preserved.

Owner reiterated that .harness/agent.json are defaults only. Shared target/from
completion and native/worker/GC consumers must use the validated captured
Environment DIR/FILE values; keep defaults centralized. Cover configured names
including FILE without .json and explicit file references under different caller
conventions. This clarifies existing FEATURE-001 R6/FEATURE-002 R1, not new public
parameters or a separate process/artifact.

### Shared reference correction checkpoint, developer/1, 2026-11-28

Owner-approved configured target/from correction implemented at code3c8a108b;
documentation-only65ae30e2. Exact descriptor-bound captured context now survives
canonical directory/file/symlink references; strict new launch/invocation guard
remains. Missing proof remains unknown without ledger repair. Shared configured
completion/worker/GC paths covered, including FILE without JSON suffix.
1449 portable tests pass on macOS/LinuxARM; Ruff/format/workflow/build and29
installed distribution checks pass. No native runs/new capabilities. See
[reproducible evidence](../../../probes/TASK-013/references/findings.md).
Return scoped component to original reviewer for normal source assessment;
TASK-013 remains work/incomplete with native acceptance still outstanding.

### Independent shared-reference component finding, reviewer/1

Exact `3c8a108`/docs `65ae30e2` requires R1 correction: resolver filename/.json
inference precedes actual directory lookup. Existing project.json directory or
role1 directory with configuredFILE=1 misses its valid nested registration;
init/run create=True also errors. [Reproduction and source review](../../../probes/TASK-013/references-review/review.md).
Independent176 focused tests/Ruff pass; suites miss these ordinary directory
cases. No new requirement/native run/product edit or task move. Small resolver
correction returns to original reviewer/1; TASK-013 remains work/incomplete.
AGENTS.md/LICENSE and peer changes preserved.

### Shared reference R1 correction, developer/1, 2026-11-28

Reviewer91bea32 directory classification fixed at508f999aba4f840b8b2056c553c891c7713449ac.
Existing directory type precedes absent filename inference.179 focused checks,
Ruff/format and unchanged original reproduction pass; three ordinary directory
regressions added. [Evidence](../../../probes/TASK-013/references-correction/findings.md).
Prior1449 full/29 distribution results stay qualified at3c8a108b; no native or
public support claim. Return exact correction to original reviewer, taskwork.

### Independent shared-reference R1 correction, reviewer/1

Exact `508f999` resolves91bea32 R1: existing directory classification and original
read/create=True reproduction verified.179 independent session/activation/GC
tests and Ruff/format pass under3.13. [Review/evidence](../../../probes/TASK-013/references-review/round2/review.md).
No further scoped correction requested; previous full/native evidence retains
its exact revision qualifiers. No new native/full/build campaign/product edit.
TASK-013 stayswork/incomplete; public/native capability acceptance separate.
AGENTS.md/LICENSE and peer changes preserved.

### Installed public registration/probe checkpoint, developer/1, 2026-11-28

Product42e71ab56cc5415d98b438f04505b0320caf0923 wires owning-package config/resources
and fresh public probe on Linux2.0.23. Actual installed wheel: three regular/nested
TUIs, custom non-JSON FILE, nine alias checks0, normal exits/backend alive, deadview
unknown5, explicitstop0/server0/provider0; exact final audit/denial/cleanup pass.
Required captured sync-before-stop attempt has ordinary failure-order regression;
no native quit-await/history durability claim.1457 Mac/Linux tests, actualbranch
85.3615/85.5762%, lint/workflow/build/29dist;54 packagefiles matchwheel/sdist/native.
[Evidence/reproduction/limits](../../../probes/TASK-013/public-wiring/findings.md).
First fixture-import native failure remains failed;873524d5 pass stays separate.
Original reviewer assesses scoped component. Task remains incomplete/work; no
SEND/run/history/macOS/full native acceptance. Next approved native SEND work
uses exact SID/actual receipt with fresh pre/post immutable current proof under
Corelock; no new public fields, native auth payload or broker required.

### Independent installed public registration/probe assessment, reviewer/1

Exact `42e71ab` qualified component independently verified; no correction.
One unchanged installed-wheel/LinuxARM native replay passes public config/repeat,
3root/nestedcustomname TUIs,9directory/file checks, normalTUI0/backendalive/
deadviewunknown5/explicitstop0/serverEOF0/provider0/full audit/container removal.
All54 embedded wheel source bytes exact. Independent1457 macOS portable tests/
Ruff/format pass. [Assessment and evidence](../../../probes/TASK-013/public-wiring-review/review.md).
Shutdown sync-before-stop ordering verified by ordinary tests only; no native
quit-await/history success claim. TASK-013 remainswork/incomplete; SEND/history/
run/reload/race/macOS/all-route acceptance remains separate. All reviewer checks
ended; native slot released. No product/spec changes; AGENTS.md/LICENSE preserved.

### Native SEND and retained lifecycle checkpoint, developer/1, 2026-11-28

Productb4a45d715ba03c03c0bfb839f87ada48b6197832, docs-onlydb2d6cf3. ExistingAPI queue
is bracketed by exact pre/post CURRENT proof underCorelock; real receipt required,
postloss/retirement ambiguous→uncertain/no retry. Receipt-created callbacks retain
oldowner afterhome; ownretirement cleanup serialized before successorinit; native
env frozen. No new wire fields/broker/contract/dependency.
Installednative secondrun passes idle/busy CLI0, controlled actual postreceipt
home→revoked→command5/oneAPIattempt, officialexport3inputs once/FROMUnicode;
retiredownreal1h timercleaned, bytesunchanged, TUI/server0/provider3fixed/no paid
inference/audit/denials/rm.1471 Mac/Linux,102focused,29dist/55sourcehashes match.
[Exact evidence, failures, reproduction and limits](../../../probes/TASK-013/send/findings.md).
Firstnative timerfixture timeout remainsfailed; Linux one manual-stop failure
unreproduced6isolated/finalfullpass, no stop relaxation/causeclaim. Childpolicyheld
withmanager; no root-onlyfilter. Return scopedcomponent originalreviewer; taskwork/
incomplete, no run/history/Mac/018/fulltask acceptance.

### Owner clarification: preserve main session while viewing subagents

Owner agreed to retain the main/root registration. FEATURE-009 R1 now defines
root-family eligibility: no separate child registration, same root label/token/
triggers across verified descendant views, messages target root, unrelated root
switches use existing retirement/new-owner behavior. Unknown ancestry stays
unknown; do not guess that a viewed SID is root. Apply inside OpenCode only,
without new common fields/protocol or a blanket unapproved root-only filter.

Pinned SDK data.session.root is a method following cached parentID metadata,
not a boolean flag; root(sid)==sid alone does not prove root when metadata is
missing. Use actual verified metadata with existing native APIs. Normal tests
cover root→child→root stability, background child events, root-directed delivery,
unrelated root switch and incomplete metadata. Preserve the current SEND
checkpoint for its independent review; implement this clarification separately
within current TASK-013 and coordinate native resources with reviewer/1.

### Independent SEND component assessment, reviewer/1

Exact `b4a45d7`/docs `db2d6cf3` qualified SEND/lifecycle observations verified;
no correction requested. One unchanged installed native LinuxARM replay passes
idle/busy CLI0, heldprovider1→1, realreceipt/officialhome/revoked→uncertain5
with oneAPIattempt,3exactexportinputs once, retiredown1h timercleanup, TUI0/
server0/provider3/audit/container removal.55wheel source files exact.
Independent1471 macOS tests/Ruff/format and2Bun callback/endpoint fixtures pass.
[Assessment and evidence](../../../probes/TASK-013/send-review/review.md).
Prior failures remain qualified; no root-cause claim for prior isolated Linux
stop failure. Component only; childpolicy/run/history/reload/Mac/allroute/full
TASK-013/018 remain open. All review checks ended/native slotreleased.
No product/spec edit; AGENTS.md/LICENSE preserved.

### Owner-approved canonical launch target handoff

Owner explicitly confirmed the proposed internal-interface change. FEATURE-003
R1/FEATURE-002 R4 now require LaunchRequest.registration_path (canonical selected
Target.path), distinct from launch cwd. Native adapter conveys that exact file in
one private child-startup value through existing LaunchPlan.environment; native
prepare snapshots it once, validates the exact file/native launch inputs and uses
it as a file, not a new directory prefix. Existing Core launch.json checks remain
where applicable during registration/launch; no new prepare-time authority gate
or predecessor requirement is imposed on a fresh empty target. Public CLI and three public environment
settings stay unchanged. Ordinary native startup without this handoff retains
configured lookup. No new file format, intent, registry, broker or auth mechanism.

Implement this minimal shared field/caller update and adapter-owned transport in
current TASK-013; update existing fake/other call sites coherently. Normal tests
must distinguish two explicit registration files with one cwd, default/custom
DIR/FILE launches (including no .json suffix), unchanged parent environment,
stripped inherited context, malformed/conflicting provided handoff refusal and manual native
startup without a Core handoff. Retain current new-launch/owner/history rules.
The earlier read-history result-context correction is already authorized by the
captured-context clarification and stays separate from this launch handoff.
Independent review remains required; no further owner confirmation is needed
for these specified implementation choices.

### Existing history read context correction, developer/1, 2026-11-28

Approved shared reference rule follow-through at1e0ddee27a9dacab4b1ccb291946c4d44805d113:
read identity compares exact captured NativeSession request; new materialize/import
checks retain strict requested Target context.143 activation/sync cases/Ruff/format
pass, including correct-root alias checkpoint and wrong-result-context refusal.
[Evidence](../../../probes/TASK-013/history-context/findings.md). No new fields,
ledger reconstruction, native/full/build claim. Scoped component originalreviewer;
root-family and newly owner-approved launch registration_path are separate work.

### Independent shared history read-context assessment, reviewer/1

Exact `1e0ddee` scoped correction verified; no correction requested. Read result
checks captured NativeSession request, while all new-write/materialization
identity calls retain strict requested Target context before readback.
Independent143 activation/synchronization tests/Ruff/format pass under3.13.
[Assessment and evidence](../../../probes/TASK-013/history-context-review/review.md).
No native/full/build repetition/new fields/product edits/task move. Prior
evidence keeps exact revision qualifiers; TASK-013 incomplete. Launch/rootfamily
implementation separate; AGENTS.md/LICENSE and peer work preserved.

### Root-family component checkpoint, developer/1, 2026-11-28

Productd750b8311e55bd64a03063996b7ce8a887f3ea46 applies approved root-family rule.
Actual installed native initialgrandchild→root binding; descendant/background
views preserve bytes/enrollment/endpoint/real1h timer;2 public messages rootonce;
unrelatedroot retires timer/newowner; returningroot freshtoken. Normal TUI/server0,
2fixed provider calls/audit/denials/rm. First fixture child-history decoder refusal
preservedfailed; second raw native export observation passes without productchange.
1473Mac/Linux, Ruff/format/build/29dist,55sourcefiles match. SDK ancestor metadata
must be available; missing ancestry staysunknown, no root(sid)==sid shortcut.
[Evidence/reproduction/limits](../../../probes/TASK-013/root-family/findings.md).
Original reviewer scoped assessment requested; taskwork/incomplete. Approved
exact-file launch field/handoff next. Root AGENTS.md/LICENSE preserved.

### Root-family R1 correction, developer/1, 2026-11-28

Confirmed a62a9bb corrected atedd5338b0181d7c6e73706c1dc83f5d116a83876:
actually viewed unresolved ancestry survives returnA; only verified samefamily
resolution restores originalCURRENT; verified unrelated interval retires old
activation before freshA. No common/wirefield/policy change. ActualTS fixture
originald750 fails/correctedpasses, multiplepending/ownhelper/external witness
and retained cleanup regressions pass;214 focusedPython/Ruff/format pass.
[Evidence/reproduction](../../../probes/TASK-013/root-family-r1/findings.md).
No newnative/full/build claim; original evidence retains exact qualifiers.
Return scopedcorrection to originalreviewer; taskwork/incomplete/native slotclear.
Independent launch field/selection checkpoint4b5a1ef has50 focusedtests; public
LAUNCH remainsdisabled pending wiring/nativeverification. RootLICENSE preserved.

### Independent root-family component interaction finding, reviewer/1

Exact `d750b83`/evidence `7e454df`: verified-family owner policy is implemented,
but R1 source gap remains for SEND continuity. A→unknown-ancestry X→A restores
CURRENT for same token without resolving X; sender pre/post samples can miss
that eligibility gap. Existing actual-TS fixture explicitly permits same receipt
after unknown; hydrated native positive does not cover this interval.
[Concrete source assessment](../../../probes/TASK-013/root-family-review/review.md).
Both unchanged Bun fixtures independently pass; no native/full/build campaign
needed. Manager/developer notified before new constraints; retain choiceA and
existing unknown/no-retry semantics, no wirelabel/broker. No task move/new policy/
product edit; native resourceclear, AGENTS.md/LICENSE and peer work preserved.

### Independent root-family R1 correction assessment, reviewer/1

Exact `edd5338` resolvesa62a9bb: actualviewed unresolved ancestry persists across
returnA; samefamily resolution preservesreceipt, unrelated resolution retires/
freshens. Independent actualTS/Bun correctedPASS/old d750FAIL, multiplepending/
external+helper unknown and unchangedcleanup fixtures pass.214 focused Python
checks/Ruff/format pass. [Assessment/evidence](../../../probes/TASK-013/root-family-review/round2/review.md).
No further scoped correction requested; no native/full/build campaign or new
Core/wire/policy change. Earliernative/full evidence remainsqualified. Separate
launchsource not accepted by this verdict; TASK-013 work/incomplete. Nativeclear,
AGENTS.md/LICENSE/peer work preserved.

### Former-source context reuse checkpoint, developer/1, 2026-11-28

Approved D4 source follow-through3ebeac7bf07dac4f6413d0bbf888ec364edd06b5:
former read preserves exact genericcapturedcontext; equivalent repeatedview refs
use stable readlocator, distinctcontexts uncertain. Launch checks every distinct
retainedenrollment within originaldeadline; barelegacy onlyunreferenced. Selected
proof first/strict/no ledgerrepair; no nativeparser/newfields/schema/newwritechange.
183focused/1506MacLinux pass, branch85.3814/85.5932%, Ruff/format/workflow/build/
29dist/56packagebytes match. Precedingimmutable1fdb control8FAIL/2preservationPASS.
[Evidence/reproduction/limits](../../../probes/TASK-013/former-context/findings.md).
Return scopedcomponent originalreviewer; no newnativecampaign/capability acceptance.
Taskwork/incomplete; history adapters/resume/backend-profile lifetime still open.
All checksended/nativeclear; rootAGENTS.md/LICENSE preserved.

### Remaining first-start launch cases/guidance, developer/1, 2026-11-28

Exacta3ff2f2 runtimebytes7d: fourinstalledpublicruns PASS twoexplicitfiles/samecwd,
nesteddefault/nestedcustomstate/record. Exactfile/nativePID/cwd, strippedinherited
selection/unchangedparentenv, no previewmutation, check0/Coremessageonce/export
each; firstfile/proof preserved;4CoreTUI0/backendalive/native-service-stop0/
provider12fixed/audit/denials/rm.56runtimebytes match. FirstnonGitnesteddiscovery
failure retained with2positiveRootcases; sourceclassifies native projectboundary,
not blanketGitprereq. Owningconditionalconfigguidance1fdb5d8 has4focused/Ruff/format
pass; no newnative/full claim forwarning-onlychange. Resume-preview5/unknown/no
spawn afterviewexit/backendalive remains observation; existingguards unchanged.
[Evidence/source/reproduction/limits](../../../probes/TASK-013/launch/cases-findings.md).
Return scopedcomponent originalreviewer; taskwork/incomplete/nativeclear. History
former-reference context reuse is next coordinated source step; no newinterface/
schema/current-authority inference. RootAGENTS.md/LICENSE preserved.

### Exact launch selection/managed connection checkpoint, developer/1, 2026-11-28

Product7d1cf41b4a8bfb70c8ea1dcb4ecbff038dfa1a60; docs-onlya3ff2f2. Approved
registration_path/private exact-file handoff and publicLinuxlaunch; owning native
Service.Info compatibility matches capturedbackend/profile/PID/URL/version,
passwordmemoryonly; existingCoreguards retained. Source10f runtimecreationfix
independentlyverified. SAME gated installedcontroller:10f exactfile/nativechild
enrollment succeeds/check5;7d onlywitness.py packagechange givescheck0/availableTrue.
Core/TUI0/backendalive/native-service-stop0/provider2fixed/audit/denials/rm.
1496Mac/Linux, branch85.3191/85.5319%, Ruff/format/workflow/build/29dist;56runtime
files match native/wheel/sdist. All priorfailed/ungated/duplicatecontrols preserved.
[Exact evidence, source, reproduction and limits](../../../probes/TASK-013/launch/findings.md).
Originalreviewer scopedassessment requested; taskwork/incomplete. Native twofile/
default/customDIRFILE/resume cases remain; no history/Mac/018/full acceptance.
All checksended/nativeclear; rootAGENTS.md/LICENSE preserved.

### Independent common launch-runtime creation assessment, reviewer/1

Exact `10f4145` new-runtime0700 creation before nestedlease verified under actual
umask022; existing0755 remains unchanged and private_runtime refusal preserved.
141 independent launch/activation tests/Ruff/format pass (3.13).
[Assessment/evidence](../../../probes/TASK-013/launch-runtime-review/review.md).
No correction requested; Service.Info draft and native replay excluded. No new
native/full/build campaign, product/spec edit or task acceptance. TASK-013 stays
work/incomplete; developer retains separate native slot. AGENTS.md/LICENSE and
peer changes preserved.

### Independent exact-launch/managed connection assessment, reviewer/1

Exact `7d1cf41`/docs `a3ff2f2` qualified component verified; no correction.
Owner-approved canonicalrequest/privatechildenv/stripping/cwd separation and
existing-phase guards reviewed; captured native Service.Info connection source
verified. One unchanged installed native replay enrollsexactone.json, public
check0, previewnomutation, Core/TUI0/backendalive/service-stop0/provider2/audit/rm.
Samegatedcontroller/witness-only control delta and56wheel sources verified.
1496 independent macOS tests/Ruff/format pass. [Assessment/evidence](../../../probes/TASK-013/launch-review/review.md).
Native twofile/default/custom/resume/history/Mac/fulltask remainseparate; failed
controls preservequalifiers. All reviewer checks ended/native slotreleased.
No product/spec edit or taskmove; AGENTS.md/LICENSE/peer work preserved.

### Independent remaining first-start evidence / guidance review, reviewer/1

Evidence85fab0a/archivea3(runtime7d)/guidance1fdb5d8 assessed; no correction to
qualified claims. Four installed firststart cases, exactfile/cwd/check/message/
export/normalexit controls and56package bytes checked against exact capsules.
Firstsecond product identical; isolatedGitboundary/controller-only correction
verified; firstnonGitnestedfailure preserved. Conditionallocalcwdconfig guidance
matches pinnednative source, no Gitprerequisite.4 independent configtests/
Ruff/format pass; no new native/fullcampaign. [Assessment](../../../probes/TASK-013/launch-cases-review/review.md).
Resume5/nospawn remains unmet acceptance item, no savedresumesupport inferred.
TASK013 work/incomplete, nativeclear; AGENTS.md/LICENSE/peer work preserved.

### Independent former-source context assessment, reviewer/1

Exact `3ebeac7`/evidence `641e379` generic routing verified; no correction.
Selectedstrictfirst/no ledgerrepair, fullcapturedread-context equivalence/stable
locator, distinctcontext uncertainty and ALL distinct writerreferences/shared
budget checked.1506 independent macOS tests/Ruff/format pass; oldcontrol source
origin/qualifiers and exactLinuxarchive provenance inspected.
[Assessment/evidence](../../../probes/TASK-013/former-context-review/review.md).
No native campaign/schema/authority/newwrite change. Native history/resume/profile/
Mac/allroute/fullTASK013 remainopen; taskwork/incomplete, nativeclear.
No product/spec edit; AGENTS.md/LICENSE and peer work preserved.

### Source-only cold-origin options assessment, reviewer/1

Manager-requested draft assessed against exact1fad4b6 and pinnednative sources.
Livebound read fits existinginterface; cold route remains unverified/incomplete.
Minimum persisted locator must distinguish servicefile AND effective database
(OPENCODE_DB/channel/:memory: qualify data-root-only suggestion), plus mode.
Private responder version can cover formerenrollment subset; interruptedimport
candidate still loses transient context and needs separate coordinated design.
[Assessment/options](../../../probes/TASK-013/cold-origin-review/review.md).
Observed deadview/livebackend preview5 remains distinct from untestedcoldcase.
No product/spec edits/nativecampaign/newpolicy/acceptance; peer draft preserved.

### Source-only completed launch-intent assessment, reviewer/1

Managerreported A-to-B stalehandoff supported by exact1fad4b6 source: initial
previous=None intent survives successfulA until childexit, then cannot match
predecessorA. FEATURE002R4 permits completion retirement after freshregistration.
[Minimal correction boundary](../../../probes/TASK-013/launch-retirement-review/review.md):
exactintent/childassociation/publishedproof under targetlock, no mismatchbypass;
parentpoll-only approach must address immediateA-to-B race. Unknown/duplicate/
nativeexit protections preserved. Genericrepro/correction not yet independently
verified. No product/spec edit/nativecampaign/fullacceptance; ownerchanges intact.

### Completed launch-intent correction submitted for focused assessment

Product `a184b55` retires only the exact positively completed spawn intent synchronously under the target lock, with parent fallback and exact child-exit CAS cleanup.239 focused launch/handoff/activation checks and Ruff/format pass; immutable old-source control has4 expected failures/11 preservation passes. [Evidence](../../../probes/TASK-013/launch-retirement/findings.md). No new native/full campaign claimed; request original reviewer assessment before one same-controller live-read native repeat. TASK-013 stays work/incomplete.

### Independent completed launch-retirement correction, reviewer/1

Exacta184b55 verified/no correction: synchronous exactcompletedintent retirement
under targetlock; exactpublishedruntime/enrollment/childassociation, parentfallback
and sameintent exitCAS preserve unknown/mismatch/duplicate/nativeexit behavior.
239 independentMac3.13 focusedtests/Ruff/format pass. Independently repeated
immutable1fad4b6 oldcontrol:4expectedfailures/11preservationpasses, including
actualCorechild immediateA-to-B and replacementintent exit protection.
[Assessment/evidence](../../../probes/TASK-013/launch-retirement-review/correction.md).
All reviewerchecks ended/nativeclear; no native/Linux/full/buildclaim or taskmove.
TASK013 stayswork/incomplete; owner/peerchanges preserved. Native live-read repeat
is separate, not inferred accepted from this generic correction.

### Live captured-backend history reader component submitted

Reader `1fad4b6`, completed-launch correction `a184b55` and docs `184e067`: live Linux read support with exact captured context/cursor and fail-uncertain errors.1513 macOS/Linux checks at reader source,239 focused correction checks,29 distribution checks,57 exact wheel runtime files. Single same-controller final installed native repeat passes current checkpoint/repeat then actual common formerA read after real B switch; Core/TUI0/backendalive/service-stop0/provider3/audit/removed. Both prior B-registration failures preserved and qualified. [Evidence](../../../probes/TASK-013/live-read/findings.md). Original reviewer component assessment requested; TASK stays work/incomplete. Cold origin/write/resume/Mac/full018 remain open; no schema edits authorized.

### Independent qualified live-reader assessment, reviewer/1

Reader1fad4b6/finalnativea184/docs184e067/evidence1bf9459 assessed/no correction.
117 independentMac3.13 reader/API/witness/interface checks/Ruff/format pass.
57wheelruntime sources and all3exactarchives verified; diagnostic/finalcontroller
identical, runtime delta only reviewedlaunch/session correction. Recordedpublic
sync4/repeat0 and actualcommonformerAread after realBregistration support qualified
livebackend scope. Core/TUI0/backendalive/servicestop0/provider3 with readextra0/
audit/denial/removal inspected; NO independentnative replay/full/build claim.
[Assessment/provenance](../../../probes/TASK-013/live-read-review/review.md).
Executor1513full applies1fad only;239independentretirement remainsseparate.
Cold/write/importrecovery/resume/Mac/allroutes/fulltask open. TASKwork/incomplete;
all reviewerchecksended/nativeclear; owner/peerchanges preserved.

### Cold-origin/import-context source proposal for coordination

[Concrete proposal](../../../probes/TASK-013/former-context/cold-origin-proposal.md) identifies exact noncredential private origin, v1 compatibility, optional common opaque candidate/checkpoint/launch plumbing, prefix-bound import projection receipt, :memory: and native startup/overlay constraints, approved requirement trace and separate remaining gaps. No product/interface/schema edit. Absent-backend startup remains unresolved; proposed bounded reconnect is not full TASK-013 acceptance. Independent existing-interface normal-resume source assessment can proceed without changing observed unknown5 until proof supports a correction. Manager/reviewer source assessment requested before owner decision.

### Independent existing-interface normal-resume source assessment

[Assessment](../../../probes/TASK-013/launch/normal-resume-source.md) locates observed preview5 in idle live-backend probe followed by dead-view external verification becoming UNKNOWN. Candidate correction requires both fresh inactive captured backend and positive original-view process death; keeps busy/unknown/live endpoint-loss refusal, verify_activation and cold-origin behavior unchanged. Source coordination requested before implementation/native campaign; no product/schema edit or resume claim.

### Concrete cold-origin proposal assessment, reviewer/1

602c19d sourceproposal assessed; no materialrequirement conflict in bounded
managedreplacement reconnect/v2compat/opaque candidate+checkpoint context and
prefix-bound projection receipt. [Assessment/subset](../../../probes/TASK-013/cold-origin-review/review.md).
EffectiveDB/:memory:/oldrecord behavior and exactbindingprecedence retained.
Recommend separate present reconnect/recovery needs from configdirectory and
LaunchRequest additions unless concrete savedprofilelaunch operation is included;
no speculative startupfields approved by review. Nativeoverlay/missingSID/ordering
limits sourceconfirmed; absentbackendstartup and normalresume5 remain separate.
Scoped ownerdecision required for substantialchanges; NO implementationauthority,
product/spec edits/nativecampaign/fullacceptance. Checksended/nativeclear.

### Independent live-backend saved-resume source assessment, reviewer/1

[Assessment](../../../probes/TASK-013/launch-review/review.md) appended for
launch/normal-resume-source.md. Narrow samecapturedlivebackend freshinactive plus
exactoriginalview PID/birth positivelydead fits existingrequirements; native
session.active documents absentforegrounddraininactive. Unknown/liveendpointloss
staysunknown, busyblocks, verify_activationunchanged; no backenddeathshortcut or
arbitraryexternalclient claim. Existingguards/allretainedwriters remain.
Genericmatrix and single scopednative resumeoracle needed before supportclaim.
No product/spec edits/nativecampaign/acceptance; sourcechecksended/nativeclear.

### Recovery proposal coordination boundary

Manager proposal [CHANGE-006](../../../specs/archive/CHANGE-006-native-history-context/CHANGE.md) now owns pending private origin/common opaque recovery design. It is not implementation-authorized. Approved live-reader scope remains separate. Original reviewer source assessment supports bounded normal-resume inactive-backend plus exact dead-original-view correction within existing interfaces; implementation/native verification remains to do under manager coordination.

### CHANGE-006 bounded document verification, reviewer/1

Verified proposed CHANGE006 against narrowed sourceproposal0c0c0f4 and prior
assessment. No material blocker for stated runningreplacement/contextrecovery
subset; review recorded in its Review/approval section. No future data/configroot
or LaunchRequest fields. Runtimeproof remainsrequired; absentbackendstartup,
normalresume and fulltask separate. Proposed/ownerpending; reviewer verification
is NOT ownerapproval or implementationauthority. No product/native changes.

### Normal saved-resume activity correction submitted

Product `3a86674` implements manager/reviewer coordinated existing-interface conjunction only.357 focused checks/Ruff/format pass; immutable olda184 control2 expectedfail/8 preservationpass. [Evidence](../../../probes/TASK-013/launch/normal-resume-source.md). Original reviewer focused assessment requested before one same-SID native resume oracle; no public resume acceptance yet. Owner separately approved bounded CHANGE-006; implement it after this correction checkpoint/review, with no absent-backend startup or LaunchRequest extension.

### Independent normal-resume activity correction, reviewer/1

Exact3a86674 focusedverified/no correction.357 independentMac3.13 focusedchecks/
Ruff/format pass; independently repeated immutablea184 control2expectedfailures
(dead/reusedview idlebackend)/8preservationpasses. Busyfirst/postbackendidentity/
positivedeath/deadline conjunction checked; unknown/liveendpointloss and
verify_activation unchanged. [Assessment/control](../../../probes/TASK-013/launch-review/review.md).
No native/full/Linux/buildclaim; single coordinated actualsavedresume oracle
stillneeded. TASKwork/incomplete; CHANGE006 separate. Checksended/nativeclear;
no product/spec edit, owner/peerchanges preserved.

### Normal-resume native fixture failures preserved

Exact3a866 native first run passed initialexit0/livebackend/preview0, then fixture incorrectly waited home-only prompt on resumed screen. Fixture-only readiness repeat reached same-SID resumed session/new descriptor, then failed on controller's nonexistent ActivationKey.view_token attribute (actual field token). Both exact capsules/results preserved under launch/normal-resume-{first,second}-exact.py and native-normal-resume[-second]/; unforcedcleanup/service-stop0/containersremoved. No newturn/stalecleanup/fullresume claim. Controller token field corrected locally and remaining attributes checked against actual types; request coordinated fixture assessment before any further native repeat. Product unchanged/nativeclear.

### Native saved-resume controller preflight, reviewer/1

After two preserved fixturefailures, inspected correctedcontroller SHA47803253
source/types/remainingflow against exact3a86674: token/cleanup/export signatures,
orderedprefix/newturn, providercontext, freshbinding and timerstalecleanup controls.
No further definiteAPI/assertionerror found; in-memorycompile/importintrospection
passes. [Preflight](../../../probes/TASK-013/launch-review/review.md).
NOT nativeexecution/resumeacceptance; priorfailures remainpartial, no productedit/
timeoutrelaxation/campaign. Reviewerchecksended/nativeclear; CHANGE006 separate.

### Same-backend saved-resume native component submitted

Product3a86674/docs2ffacab: final installed native oracle passes sameSID/priorcontext/newturn/freshlabel+token, preview0/unchangedproofs, stale capturedcleanup conflict6/newtimerpreserved/manualstop0, bothCore/TUI0/samebackendalive/service-stop0/provider3/audit/containerremoved.357 focused checks/29distribution/57exactwheel files; earlier2fixture failures preserved without completion claims. [Evidence](../../../probes/TASK-013/launch/normal-resume-findings.md). Original reviewer component assessment requested; all executorchecks ended/nativeclear. TASK stays work/incomplete; approved CHANGE006 bounded origin/context implementation follows, no absentbackendstartup/LaunchRequest extension.

### Qualified saved-resume native evidence assessment, reviewer/1

3a86674/docs2ffacab/evidence41b3bb0 verified qualifiedcomponent/no correction.
All3exactarchives/wheels/driver/fixture same; only readiness/token fixturefixes,
57installedruntime sources verified. Recorded publicsameSID oldcontext+newturn/
freshlabeltoken/process/prefix/providercontext/previewnomutation/sharedoldcleanup6
preservesnewtimer/manualstop0/bothCoreTUI0/samebackend/service-stop0 inspected.
[Assessment/provenance](../../../probes/TASK-013/launch-review/review.md).
Prior357independentchecks remain; NO independentnative/full/buildrepeatclaim.
Failurespreserved; samecapturedlivebackend scope only. Cold/import/write/Mac/
fulltask remainopen; TASKwork/incomplete/nativeclear/ownerchangespreserved.

### CHANGE-006 opaque read-context alias coordination, reviewer/1

[Contract assessment](../../../probes/TASK-013/cold-origin-review/review.md):
persisted candidate/checkpoint no-enrollment read may trust adaptervalidated
capturedcwd on exactharness/SID/context roundtrip; common staysopaque. Equality
alone doesNOT prove actualorigin/location/prefix. Current/enrolled bindingcwd and
newwrite/launch targetcwd strict; no selectedproofrepair/contextfallback. Preserve
candidate context through verify_import/inactive_import without aliascwd recheck.
Focused alias/negative/projection/writer tests needed; no approval of unsubmitted
productdraft, no product/spec edit/nativecampaign. Checksended/nativeclear.

### CHANGE-006 common context implementation checkpoint

Productcb58947 adds optional opaque NativeSession/checkpoint/candidate persistence, exact equality/promotion/recovery and narrowly scoped alias read-context roundtrip; selected/enrolled/newwrite cwd and selected proof precedence remain strict.260 focused/1552 full macOS checks pass; immutable Linux check in progress. [Evidence](../../../probes/TASK-013/history-context/findings.md). Native v2/origin/actual restart/import proof still to implement; no fullchange/task claim. Native slotclear.

### CHANGE-006 common checkpoint submitted for scoped assessment

Exactcb58947 now has1552 macOS/Linux checks passing (260focused), strictcontext/alias/newwrite/selectedproof regressions and Ruff. Immutable Linux archive excludes subsequent ownpackage origin draft; containerremoved/nativeinvocations0. [Evidence](../../../probes/TASK-013/history-context/findings.md). Originalreviewer scoped commonassessment requested; nativeorigin/v2/restart/import implementation remains independent/unverified, no fullchange/task claim.

### Independent CHANGE-006 common persistence checkpoint, reviewer/1

Exactcb58947 verified/no correction for opaquecommoncomponent.1552 independent
Mac3.13 tests/1deliberatenativedeselection/8resourcewarnings pass;90.79%combined,
Ruff/format5files pass. Candidate exactcontext/promotion/postindexrecovery,
aliasread/reuse once, selected/enrolled/newwrite strictcwd/proofprecedence and
projection/activity checks verified. ExactLinuxarchive hash matches; Linuxresults
inspected/notrerun. [Assessment/coverage](../../../probes/TASK-013/history-context-review/common-persistence.md).
Uncommittednativeorigin draft excluded. Nativev2/restartedorigin/importreceipt/
interruption proof and fullCHANGE006/TASK013 remainopen; no native/build/distclaim
or taskmove. Checksended/nativeclear; owner/peerchanges preserved.

### CHANGE-006 native-origin/context source checkpoint

Product730b5a1 implements privatev2 managedorigin andv1livecompat, actualeffectiveDB identification, read/activity-only replacement lookup, in-memory exactinstance, original-prefix projection receipt/readback, and checkpoint-context launch probes alongside knownrefs. SEND staysinstancebound; approveddead-v1/noorigin→UNKNOWN correction included.1592 fullMac/329priorfocused checks, allRuff/format, ordinaryv1/v2/cleanup Bun fixtures and59exactwheel sources pass; immutableLinux/distribution in progress. [Evidence](../../../probes/TASK-013/history-context/native-component-findings.md). Originalreviewer source assessment before coordinated actualrestart/import oracle; no native/fullchange/publicwrite acceptance.

### Native-origin checkpoint verification complete for source review

Exact730b5a1 has1592Mac/Linux checks passing,29distribution checks and59exactwheel sources. Immutable Linux nativeinvocations0/containerremoved; ordinary TS fixtures only. [Evidence](../../../probes/TASK-013/history-context/native-component-findings.md). All executorchecks ended/nativeclear; no restarted-native/import/fullchange acceptance yet.

### CHANGE-006 native component round1, reviewer/1 — correction required

Exact730b5a1 enrolled read parses but ignores saved :memory: context.instance;
differentbackendbirth context accepted/returned with currentenrollment export.
Real-loopback API/codec + modeled nativeconnection/origin repro confirms it.
[Finding/repro](../../../probes/TASK-013/history-context-review/native-component-round1.md).
368 independentMac3.13 focused checks pass but miss enrolledmemory combination.
Originaldeveloper corrects exactinstance validation/regression before nativeoracle;
no new interface/policy/campaign needed. No component/native/fullCHANGE006/013
acceptance or taskmove. Reviewerchecksended/nativeclear; owner/peerchanges intact.

### CHANGE-006 native component R1 correction submitted

Product190ef28 checks exact savedmemoryinstance against selectedbackend before enrolledexport; enrolled probes also validate providedcontext cwd/origin/instance.374 focused checks/Ruff pass; immutable730b original control4expectedfail/2sameinstancepass independently covers read/probe PIDbirth. [Evidence](../../../probes/TASK-013/history-context/native-component-r1.md). Returned tooriginalreviewer before nativeoracle; earlier1592full/29dist evidence remains730b-qualified, no newfull/native claim.

### CHANGE-006 native component R1 correction, reviewer/1

Exact190ef28 R1 corrected/no further sourcefinding.374 independentMac3.13 focused
checks/Ruff/format pass; repeatedimmutable730b control4wrongPID/birth read/probe
failures/2sameinstancepasses. Both enrolledread+probe compare providedmemoryinstance
beforeHTTP; cwd/origin/deadlines/prefix/proof/SEND boundaries preserved.
[Assessment/control](../../../probes/TASK-013/history-context-review/native-component-round2.md).
Baseorigin+additionalcheckpointwriter sourcecomponent reviewed; actualnative
restart/importoracle stillrequired. Prior1592/29dist/59wheel remains730b-qualified;
NO correctedfull/Linux/build/nativeclaim or fullCHANGE006/013 acceptance. All
reviewerchecksended/nativeclear; no product/spec edit, owner/peerchanges preserved.

### CHANGE-006 bounded native fixture preparation

R1 source190ef28 independentlyverified; [oracle plan](../../../probes/TASK-013/history-context/native-plan.md) and controller/child prepared for reviewer preflight before run. Actual managed restart, wrong-caller reads, typedfixture nativeimport/candidate freshprocess alias recovery, prefix/newturn/busyguard, actual memory replacement refusal planned. PublicWRITE staysUnsupported; no run/acceptance claimed yet, nativeclear.

### CHANGE-006 bounded native oracle preflight, reviewer/1

26dd788 plan/controller/child/generator sourcepreflight complete; no definite
remainingtype/callflow blocker. In-memorycompile/F821 and exact190ef product
signature/dataclass checks pass. [Preflight/hashes](../../../probes/TASK-013/history-context-review/native-component-round2.md).
Freshprocess aliascandidate recovery is realcommon+actualprivateAPI destination;
sourcefixture synthetic/publicwriteUnsupported explicitlyqualified. Restart/
busy/newturn/prefix/memory/cleanup/capsule checks inspected. NO nativeexecution/
guaranteedpass/full006/013 acceptance/productedit; finiteexistingtimeouts/slotclear.

### Bounded native fixture preflight complete

Originalreviewer verified corrected190ef source and controller/child signatures/callflow; latest explicit fixture/test-model childdelta assessed. R1wheel rebuilt,59runtime files match190ef;29distribution checks pass, capsule compiles and snapshot hashes match. Prepared exactcapsule native-history-context.py; no actual native run yet. Single coordinated oracle next; no publicWRITE/fullchange claim.

### CHANGE-006 first native capsule bootstrap failure

Exact190ef first capsule failed before installedcontroller/TUI/backend/model setup: raw imagePython imported product session.atomic_json for a probe counter before dependencies were installed, raising missingnamer. Only nativeversion/isolation/auditcontrols executed; no runtime/restart/import claim. [Failed artifact](../../../probes/TASK-013/history-context/native-first/report.json), first-exact.py/first-snapshot.json preserved; containerremoved/nativeclear. Replace only fixture counter with stdlib atomicwrite and test that bootstrap boundary before coordinatedrepeat; product unchanged.

### Exact-image no-client bootstrap smoke complete

[Evidence](../../../probes/TASK-013/history-context/bootstrap-findings.md): stdlibatomic counter correction passes raw/concurrent check and fullcapsule Python/installeddependency/controller+child startup in exactimage;0nativeclients/0provider requests/containerremoved. Two smoke-only path/overbroadguard failures preserved. Product190/wheel/source unchanged; originalreviewer fixturecheck requested before corrected bounded nativeoracle, no nativeorigin/import claim.

### CHANGE-006 bootstrap-only fixture correction preflight, reviewer/1

a0b72ec correctedbootstrap assessed/no further blocker. Independently reproduced
rawstdlib11concurrentcountercalls withruntimeimportban. First/corrected/smoke
capsules source/wheel/controller/child/observer byteequal;59wheelruntime sources
exact190ef. Final recorded installedstartup smoke0native/0provider, metadata-only
Popen/audit/denial/removal inspected. [Assessment](../../../probes/TASK-013/history-context-review/native-component-round2.md).
Earliernativebootstrap+2smokefailures preserved; NOT nativeorigin/import result.
No reviewer native/container/productedit/campaign/acceptance; checksended/nativeclear.

### CHANGE-006 bounded native evidence submitted

Exact190ef installed native oracle passes changedPID managedorigin/wrongcaller no-op/proofpreservation/oldUNKNOWN; actualAPI fixtureimport durablecandidate→freshprocess aliasrecover once; prefix/projection/newturn/busyguard6; actualmemory live/read then replacement refusal. Main+memory stop0/CoreTUI0/provider3/infrastructure0/audit/containerremoved. [Evidence](../../../probes/TASK-013/history-context/native-findings.md),59exactwheel/29dist,374correctionfocused; earlier1592full stays730b-qualified. Originalreviewer componentassessment requested; all checksended/nativeclear. PublicWRITE staysUnsupported and fullTask013/018/Mac/routes/startupremainopen; firstbootstrap+smoke failures preserved.

### Qualified CHANGE-006 bounded native evidence assessment, reviewer/1

190ef28/docs4469913/evidenceec12dc5 verified scopedcomponent/no correction.
Capsule9dbc/controller26e3092b/childe784bae3 +59runtime sources exact. Recorded
realchangedPID wrongcaller no-op/proofs/oldUNKNOWN; actualprivateAPI fixtureimport
candidate5→freshprocess aliasrecover0 once; actualnewturn/prefixprojection/busyguard6;
realmemoryreplacement5/UNKNOWN/main+memory stop0/provider3 extraunrelated0/audit/
denial/removal inspected. [Assessment/provenance](../../../probes/TASK-013/history-context-review/native-component-round2.md).
NO independentnative/full/buildrepeat; prior374R1/common1552/base1592 remainexact
sourcequalified. Fixtureimport is NOT publicwriter/nativecrossroute acceptance.
Publicwrite/defaultmodel/receivingTUI/missinghistory/absentbackend/Mac/full013/018
remainopen; taskwork/incomplete/no specsync/archive. Checksended/nativeclear;
owner/peerchanges preserved.

### Public writer source checkpoint

cc8e2fc publicWRITE delegates existing codec/API/read-context; fresh requested running managed origin only, one freshID/import/readback, no startup/retry/fallback. Ordinary CLI mockHTTP materialization/loss/reuse/prefixconflict/knowncandidate recovery/no-write cleanup/unknownintent refusal verified.1614Mac90.81%/Ruff138format/workflows/build/29dist pass;60runtime wheel exact. [Evidence](../../../probes/TASK-013/public-write/findings.md), verification.json and native-plan.md. Linux exactsource check running; originalreviewer source/plan requested before native oracle. No native publicwriter/defaultmodel/receivingTUI or fulltask claim; missinghistory/absentstartup/Mac/routes open. Ownerchanges preserved.

### Public writer source round1, reviewer/1 — Linux contract correction required

Exactcc8e2fc R1: integration/test_interfaces Linux capabilityset lacks WRITE_HISTORY
and later methodloop still expects unimplemented reason. Reproduced actualtest
Linuxselection;146 independentMac focusedchecks pass but miss branch.
[Finding/plan assessment](../../../probes/TASK-013/public-write-review/round1.md).
Update both contractexpectations and verifyLinux before qualifyingcheckpoint.
No productbehavior defect found in writerorchestration; nativeplan publicwriter+
syntheticsource/separatereceiver qualification sound if exact importedcwd/target/
SID/proof preserved, no Corecrossroute claim. No native/fullacceptance/taskmove;
checksended/nativeclear; owner/peerchanges preserved.

### Public writer Linux contract correction

First exactcc8e Linux run preserved:1613pass/1 stale capability-contract failure; containerremoved/0native. Originalreviewer independently confirmed same R1. ef99124 updates both capsetWRITE and skip of implemented write in old notimplemented loop; dedicated writer tests remain.12Mac interface/CLI regressions +Ruff/format pass. Exactef991 Linux rerun in public-write/linux-second running; no product behavior change/full/native claim.

### Corrected public writer Linux checks and native fixture

Exactef991 Linux full1614pass/1native deselection/90.98combined85.80branch/lint/0native/containerremoved. Firstcc8e stalecontract failure preserved. Verification updated in public-write/; product wheel60files still exactcc8e (testonlycorrection)/29dist pass. Prepared ordinaryCLI child with inherited realwriter, observedAPIonce, controlledreadback interruption; actualnative receivingFILE same importedcwd/SID/process/proof before newturn/defaultunknownmodel verification. Probe compile/F821 pass; originalreviewer correction/fixture preflight requested before native. No fulltask/route/startup claim.

### Public writer R1 closure/native fixture preflight, reviewer/1

Exactef99124 Linuxcontract correction verified(actualtestLinuxselection pass);
executor1614Linux/lint/sourcearchivehash inspected, no independentLinuxrun.
[Assessment](../../../probes/TASK-013/public-write-review/round2-preflight.md).
Nativefixture blocker: source.json/receiving.json sameparent sharehistory/index,
so receiving firstsync cannot be new4event checkpoint. Fixtureonly: separate
receivingstorageparent while nativecwd staysimportedcwd; assert indexpathsdiffer
and exactcapturedFILE/cwd/proof. No productstoragelayout/registry/guardchange.
RemainingCLI writer/readinterrupt/observer/nativeSID/defaultmodel/newturn flow
assessed; nativeoracle pendingcorrection. Checksended/nativeclear/no acceptance.

### Public writer fixture storage correction

Originalreviewer closes ef991 LinuxR1; nativepreflight finds fixture source/receiving files sameparent shareHistoryStore. Corrected receiver separateexisting receiving-store parent with actualimportednativecwd unchanged. Assert unequalindexes, exactkeyFILE/cwd, selectedFILE capturedcwdrestore. [Preflight](../../../probes/TASK-013/public-write-review/round2-preflight.md). Initial b474/a424 frozen capsule unexecuted; corrected29da/controller eed30 uses sameef991/archive/wheel/child. Compile/exactimports/storeassertions pass; originalreviewer recheck before native. No product/storage/registry/guard change/fullclaim.

### Public writer native fixture layout correction, reviewer/1

Fixturea5dbedd resolves sharedhistory blocker: separateexistingreceivingparent,
actualnativecwd unchanged, indexpathinequality+keyFILE/cwd+native_session captured
restore asserted. Independent paths/compile/F821/exactef991 signatures pass.
Capsule comparison onlycontrollerdelta;60wheelruntime exactsource, childunchanged.
[Preflight/hashes](../../../probes/TASK-013/public-write-review/round2-preflight.md).
No further definitefixture blocker; coordinatedsingleoracle mayproceed unchanged
finitebounds. NOT nativepass/publicwriter/Corecrossroute/fulltaskacceptance;
no product/native/container edit/run, reviewerchecksended/nativeclear.

### Corrected public writer native preflight complete

Originalreviewer1256b12 verifies distinctstores/capturedcwd/keyFILE and frozen29da capsuleonlycontrollerdelta;60runtime exactef991, childunchanged, no furtherdefinite blocker. One coordinated bounded nativeoracle starts now with unchanged pin/foundation/driver/100+120timeouts; no productedit/nativepassclaim until finished. [Preflight](../../../probes/TASK-013/public-write-review/round2-preflight.md).

### Public writer bounded native oracle passed

Exactef991 installedwheel e071/60runtime/capsule29da passes publicCLI inheritedrealwriter candidate5→freshprocess aliasrecover0 once/reuse0 withwrongcaller;timestamp loss2/defaultunknownmodel untouched; actualreceiving separateFILE/sameimportcwd/SID/process/CURRENT proof; renderedcontext/newturn/providercontext/exactoldprefix/importreceipt/receivingcheckpoint4. TUI0/service-stop0/provider1explicitnewturn/infrastructure0/rejectionsnone/auditdenials/containerremoved. [Raw evidence](../../../probes/TASK-013/public-write/native-first/report.json); findings/provenance recording and originalreviewer assessment next. Native slotclear/allchecksended. Sourcefixture/separateTUI isnot Core/nativecrossroute/fullTask013/018; remainingmissinghistory/absentstartup/Mac explicit.

### Public writer native evidence submitted

[Qualified findings](../../../probes/TASK-013/public-write/native-findings.md), native-verification.json and rawnative-first/ record actualpublicCLI realwriter/oncecandidate recovery/receivingTUI defaultunknown/newturn/prefix/lossproof;60runtime exactef991/e071/capsule29da, normalTUI0/service0/provider1/infrastructure0/audit/removal. Docs f755aa9 describe bounded verifiedbehavior without fullroute/startup/Mac claims. Originalreviewer source/evidence assessment requested; taskstayswork/incomplete, no selfacceptance/specsync/archive. Allchecksended/nativeclear; ownerchanges preserved.

### Qualified public writer/native receiver assessment, reviewer/1

Runtimecc8/testef991/docsf755/evidence7c8 scopedcomponent verified/no correction.
Capsule29da/controller eed30/child464 +60installedruntime hashes exactsource/wheel.
Recorded ordinaryCLI inheritedrealwriter candidate5→freshprocessrecover0/reuse0
once/loss2/metadata5/defaultunknown preserved; actualreceivingseparatestore samecwd
SID/process/FILE/CURRENT/capturedrestore/renderold/newturn/provideroldusercontext/
oldprefix/receipt/checkpoint4/TUI0/service0/provider1infra0/audit/removal inspected.
[Assessment/provenance](../../../probes/TASK-013/public-write-review/native-assessment.md).
NO independentnative/full/buildrepeat; prior146independent/R1selection and
executor1614Linux sourcequalified. Syntheticregistry/source +separatereceiver
NOT Corecrossroute/fulltask; missinghistory/absentbackend/Mac/013/018 open.
Taskwork/incomplete/no specsync/archive; checksended/nativeclear/ownerchangespreserved.

### Missing-history source assessment

Managerrequested next exactabsence investigation. [Pinnedsource findings](../../../probes/TASK-013/missing-history/source-findings.md) trace export→typedSessionNotFound→exactID DBlookup;6newsourceblobs match exact0fd7tree. Generic404 notabsence; wiretag/envelope stillunverified. Proposed adapter-private typedabsence+existinginfo/OS/origin/deadline→existingMissingHistory, independentactualactivity stillrequired; no commonfields/startup inference. No product/nativechange; coordinate minimalapproach beforecode.

### Missing-history native wire observation preparation

Managerauthorizes bounded existingfixture wire observation only: generatedunknownSID get/export+independentactivity underexactorigin/PID/version/budget,0provider/no productedit; reviewsource+wire before typedMissingHistory implementation. Prepared missing-history/wire-controller.py/generate-wire.py, frozen native-absence-wire.py exactef991 archive/wheel. Explicit ownedemptyfixture session initializesDB/positivebefore-after reads; no TUI/delete/restore yet. Compile/F821 pass; originalreviewer fixturecheck requested, no nativewire claim.

### Missing native history source coordination, reviewer/1

4e00b66 chain/6pinnedblobs independentlyverified; no concreteexistingcontract
contradiction. [Assessment](../../../probes/TASK-013/missing-history-review/source-assessment.md).
Exacttypedabsence may mapexistingMissingHistory only after actualwire+PID/version/
OS/origin/deadline checks; generic404 remainsunknown and activitymap independent
busyfirst/liveunknown guards preserved. Managerauthorized smallreadonlygeneratedSID
wireobservation beforeparser/code; no new commonfields/startup/ownerpolicy.
Minortrace: historyrecoveryFEATURE005. No product/nativeedit/run/acceptance;
sourcechecksended/nativeclear, priorqualifiers/ownerchanges intact.

### Missing-history native wire observer preflight, reviewer/1

Controlleraf1cdcaf/generator db14ac53/capsule5fe304bd sourceef991 preflight hasno
definitefixture blocker; in-memorycompile/F821/signatures pass. Knownemptyowned
positivecontrol initializesDB; generatedunknownSID GETonly/no deletion/TUI/model.
ActualboundedDTO+independentactive+health/originbeforeafter/stop0/zeroProvider
requirements inspected. [Preflight](../../../probes/TASK-013/missing-history-review/source-assessment.md).
Prior wording no-create clarified as unknownSID/userhistory, not authorizedowned
positivefixture setup. NO nativeexecution/parser/supportacceptance; wire mustbe
reviewed before implementation. Sourcechecksended/nativeclear/ownerchangespreserved.

### Missing-history wire preflight complete

Originalreviewer893fc10 exactsource chain/observer signatures/no definitefixture blocker; controlleraf1cdcaf/capsule5fe ef991/e071 unchanged. Sourcefinding trace corrected toFEATURE005. Coordinated managerauthorized readonlyunknownSID get/export+independentactivity observation starts now; explicitownedemptyDBpositivecontrol only,0provider/noTUI/no productparser. Returnwire forreview beforeimplementation.

### Actual missing-history wire observation submitted

[Wirefindings](../../../probes/TASK-013/missing-history/wire-findings.md): exactef991/e07160files/capsule5fe observation PASS. UnknownSID get/export bothtyped404 object _tagSessionNotFoundError/sessionIDexact/messageexact(no wrapper); independentactive200empty. Existingemptyread+PID/version/originbeforeafter verified.0provider/noTUI/service-stop0/auditdenials/containerremoved. Rawwire-first/ preserved; nativeclear/allchecksended. Originalreviewer source+wire assessment requested before privateparser; no implementation/missinghistory/fulltask claim yet.

### Actual missing-history wire/source assessment, reviewer/1

8d43bcc wire-first/capsule5fe checked;60runtime hashes exactef991/wheele071.
GeneratedSID get/export404 applicationjson exact_tag/SID/message object matches
pinnedsource; active200data{} separate, knownemptybeforeafter+health/origin/
provider0/stop0/audit/denial/removal inspected. [Assessment](../../../probes/TASK-013/missing-history-review/source-assessment.md).
No contradiction for scopedprivate readonlyparser→existingMissingHistory after
allchecks; generic404/write/delivery/healtherror notattestation. Absentget probe
still queriesactive busyfirst and retains liveunknown/v1/memory/proof rules.
No nativeMissingHistory/restore supportaccepted yet; implementation/regressions
review before ownedfixtureabsenceoracle. No product/nativeedit/run/checksremaining;
slotclear/ownerchangespreserved/fulltasks open.

### Typed missing-history source checkpoint

bf3a47f adapter-private exactobservedreadonlyDTO/status/SID recognition +posthealth; reader existingOS/origin/deadline→existingMissingHistory. GenericwrongDTO/status/path/write/delivery remainunknown; Client.busy stillqueriesindependentactive afterrowabsence; witnessview/v1/memorylogicunchanged.250focused +39 latestabsence/CLI regressions pass includingbusy/liveunknown/revoked/dead/v1dead, slow/large errors, postorigin/deadline, canonicalrestore/reusewithoutduplicates. Ruff/139format pass. FullMac/Linux/build checks running exactbf3; originalreviewer sourceassessment before ownednativeabsence/restore oracle. No full/nativeMissingHistoryclaim yet.

### Typed missing-history implementation source assessment, reviewer/1

Exactbf3a47f scopedsource verified/no correction.212 distinct independentMac3.13
focused tests(177existingpaths+35absence) /Ruff/format4files pass. ExactobservedDTO/
readonlypath/status/SID, posthealth/OS/origin/deadline→existingMissingHistory;
independentactive busyfirst, unchangedwitness/liveunknown/v1/memory/proof rules,
queue noPOST and canonicalrestore/reuse verified.
[Assessment](../../../probes/TASK-013/missing-history-review/implementation.md).
No reviewerfull/Linux/build/nativecampaign; executorfullchecks separate. Actual
ownedabsence/freshrestore/Core sameharnessrun oracle pendingfixturepreflight;
no native/fulltaskacceptance/taskmove/specsync. Checksended/nativeclear/ownerchangesintact.

### Typed absence source verified and restore fixture prepared

Originalreviewer212focused/no correction, [assessment](../../../probes/TASK-013/missing-history-review/implementation.md). Exactbf3 Mac/Linux1650pass/90.84&91.01combined/85.73&85.87branch/Ruff139format/workflows/build/29dist;60runtime wheel084aa86f exact. [Implementation evidence](../../../probes/TASK-013/missing-history/implementation-findings.md), verification.json/logs. PreparedrealCore ownedidleA checkpoint/normalexit→officialDELETE A→typedmissing+independentactivity→publicrestorefreshB/reuse→Core sameharnessB context/newturn oracle; capsule2d2f/controller4b02/archive7c71. Compile/F821 pass; originalreviewer fixturecheck requested before native. No native restore/fulltask/startup/Mac/routes claim; allchecksended/nativeclear.

### Owned same-target native absence/restore oracle preflight, reviewer/1

cbb9bc2 controller4b02/generatord63/capsule2d2f hasno definitefixture blocker.
Compile/F821/exactbf3 signatures pass;60wheelruntime/archive exactbf3. ActualA
checkpoint+idle+normalexit precede officialDELETE ownSID; typedabsence/independent
activity/dryrun/freshBrestore/reuse/sameCoretargetrunB/realhelperfreshproof/newturn/
canonicalprefix/oldUNKNOWN/normalcleanup assertions inspected.
[Preflight](../../../probes/TASK-013/missing-history-review/implementation.md).
Executor1650Mac/Linux/dist nowreported/sourcehash checked, notindependentlyrerun.
NO nativepass/restore/fulltaskacceptance yet; finitepins/bounds unchanged, no
reviewer native/container/productedit/campaign. Checksended/nativeclear.

### Owned native restore fixture preflight complete

Originalreviewer restorecontroller4b02/generatord63/capsule2d2f exactbf3/wheel084/60runtime verified/no definiteblocker. ActualownedA idle/checkpoint/deadview beforeofficialDELETE, typedabsence+independentactivity, CLIpreview/freshBrestore/reuse/sameCoretarget/newproof/newturn/prefix/cleanup flow assessed. [Preflight](../../../probes/TASK-013/missing-history-review/implementation.md). Coordinatedsingleoracle starts now unchangedpins/driver/bounds; no nativepassclaim untilfinished.

### Owned native absence and Core restore oracle passed

Exactbf3/wheel08460runtime/capsule2d2f actualnative PASS: realCore-ownedidleA canonicalcheckpoint/normalTUI0→officialfixtureDELETE onlyA→typedMissingHistory+independentactivityfalse→CLIdryrun/proofsunchanged→freshBrestore/reuse/no canonicalduplicates→sameCoretarget/helperfreshactivation/SIDB/context/newturn/nativeoldprefix/canonical+2/oldUNKNOWN. SecondTUI0/samebackendalive/service-stop0/provider3(original2+explicitnew1)/infra0/rejectionsnone/auditdenials/containerremoved. [Raw report](../../../probes/TASK-013/missing-history/restore-first/report.json). Native slotclear/allchecksended; recordingqualifiedevidence+docs thenoriginalreviewer. Sameharnessonly/full013/018/Mac/absentbackend/differentroutes remainopen.

### Typed absence/Core restore native evidence submitted

[Qualified findings](../../../probes/TASK-013/missing-history/restore-findings.md), restore-verification.json/rawrestore-first/ prove exactbf3/60runtime/084wheel/2d2f: realownedidleA deletion→positiveabsence→CLIfreshBrestore/reuse→sameactualCoretarget/nativehelperB context/newturn/proof/prefix/canonical+2; normalbothTUI0/service0/provider3baseline2+new1/infra0/audit/removal. Docs0c18a09 qualify sameharness/runningbackend. ExactpinnedupstreamLICENSE retained with probe source copies; rootownerLICENSE untouched. Originalreviewer boundedsource/evidence requested; allchecksended/nativeclear/taskwork/no full013/018/Mac/startup/differentroute claim.

### Qualified native absence/same-target Core restore assessment, reviewer/1

bf3/docs0c18/evidencea1f5740 scopedcomponent verified/no correction.2d2fcapsule/
4b02controller+60runtime exact; actualA/B routes/distinctviewPIDs confirmed. Recorded
realCoreownedidleA checkpoint/deadview→officialDELETE ownSID→typedMissingHistory+
independentactivity→CLI dryrun/freshBrestore/reuse/proofspreserved→sameCoretarget
realhelperfreshSID/process/token/context/newturn/native+canonicalprefix/oldUNKNOWN/
bothTUI0/samebackend/service0/provider3infra0/audit/removal inspected.
[Assessment/provenance](../../../probes/TASK-013/missing-history-review/restore-assessment.md).
NO independentnative/full/buildrepeat; prior212independent/executor1650 sourcequalified.
Absentbackend/Mac/differentharnessroutes/full013/018 open. Taskwork/incomplete/no
specsync/archive; checksended/nativeclear/ownerchangespreserved.

### Absent-backend startup source-only blocker assessment

[Assessment](../../../probes/TASK-013/backend-startup/source-findings.md)/source-manifest.json trace officialsessionexport→ServerConnection→ensure/start (notoffline), explicitservice.start officialmutation, nativeconfig env/profile implications. Coreguard/synchronize precedeAdapter.launch in sharedactual/previewprepare; no existingpureoperation starts onlyactualrun beforechecks. Minimumneed actual-run-only adapter-owned phase beforefirstnativeguard/read, ordinarypoststart proofs beforeTUI; sharedordering/interface decision requires scopedreview/ownerprocessifsubstantial. No productedit/unsupportedmissingbackend inference/newfield/registry. Macmetadataonly: lockedDarwinbinaryexists, Linuxpeercred gates/missingPythonpeerPID and mandatoryLinuxstraceaudit blockverifiedMaccampaign. No native/platformcall. Manager/reviewercoordination requested; TASK013work/incomplete, absentstartup/Mac/differentroutes/full018 remainopen.

### Absent-backend startup ordering source assessment, reviewer/1

5e74184 orderinggap/source4blobs verified; no existingoffline/currentinterface
solution found. [Minimum candidate/alternatives/risks](../../../probes/TASK-013/backend-startup-review/assessment.md):
optionalactualrun START_BACKEND request reusesLaunchRequest+typedreferences+timeout,
resultsetupackonly; selectedproof/lease/CAS beforemutation, allordinaryguards/read/
prefixchecks afterward beforeTUI. Preview/read/probe/sync unchanged. Nativecaller+
ServiceConfigoverlay mustmatch knownservicefile/DB BEFOREstart; poststartactual
originproof; no speculativefields/unrelatedretainedprofilestart/guardbypass.
Differentprofile/v1/absent-startup fullrequirements remainopen; substantialcommon
operation/order needsmanager/ownerchangeprocess, not yetimplementationauthorized.
Macmetadata notnativepeer/auditproof. No product/nativeedit/run/campaign; slotclear.

### Proposed startup contract checked by developer/1

Read [CHANGE007 proposal](../../../specs/archive/CHANGE-007-run-backend-startup/CHANGE.md) against sourceordering/nativeprofile findings; no concrete contradiction in proposedphase/request/result found. Two pinnedsource details sentmanager for interpretation: officialService.ensure contains nativecontender/retrylogic, so no-retry mustmean no repeat of uncertain officialoperation, not reimplementingitsinternals; nativeServiceConfig.disabled makesnormalTUI chooseStandalone while officialservice.start stillensuresmanaged, so selectedmode/routing checks must accountforit beforestartup. These clarify existingnativeprofile/mode/no-unknown-retry constraints, no newpublicfield/framework/acceptancecriterion. Proposal remainsunapproved; no product/nativecampaign authorized.

### CHANGE-007 concrete document verification, reviewer/1

Verified boundedoptionalactualrun startup contract/order/profile/retainedwriter
bounds against f4fd60b. No materialblocker; reviewrecord in CHANGE007. Existing
live/unknownowner+intent refusal beforemutation, Service.ensure incumbent recovery
notcreate-only proof, effectiveenvprecheck/postactualorigin/CAS/allguards remain
implementation verification obligations. Readyownerdecision ONLY; proposed/
approvalpending, no implementationauthority/native/fulltaskacceptance. No product
edit/nativecampaign; ownerAGENTS/LICENSE/peerhistory preserved.

### CHANGE-007 retry/mode clarification review, reviewer/1

Latestdocument nativeinternalensure vsCoreuncertainretry and ServiceConfig.disabled
standalonemode clauses verified vs2a6e9be/pinnedsource. No scopechange/materialblocker;
review appendedChange record. Readyownerdecisiononly/proposed/approvalpending;
no implementation/nativeacceptance/productedit/campaign, ownerchangespreserved.

### Owner-requested session-migrate reuse reassessment, reviewer/1

Currentmain==pinnedfefb719 independentlyverified. [Concrete functions/reassessment](../../../probes/TASK-013/backend-startup-review/upstream-reassessment.md)
+originalMITsources manifest recorded. conversion.py alreadyorchestrates official
--standalone export/privatefile/import/readback; nativecoldreopen test exists.
Priorstartupassessment incomplete: managedsetup notonlyofficialroute/007 API not
provennecessary. DBcatalog readonlymetadata only, notofflinehistorywriter.
Probe/send nostart anddryrunnomutation originalrequirements; read/plan nostart
explicitapproved006 designchoice; guard ordering implementationchoice. CLIreuse
alone doesn'tprovewriterinactivity orremove firstguard. Recommendmanager/owner
compare reuse-firststandalone+scopedrunordering vs007 beforedecision; no hidden
constraintbypass/newframework/nativecampaign/productedit. CHANGE007unapproved;
checksended/nativeclear/ownerchangespreserved.

### Owner-steered session-migrate orchestration reread

[Existing startupassessment corrected/appended](../../../probes/TASK-013/backend-startup/source-findings.md). Officialcurrentmain==pinfefb7190 via gitlsremote; API403 fallback/rawcommitfiles+MIT/provenance retained in session-migrate-reread/. conversion.py load182/export1907/import1883/install1415/sessionIDs1856 alreadyprovides officialscoped--standalone coldI/O/regularfile/reexport; catalog2919 read-onlymetadata only. NativeStandalone stdinlease/scopedchild differspersistentmanagedensure/config.env. Priorabsoluteclaim newcommonphase necessary retracted pendingcomparison. Minimalcandidate reusewithinexistingread/write+normalnativelaunch; exact006 addedmanaged-only/readrestriction, previewnativeinitwrites, independentoldwriteravailability need scopedclarification/proof. No START_BACKEND assumed/newframework/productedit/nativecampaign; proposed007 underreassessment/ownerunapproved.

### Concrete reuse-first candidate for pending007 rewrite

Existingstartupassessment now specifies firstguard via EACH exactknown view/backend +namedmanagedregistry missing/dead-vs-unknown classification (native discoverundefinedalone insufficient), then existingread/write scopedCLI reuse with prefix/receipt/commoncandidate; normalforegroundnative startup. No universalclientcensus/newoperation. CLIorigin receipt mustverify selectedpersistentstore and versionprivatecontext withoutfabricatedbackend; genericCLIerrornotmissing. Preview ifnativeinitwrites requiresonly optional ReadHistoryRequest.dry_run propagatedexistingSyncRequest, coldpreview5/actualreadscoped; no hiddenpermissionflags. HistorydisabledsavedSID canuseadapterread-onlymetadata/registration_path+proof. Ownerreview stillneeded for006 scopedreader/knownoffline/privatecontext bounds; no implementation/nativecampaign. See [exactcandidate](../../../probes/TASK-013/backend-startup/source-findings.md).

### Concrete reuse-first cold IO candidate, reviewer/1

[Candidate/necessary decisions](../../../probes/TASK-013/backend-startup-review/reuse-first-candidate.md)
resolves firstguard through EACHknownwriter process+exactnamedorigin discovery,
not helper's ownemptymap/allclientcensus. Positiveended+absent/deadregisteredreplacement
can be scopedoffline; malformed/unknown/live remainguards, v1/memory unchanged.
Existingread/write upstreamCLI reuse with exactDB/receivingprofile+receiptfallback;
strictpreview via defaultedReadHistoryRequest.dry_run propagatedexistingSyncRequest,
OR explicitowneradoptionupstream nativeinitpolicy. Native5blobs verifymkdir/WAL/
migrationwrites and process-ownedactive semantics. No START_BACKEND assumed;
006temporaryhelper/negative-discovery/preview clarification needed beforerevised007
approval/code. ColdCLI genericfailure notMissingHistory; no privateDBwriter.
No product/nativecampaign/fullacceptance; sourcechecksended/nativeclear.

### Reuse-first view/receipt source follow-up, reviewer/1

fd56095 latestcandidate consistent. PositivelyREVOKED oldactivation maycount ended
withoutforcingTUI OSdeath; CURRENT/unknown block, independentbackend+namedorigin
negativeproof stillrequired. PrivateCLI/storage receipt mustnotfabricate managed
backend/PID; oldcontexts valid/newinitrealbinding. [Follow-up](../../../probes/TASK-013/backend-startup-review/reuse-first-candidate.md).
Onlypreviewflagcommonchange ifneeded; scopedIO/receipt/negativeproof ownerreview
pendingrevised007. No code/nativecampaign/approval; checksended/nativeclear.

### Rewritten CHANGE007 document check, developer/1

Readreuse-firstrevisedproposal; existingCLI/readflag/006exception/SAMEreceipt bounds consistent, no materialroute contradiction. Sentmanager/reviewer onepreservationwordingclarification: genericliveprocessuncertainty mustnotreplace existingverifiedlivebackend/activityFalse+deadview or positivelyREVOKED semantics; newcoldnegative branch alone requires positiveendedprocess evidence. Existinglive-sourcecheckpoint also remains. No newcriterion/designartifact/product/nativeimplementation; revisedproposalawaitsownerapproval.

### Revised reuse-first CHANGE-007 review, reviewer/1

Verified document through a234fa2 against pinned source/candidate and existing
read/sync call path. No material bounded-proposal blocker; current review is in
[CHANGE-007](../../../specs/archive/CHANGE-007-run-backend-startup/CHANGE.md).
Preserves live activity/view rules; cold branch requires per-reference positive
backend-end plus named-origin negative evidence. Honest persistent CLI receipt,
receiving routing, original contexts and prefix recovery remain; no fake PID.
Strict preview flag propagates reads/recovery; scoped actual IO exception only.
Ready for owner decision, approval pending; no code/native/test campaign or task
acceptance. Prior findings and owner/peer changes preserved; reviewer nativeclear.

### Owner-approved CHANGE007 implementation source checkpoint

Approvedrevisedreuse-first/ownerclarification read; source e7816038b003ef48b4cdd299ce5157aea5c7a766 adapts upstream CLIpatterns into owncold.py withfullMITnotice/no runtime session-migrate dependency. Existingread/write methods +strictReadHistoryRequest.dry_run propagatedcentralread/recovery; knownnamedbackend absence/deathvsunknown guards preserveviewsemantics; receivingprofile/configoverlay and existingreceipt/cursor/projection kept.313focused pass inclliteral fakeCLI/SQLite metadata/coldcandidate recovery/previewnoinvoke/ownedfakechildtimeout; missingCLI definiteNoWrite4 retained. RUFFpass; fullMac/Linux/build checks running exactsource. No nativeacceptanceyet; originalreviewer sourceassessment beforeboundedcoldoracle. Rootownerchanges preserved, no START_BACKEND/newprofilefields/framework.

### CHANGE-007 implementation round 1, reviewer/1

Exact e781603 component returned for R1/R2 before native oracle. [Review and
reproduction](../../../probes/TASK-013/backend-startup-review/implementation-round1/review.md):
WAL-mode metadata creates sidecars that pure launch then refuses after successful
candidate recovery; fixed1s SQLite lock wait exceeds actual0.5s read budget
(observed~1.15s).163 independent focused checks/Ruff pass but miss these cases.
No product edits/native execution/task acceptance; nativeclear. Original executor
and reviewer retained; TASK-013 already remains with developer/1 in work.

### CHANGE007 reviewer R1/R2 and actual-final-read corrections

97f02dc corrects metadata connectionclose/remainingBudget lockwait+progress; WALfixture nowactualjournalmodeWAL. Sharedhistory-read alreadyverifies knowncheckpoint, so pureplan no longerrepeats SQL/WAL refusal for it; no pendingWAL isignored/deleted/nativeDBwritten. Directmetadata committedWAL regression preservesDB/WALbytes. Managerauthorized explicitPRIVATE _read_dry_run override foractualrun finalcanonicalpreview; canonicalSyncRequest.dry_run/store.preview/noimport and allpins/guards stay, publicprint/dryrun/recovery defaultstrict. Existingcallerdisablechannel setting alsohonored.122focused pass includingactualrunfinalread/publicpreviewandWAL/locktests. Immutablee781 control nowreproducesR1planfailure +R2read1.133s>0.5budget; firstcontrolsetup-lockfailure preserved, correctedcontrolGCallowsactualbudgetfailure. FullcorrectedMac/Linux/build running; originalreviewer recheckrequested before anynative. Basee781 full1671 remainsqualifiedtooldsource.

### CHANGE-007 correction round 2, reviewer/1

Exact97f02dc R1/R2 independently closed at source/portable level;211 focused checks
pass including both original WAL-launch/0.5s lock-budget reproductions; Ruff20files
pass. [Verdict](../../../probes/TASK-013/backend-startup-review/implementation-round2/review.md).
Actual-final-read private override keeps canonical preview/noimport/pins/guards;
public previews/recovery default strict. No further source correction before
bounded native oracle assessment; no native/fullTASK-013 acceptance or taskmove.
No product changes, all reviewer checks ended/nativeclear; peer changes preserved.

### CHANGE007 private constructor compatibility correction

Full97f02dc Mac/Linux matrix found7 direct-private-constructor TypeErrors and1669
passes; preserved corrected-mac-full.txt and corrected-linux/.631e098 restores
default private read intent from SyncRequest.dry_run while retaining the explicit
actual-final-read override.228 focused checks pass, Ruff/142format pass. Fake-child
cleanup test now waits for bounded child readiness before exercising _call timeout;
old .75s startup-dependent failure preserved separately. Product timeout unchanged.
[Evidence directory](../../../probes/TASK-013/backend-startup/implementation/)
contains failed selection/timeout runs and passing constructor-focused-final.txt.
Full final Mac/Linux/distribution checks running exact631e098; no native run yet.

### Constructor follow-up and draft cold fixture preflight, reviewer/1

631e098 independently passes218 activation/cold/run/preview/sync checks incldirect
privateconstructor calls; Ruffpass. [Follow-up verdict](../../../probes/TASK-013/backend-startup-review/implementation-round2/review.md).
Draftcontroller needs optionalserviceconfig absence handling before mismatchcase
([preflight](../../../probes/TASK-013/backend-startup-review/cold-fixture-draft-preflight.md));
no production correction/newnative invocation needed. Finalcapsule exactpreflight
and nativeverification stillpending; no taskacceptance/productedits/native run.

631e098 final Mac1676pass/1deliberatenativedeselection/90.53combined; LinuxARM1676pass,
85.3493actualbranchcoverage, native0/containerremoved. Exactsourcearchivea4326b64,
wheel9622ece1. Buildsuccess; workflow/distribution stillrunning. Nativecapsule
267a60bc/controllerbb25c5ea prepared withsamepins/invoke100/outer120; noexecution.
Originalreviewer fixturepreflight requested before boundedcoldoracle.

Final631e098 workflowlint/build and29distributionchecks passed;
implementation/verification.json records exact runtime wheel/source correspondence.
Reviewer preliminary fixture issue corrected: optional serviceconfig preserves
originalabsence/bytes acrossownedmismatchcase. Regenerated finalcapsule7ac6ccf6/
controller643a1bce, originalsource/wheel unchanged. No nativeexecution; final
immutable reviewerpreflight pending.

### Frozen cold native fixture preflight, reviewer/1

Checkpoint1f0b142 capsule7ac6ccf6/controller643a1bce verified vs631e098 exactarchive
and62wheelruntimefiles; embeddedchild/observer/source match. [Preflight](../../../probes/TASK-013/backend-startup-review/cold-fixture-preflight.md).
Optionalconfigabsence corrected, synthetic-source preview explicitlyregistered.
No source/fixtureblocker for alreadycoordinated singleboundednative run after
completed checks; nativeclear. Preflight only, no nativeexecution/fulltaskacceptance.

### CHANGE007 actual cold native oracle submission

Final631e098/capsule7ac6ccf6 installedLinuxARM nativecoldoracle PASS,
[findings/reproduction](../../../probes/TASK-013/backend-startup/implementation/findings.md).
Strictcoldpreview noinit/nohelper; actualcoldexport no persistentservice/helper;
receivingprofile mismatch refusedbeforehelper. Oneactualcoldimport interrupted
aftercandidate persistence ->strictpreview5 ->freshprocessaliasrecover0 once with
SAMEreceipt/sourceunchanged. OrdinaryCore sameSID resumesoldcontext underfresh
PID/token/label and nativeforegroundnormally startsreplacement. Newturn preserves
nativeprefix andcanonical+2, oldactivationUNKNOWN. BothTUI0/serviceStop0; provider3
(initial2+explicitnew1), infrastructure0; audit/denials/rm pass. Exact62runtime
source/wheel/nativesourcehashes match. No realcredentials/paidtokens/provider used.
Originalreviewer boundedcomponent assessment requested; native resourceCLEAR,
no further campaign. FullTASK013/018/Mac/differentharness routes remainopen.

### Cold native evidence and remaining task scope, reviewer/1

Evidencefbb2a39/source631e098 qualifies boundedCHANGE007 coldIO/sameSID Core
resume; [assessment](../../../probes/TASK-013/backend-startup-review/native-assessment.md).
62runtimehashes/rawcommands/importonce/child5-5-0/sameSID distinctPID68-317/
transcripts/provider3-infra0/normalcleanup agree. Source/evidence only, no replay
needed; nativeclear. Correct stale configuration.md startup/read statements.
[Scope trace](../../../probes/TASK-013/backend-startup-review/remaining-scope.md):
Darwinnative is not a Linuxadapter acceptance gate; all12routes/hostedintegration
belong015/018. Beforefullsubmission mapOWNcriteria and dispositionexplicitnative
acceptance-test deliverable (works currently versiononly/emptyclients). No new
campaign/framework/requirements/taskacceptance/specsync/archive authorized here.

### Reusable native adapter tests source checkpoint

Manager authorized smallestpromotion ofexistingverifiedoracles. Added
works/tests/native/test_opencode.py andprivate opencode controllers/observation
fixtures adapted from priorcold/send/rootfamily/launchcase oracles. CurrentPython
product (exactpackagepath check), not frozenarchive/passreport; per-testshortprivate
workspace, existingmanifest/binary/node/lock checks, mandatorychildaudit/denials,
fixedlocalmock, boundedcalls/normalcleanup assertions retained. Originalprobes
unchanged. OpenCode cases map actualfourtests, no otherclient or routeclaims.
Test-only --suite adapter selects cases; existingacceptance defaults stillrequire
all incomingroutes.44focused dispatch/manifest/isolation checks pass, all5native
nodes collect without execution, Ruff/148format pass; fivecontrollers/generated
observer compile. No newnativeexecution or changedruntimebytes. Originalreviewer
source/dispatch preflight next; actualpromotion execution remains unclaimed.

### Native promotion source/dispatch assessment, reviewer/1

815a4d6 sourceassembly has no confirmedcorrection;44 independentdispatch/isolation
checks pass,5nativecollect/Ruff9files pass, runtimeunchanged631. [Review](../../../probes/TASK-013/native-promotion-review/review.md).
Strictacceptance routes/otherclient gates retained, actualcurrentpackage/pins/mock
provider/audit/cleanup andcasecoverage verifiedinsource. Remaininggap is actual
executionofpromotedwrapper/pertestpaths/providerassembly; recommend ONE bounded
run ofexistingfourcases underexistingisolation, nonewscenarios/campaign. Manager
coordinates; reviewer no nativeexecution/nativeclear. Fullsubmission follows
thatvalidation+finalchecks, no Darwin/allroutes dependency or acceptanceyet.

### Promoted suite validation and fixture-only correction

815a4d6 fullMac/Linux1679pass/5native deselections/branchfloor met. Oneapproved
fourcase currentinstalledwheel validation ran40.15s: rootfamily, nestedlaunch
andSENDqueue PASSED; cold FAILED afterfirstnormalTUI0. All4executed/noskips,
containerremoved/nativeCLEAR. Preserve promotion-native-first/ andmanifestf2dd3ec7.
No runtimecorrection. Firstpytesttupleassert abbreviatedcontrollertrace; oldtest
TemporaryDirectory also deleted privateevidence, so exactfailedassertion cannot
be recovered and itscause is notclaimedverified. Confirmedadaptationdifference:
evidenceout nestedinsideWorkspace thatcoldstrictpreview snapshots, unlikeoriginal
externalout; activeaudit/providerfiles contaminatedobservedfootprint.
Correctedtest-only evidenceout to pytestretained tmp_path outside shortnative
Workspace; pytest.fail emits fullcontrollerstdout/trace onfailure. Originalreviewer
preflight beforeONEfailedcoldcase repeat alreadycoordinated bymanager; no rerun
ofthreepasses. Same631runtime/pins/bounds/localmock, no paidinference.

### Promoted cold fixture correction preflight, reviewer/1

cf5b591 testonlydiff verified: nativeWorkspace separate from retainedpytest
evidence, fullfailureoutput; runtime/controllers/assertions unchanged.44independent
checks/5nativecollect/Ruffpass. [Review](../../../probes/TASK-013/native-promotion-review/review.md).
No sourceblocker for managercoordinated ONEfailedcoldcase replay; retainnewpytest
evidencebeforecontainerremoval and3priorpasses/firstfailure. No replaybyreviewer,
nativeclear; exactoldfailureline remainsunknown/fulltaskunaccepted.

### Targeted promoted cold test result and export limitation

ONEcoordinated correctedcf5 coldtest PASSED1/0fail/0error/0skip in16.32s under
currentinstalled9622wheel; [JUnit](../../../probes/TASK-013/backend-startup/implementation/promotion-cold-recheck/cold-junit.xml)
andstdout preserved. Capsule58e161bc/sourcearchive22b19484. Outerwrapper result
is FAILED AFTERpytestsuccess because artifactcopy glob assumedtestbasename
...core_resu*, while pytest's30characterprefix is ...core_res. No detailedcase/
controller/provider/trace was exported; cannotrecover fromremovedcontainer and
notclaimedpresent. Native slotCLEAR/containerremoved; no furthernative replay.
Threeactual815passes andtargetedcf5coldpass qualifyseparately; firstcoldfailure
andexportfailure remainimmutable. Original631fullcoldrawproof remains separately
qualified. Runtimeunchanged; finalsource/evidence/fullsubmissionassessment requested.

### Qualified promoted native test execution, reviewer/1

Verifiedcf5coldJUnit/stdout1PASS16.32s/0fail/0skip and62runtimehashes. Outerwrapper
FAILEDafterpytestpass at artifactglob; detailedcase/provider/trace notexported,
containerrm verified. [Qualified verdict](../../../probes/TASK-013/native-promotion-review/review.md).
With3prior815passes/sourcecorrection/prior631detailedcoldproof, promotionassembly
verification sufficient; no furthernative rerunneeded/no overallwrapperpassclaim.
No additionalownTASK013 blockeridentified; prepareexactfullLinuxsubmission with
finalchecks/map/limitations. Fullreview/acceptance stillpending, nativeclear.

### Full Linux implementation submitted, developer/1

Executor acceptance map andcheckedcriteria above are complete forverifiedLinux
2.0.23/ARM64 scope, subjecttooriginalreviewer independentacceptance. Runtime631,
reusabletests815+testonlyfixturecorrectioncf5. Final1679Mac/Linuxportablepasses,
5deliberatenativedeselections, coveragefloor;44focuseddispatch/isolation +Ruff/
148format pass. Finalbuild/29distributionchecks pass; wheel833a6016 runtime62files
byte-identical to native9622wheel. [Exactfinalverification](../../../probes/TASK-013/backend-startup/implementation/submission-verification.json).
Whole-task native evidence isconsolidatedabove; promotedtestexecution qualifiers
remain3passes815+1coldPASScf5, firstcoldfailure/outerartifactexportFAIL preserved,
missingdetailedexport explicit. Reviewer assessed evidence sufficient; no further
nativerun requested. Futuregenerator uses explicitretainedbasetemp andbasename-
independentdiscovery, two-namefilesystemcontrol/compilepass, notexecuted; frozen58
capsule unchanged. Allownchecks ended/nativeCLEAR. Macnative notadvertised;
TASK015routes/TASK018hosted/fullrelease remainopen. No selfacceptance/specsync/
archive/publish/paidinference; ownerrootAGENTS/LICENSE unchangedbyexecutor.

### Final independent acceptance, reviewer/1

ACCEPTED whole submitted8e5f8e0 Linux OpenCode2.0.23 scope (nativeLinuxARM64
evidence). [Final review](../../../probes/TASK-013/final-review/review.md),
[verification](../../../probes/TASK-013/final-review/verification.json):1679independent
portablePASS/5nativedeselections,85.22actualbranchcoverage/Ruff148/build/29distPASS;
independentwheel833a6016 exactsubmittedbytes/62runtimefiles verified. Owncriteria
reconciled with prior independentcomponentreviews; all returneddefects closed.
Promotednative3passes815+cf5coldpytestPASS qualified: outerexportFAILED/missing
detailedduplicatecasefiles remainsrecorded, no overallwrapperpass/replayclaim.
TUIquit-await limitation explicitstop/reconcile, shellnativechanneldiscovery
unsupported. No Macnative/allroutes/TASK015/018/hosted/release acceptance.
Originalexecutor/reviewer/dependencies/reviewhistory preserved; taskmovedtodone.
No productedit/newnativecampaign/specsync/archive; nativeclear, ownerpeerchanges
preserved. Manager notified after recording this acceptance.
