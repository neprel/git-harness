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

## Acceptance criteria

- [ ] Test startup/resume/clear/exit.
- [ ] No sender inference or guessed socket protocol.
- [ ] Native history import/resume verified.
- [ ] Unsupported transport documented.

- [ ] Implement all common Harness methods in works/src/git_harness/harnesses/claude/adapter.py; construct hook entries in Python and selectively merge the user's settings.json. Keep native history conversion in that package. Do not ship a JSON template.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [ ] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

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

## Guarded private history storage checkpoint

Product86f7eab adds Claude-local fresh storage, SHA256
d587dc4ab930d6a6a38b7322682b17b0c571a160b6312b1adaf9ce1543acb855,
with upstream MIT publication provenance preserved. Fresh UUID, cross-project
and published-session collision checks, complete exclusive0600 link publication
through an opened directory, original-prefix checksum/projection sidecar and
actual readback are required. Existing native files are never replaced.
MissingHistory needs a validated own import record; unknown UUID/supplied-path
absence refuses. Symlinks, unverified custom project-dir/long hashed layouts and
malformed evidence refuse. A failed sidecar publication leaves an unverified
orphan transcript (explicitly tested), never a verified return or invented
missing-history attestation. No config/auth/native service changes.

28 focused and1081 portable tests pass on macOS3.12.13 and Linux3.12.12, no
skips/one native deselection; exact branch figures in storage-coverage.json and
storage-linux/report.json. Ruff/format/build and29 installed checks pass. Exact
current history+storage modules pass actual295 rich and compatible-compaction
cold resume (`native-product-storage295`, `native-product-storage-compaction295`).
Both verify fresh publication/readback/projection, retained same-ID physical
prefix and exactly2 new portable events. Summary probe retains13 exported events
but only1 post-compaction tool pair in model context; no context-loss waiver.
Driver source9973414 is the provisioned base, with exact module overlays recorded
separately. All containers removed, loopback audits pass. Public adapter/caps and
common guards unchanged; TASK-012 remains incomplete, no submission/acceptance.
