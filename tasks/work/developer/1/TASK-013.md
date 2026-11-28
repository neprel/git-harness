---
id: TASK-013
title: Implement OpenCode adapter
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-009", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010", "TASK-023"]
---

# Implement OpenCode adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-013/`.

Implement TUI plugin lifecycle, API transport and official history transfer.

## Acceptance criteria

- [ ] Plugin registers resumed session and actual target.
- [ ] Queue behavior and no implicit service launch verified.
- [ ] Native import/export and resume tested.
- [ ] TUI cleanup and nested discovery documented.

- [ ] Implement all common Harness methods in works/src/git_harness/harnesses/opencode/adapter.py; keep plugin.ts and native history conversion in that package.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [ ] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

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
[findings](../../../../probes/TASK-013/findings.md).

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
[Findings](../../../../probes/TASK-013/findings.md) distinguish invalid early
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
[findings](../../../../probes/TASK-013/findings.md). Public adapter/capabilities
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
no native control started. [Report](../../../../probes/TASK-013/peer-feasibility.md)
bounds next experiment and retains unknown/reload/logical-writer limitations.

## Manager scope: peer-bound control

Source-only checkpoint `2342092` supports one private Linux ARM experiment; see
[feasibility](../../../../probes/TASK-013/peer-feasibility.md). Use the exact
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
limits and reproduction: [peer findings](../../../../probes/TASK-013/peer-bound/findings.md).
Prepare immutable snapshot for original reviewer independent evidence review;
no task completion, neutral proposal or product integration is claimed.

### Independent peer-bound evidence review, reviewer/1, 2026-11-28

Verified exactb433be6 scoped evidence. Independent exact-script native replay
passes12 first-view/14 concurrent/death controls. A separate test-plugin-only
on-wire attack run refuses stale challenge, foreign token, duplicate key and old
activation acknowledgements from the verified native peer. Strict audit/denial,
five fixed provider requests per run and complete owned cleanup pass.
[Assessment and reproducible raw evidence](../../../../probes/TASK-013/peer-bound-review/review.md).
No correction requested to the qualified evidence. This is not registration/stop,
neutral-contract, adapter or full-task acceptance. View exchange remains separate
from logical writer activity; integrated origin/label/mutation/cleanup/platform
boundaries remain unproved. Task stays assigned/incomplete; reviewer native runs
have ended and both containers are removed. LICENSE preserved.

### Source-only next bridge scope while TASK-023 is reviewed

Optional Core interfacea07b4e1 mapped to existing pinned peer fixtures in
[findings](../../../../probes/TASK-013/findings.md). Smallest candidate is one
private real-Core enrollment bridge with native closure-owned helper/channel,
full final label/transaction binding and exact immutable callback receipts.
Actual helper-origin/channel and installed-code provenance remain first proof
gates; existing server-peer witness alone does not establish them. Durable
route/recovery/resource/trigger gates and quit-ordering limitation are explicit.
No native run/product/common/config/capability change now. TASK-023 corrections
take priority; implementation waits for its acceptance and concrete manager scope.

## Next gated native enrollment scope after TASK-023 acceptance

Manager coordinated the new common-foundation dependency with developer/1.
This scope becomes executable ONLY when TASK-023 is independently accepted in
done/. Until then, source-only preparation is allowed and review corrections
take priority. Owner-approved CHANGE-004 already authorizes this conditional
integration investigation; no additional owner confirmation for routine choices.

Use one pinned OpenCode2.0.23 Linux ARM TUI launch in the established disposable
fixture, accepted exact Core bytes and existing strict audit/denial controls.
Zero inference/provider requests, no queue/send/history mutations. Preserve
normal native trust, fixed provider, positive traced-child preflight, version/
image/source/module identity, finite resources and cleanup evidence.

1. Prove actual invocation origin first using the real trusted native closure's
   fixed-code ephemeral helper and privately inherited duplex channel/per-child
   grant from source plan97c9dba. Independently verify real process/birth/boot/
   namespace/UID/code/channel identity and native responder; copied PID/hash/
   JSON/fixture IDs alone are insufficient. No bearer grant in argv, environment,
   descriptor, intent or persistent invocation_id. State trusted-plugin/process
   assumptions explicitly; do not imply general cross-UID/platform security.
2. Before any Core label publication, refuse a manually launched same-argument
   helper, copied/replayed invocation, forged parent/channel, wrong responder/
   code, and mixed target/activation/owner. A failed origin gate ends the probe
   with no guessed authority, descriptor publication or registration repair.
3. Only after that gate, use the ACTUAL accepted Core registration API through
   a private adapter/fixture (no global registry or public capability change).
   Verify actual generated final agent_id/runtime/full key/transaction enrollment
   in the native closure, exact durable intent/commit and RegistrationReceipt.
   The real owned helper reply must bind its captured route and final tuple,
   never today's descriptor. Repeated init must keep the same enrolled label.
4. Keep a stable trusted responder and bounded helper/connection/frame/state
   caps with absolute total deadlines. All native closure enrollment is through
   its owned channel, not the general readonly witness endpoint. Retired state
   never revives; lost state/reload/endpoint remains unknown. Preserve independent
   backend/writer activity and old-trigger exclusion.

Limit to one TUI and at most twelve owned helper invocations in this scope; stop
on the first invalid authority hypothesis. Do not add route/crash/quit-order
loops to force success. End at an immutable evidence checkpoint for independent
review; full transition/crash/trigger/native-support proof needs a subsequent
concrete scope. Reap owned helpers and quit normally; preserve any forced cleanup
as failed/qualified evidence. No automatic quit-stop, installed user integration,
manual-init support or native capability claim follows from this experiment.
No private probe logic may weaken common Core checks to make the fixture pass.
