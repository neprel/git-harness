# Bootstrap/native compatibility independent audit

Reviewer/1. Baseline HEADceb237196d422593a2846a3b5e9a043ef63eb1c1,
installed Git Harness1.0.0; product/workflow unchanged during audit. Manager
requested FEATURE-007 bootstrap audit, then reported explicit owner decisions
covering ALL FIVE adapters: remove harness app-release/native-binary allowlists,
OS predicates rather than CI-CPU restrictions, always test official latest,
actual versions only in technical reports/manifests/historical evidence. No
implementation or new task transition is performed. Migration is manager-led;
legacy40tasks remain in done, no active review assignment. Prior native Codex
channel is owner-authorized solely for this unregistered bootstrap exception.

## Result and authority

The host is darwin/arm64. Installed1.0.0 imports all five adapters with EMPTY
capabilities; configure is blocked before its portable hook builder runs.
[Installed inspection](installed-capabilities.json) also verifies seven relevant
installed Codex/OS-helper modules equal checkout bytes. This is a runtime CPU
allowlist, not a demonstrated ARM ABI failure.

Prior SPEC verified-platform paragraph/R2 evidence and approved CHANGE-011
required platform evidence and not bypassing guards; they did not impose literal
CI hashes or CPU tuples as universal product requirements. The new owner decision
supersedes old exact-build support restrictions. Current SPEC/FEATURE-007..012
pin/version-gate claims and FEATURE-011 provisioning policy need coherent revision
before implementation. FEATURE-006 pinned hook invocation concerns Git Harness's
own installed helper; do not accidentally remove that integrity/version binding.

Python handles much OS/CPU adaptation, but ctypes calls native ABI. Source uses
explicit C widths/prototypes, public macOS libproc/getpeereid/LOCAL_PEERPID and
psutil. [SDK check](darwin-abi.json): actual source structures match SDK26.2
C sizeof/selected offsets under BOTH clang arm64 and x86_64 targets:
Descriptor8, FileInfo24, VStat136, VInfo152, FDInfo176, BSDInfo136. Ordinary actual
ARM kernel FD-lock/close/reuse, PTY and Unix-peer controls plus refusals all pass:
119tests in1.12s; [log](ordinary-tests.log). No native harness executed. No ABI
rewrite or new platform framework is justified by these findings. This does not
prove latest real client protocol/lifecycle behavior on ARM.

## Runtime scope map

[Source locations](runtime-gate-locations.txt) are an initial search index;
classification below distinguishes application releases from internal formats.

| Adapter | Remove/update application/build restrictions | Preserve actual contracts |
| --- | --- | --- |
| Codex | adapter/registration CPU tuples; registration/owned/probe digest lists; api initialize/thread cliVersion, history/index cli_version equality; read_context client_version; old release stamped in imports | actual selected executable/process UID/birth/argv/cwd/home, exact socket peer, root/SID/admission, guarded finalization, writer locks and prefix/cursors |
| Claude | supervisor/metadata CPU and executable hash membership; metadata/import_activity native version; history READ_VERSIONS/channel-envelope release gates; read_context static client_version | native ownership/birth/SID/home/cwd, paired End/captured receipt, channel handshake/actual status, canonical history semantics |
| OpenCode | Python adapter DarwinCPU, API/origin/witness/cold app version equality; plugin.ts/registration.ts app.version constants; history native_version and cold CLI --version equality | actual service/plugin identity, native URL/PID/peer, immutable session/activation binding, queue receipt and actual export/import/DTO contracts |
| Pi | Python and extension.ts OS/CPU + app VERSION gate; Node/CLI/module digest constants and EXACT165-module count; package app version; native/read_context/history version equality | package name and actual declared/canonical entry, actual Node/entry process identity, native SDK context/pipe peer/ownership, queue/admission and history tree schema |
| Antigravity | native.SUPPORTED/CPU, PIN and exact BINARY_SIZE; same checks in adapter/runtime/foreground/write; runtime app version and read_context app version | selected executable and actual process/cwd/home, status/hook/source binding, endpoint credential ownership, Connect methods/wire schema, SQLite/checkpoint/history integrity |

Removing a digest list must not remove stable regular-file, selected executable,
package identity or argv bindings. Pi's native module fingerprint is different
from Git Harness-managed integration resource integrity: keep the latter.
Preserve own Core GUARD/installed invocation/__version__ checks. Do not replace
build allowlists by process-name-only or socket-only acceptance.

Codex path details: Client.__init__ checks initialize userAgent VERSION/home;
_current() only checks budget/liveness, NOT version. Direct registration checks
rollout cli_version, not independent RPC version; probe._native has no version
check apart from the executable fingerprint. Under the new decision releases
are observed, not rejected; still bind the actual selected native executable and
record actual/unknown version rather than claiming all paths already use RPC.
Owned launch currently selects PATH codex and then verifies actual backend PID/
peer. Test official CLI wrappers/package entry behavior: deleting SHA alone must
not bind a Node launcher PID while the real native server is its child. Resolve
existing supported package/entry contracts, not a new generic launcher mode.

Codex Darwin FWASLOCKED is explicitly sticky. Current proof depends on the
native coordinator retaining the SID file/lock and taking coordination on close.
Remove old-build allowlists as approved, but preserve lock/PID/inode/coordinator
checks and test that actual latest native writer behavior still meets this
contract. Ordinary ABI success is not proof of this native invariant. Adapt on
actual behavior change or report an unverified operation; no broker/census.

## History and non-target versions/hashes

Keep internal schema/protocol/codec versions: JSON-RPC/MCP/Connect formats,
OpenCode registration v1/v2/origin v1, Pi JSONL version3, read-context/checkpoint
version1, canonical codec formats and cursor/prefix/destination integrity.
Codex cursor.format_version currently embeds APP VERSION; decouple native-release
compatibility from codec identity while preserving accepted old cursor tags and
prefix/source checks. No bulk rewriting of existing histories/cursors.

All four read_context modules currently stamp/check hardcoded client_version;
Pi/OpenCode storage/API also pass constant native_version to decoders. Codex and
Claude serializers write old app releases. Carry observed actual destination
metadata instead; do not fabricate the former pin as the current version. Parse
understood record/schema fields independently from app release, retain foreign
SID/cwd/owner/provenance/loss checks and historical records byte-for-byte.
Deterministic endpoint hashes and operation/content fingerprints are not release
allowlists and remain. Unknown native layouts/protocol changes fail the actual
contract, not a release-number allowlist; no blanket permissive parsing.

## Latest CI and documentation

Existing provisioning support CLIENTS and committed npm locks select old releases;
Antigravity has two static release URLs/pin JSON/exact sizes. Revise those existing
resolvers to choose official CURRENT latest for each of five tools at provisioning,
select actual OS/CPU artifact, and record resolved version/URL/package integrity/
computed executable digest in the existing manifest. Use a per-run resolved install
rather than the old committed harness release lock as an update veto. Preserve
registry/download integrity, safe extraction, isolation and unrelated uv/dependency/
action pins. A freshly resolved package integrity hash is not a runtime allowlist.
Official Antigravity current-release discovery/integrity source needs concrete
verification; do not guess a versioned URL or silently fall back to an old pin.

Update scripts/provision_native.py, tests/support/provisioning.py, Antigravity
provisioner/pin selectors, native test_pinned_version.py and capsule/controller
literal expectations, manifest/reporting and .github CI/release step labels/cache
keys as required. Keep existing workflow/triggers and functional gates: test the
resolved latest build's actual identity, registration, configured delivery/idle/
busy/uncertain paths, history roundtrip and cleanup. No daily workflow requested.
Do not turn an observed artifact hash check into acceptance of only an old build.

[Current-document index](current-document-locations.txt) includes root/works
READMEs, works/docs configuration/registration/history/testing/CLI, current SPEC,
FEATURE-006..012 and TASK planning prose. Remove concrete app-release support
numbers and stale pinned-build prose from current-facing docs/specs; describe
functions and supported contracts, link technical test reports for actual tested
versions. Preserve Python minimum, protocol/schema versions and all historical
archived changes/tasks/probes/fixtures and upstream evidence.

## Minimum verification and disposition

1. Approve coherent updated contract/task scope for all five before code; no new
   transitions until manager-led migration adoption is complete. Owner removal/
   latest/doc policy is already decided; no repeated approval request for it.
2. Ordinary regressions: Linux/Darwin both CPU labels, no native release/digest veto;
   changed selected executable/UID/birth/peer/home/root/SID/entry still refuse;
   unrelated config preserved; new app release with same contract works; malformed
   actual contracts, unknown schemas, stale callbacks/delivery remain refusing.
3. History regressions: different app version but same understood format, legacy
   cursor append/repeat/idempotency/prefix and destination version provenance;
   no fabricated current version or deletion of internal format guards.
4. Existing latest provisioning tests plus actual isolated latest per-adapter
   functional gates and shared cycle on approved OS runners. A focused isolated
   DarwinARM bootstrap proof remains needed before claiming real ARM native
   behavior. Do not run owner-host native clients or paid turns for this audit.
5. Configuration/source correction alone does not repair installed1.0.0. Test the
   packaged correction and perform only authorized installed-release/fleet setup;
   leave current configs/sessions unchanged until migration/supervisor steps.

No product/config/CI/source implementation, installed package update, native client,
paid inference, push/publication, new session or task transition performed. SDK
headers were read/compiled without copying or modifying upstream files. Sources:
Python ctypes documentation https://docs.python.org/3/library/ctypes.html and
Apple proc_info.h https://github.com/apple-oss-distributions/xnu/blob/main/bsd/sys/proc_info.h;
local SDK source/hash and C assertions are recorded in darwin-abi.json.
