# TASK-011 initial interface investigation

Developer/1. TASK-007 independently accepted at5ff9e3a. No Codex product changes
or native client execution yet; capabilities remain empty. Root LICENSE preserved.

The current native test lock/provisioning pin is Codex0.144.4. Its verified release
source inventory has SessionStart/Stop but no SessionEnd runtime handler, and the
complete CLI subcommand enum has no queue command. This is source evidence, not a
runtime support claim. Existing baseline cannot cover the full current FEATURE-007
interface. Release tag peels to8c68d4c87dc54d38861f5114e920c3de2efa5876; root tree
is d6dab766c34a30ef1cd9c963c6ed6754e7367234. Per-file Git blob/SHA-256 checks and
Apache LICENSE/NOTICE are under codex-source-0.144.4.json and codex-source/.
The initial source assertion equated a ref-tree response sha with the commit tree
sha; the API response uses the commit sha for that request. Separate immutable
commit/tree/blob checks now establish provenance; codex-ref-check.json preserves
all observed values and git ls-remote independently confirms annotated tag/peel.

Codex0.165.0 release source at360319d8dee62d87e2d59fc0c21805d79519cfed has Queue
and SessionEnd handlers. End defaults to1s and caps at3s, within native shutdown's
5s bound; generated shutdown must reserve time for stop even if sync fails. This
matches the newer installed version observed by TASK-001, but hooks/queue/native
resume still require fresh isolated runtime verification. See codex-source-0.165.0.json.
Request manager approval to update only the Codex test pin/integrity lock to0.165.0
for native verification; no other client or Node version change proposed. Do not
edit those pins before reply.

Pinned uv base index supports Linux arm64 and amd64. Existing native provisioning
is Linux x86_64 only, so a no-network amd64 bootstrap is being tested before any
client launch; image download remains in progress. Verify actual egress denial
and syscall auditing before native execution. macOS's existing helper refuses
client launch because syscall audit is unavailable; do not waive that boundary.

Pinned session-migrate Codex/common/model/jsonl/error/LICENSE files were retrieved
and match TASK-001 SHA-256 manifest. Retain MIT notices when adapting applicable
history code. No experimental code is product code or native acceptance evidence.

## Confirmed local amd64 audit limitation

The pinned base bootstrap completed as Linux x86_64; own /proc/exe is the expected
Python path and real IPv4/IPv6/DNS errors are ENETUNREACH with loopback reachable.
The Git/strace prerequisite image completed. A fresh no-network/no-mount container
with SYS_PTRACE ran a synthetic Python loopback connect under strace: child exits0
and connects, but trace contains no loopback connect. Audit is therefore unproven
under amd64 emulation on this arm64 engine. No native client was launched. Probe
returns4, result unavailable, and container removal is confirmed. See
amd64-audit-probe.json, amd64-audit-driver.json and commands. The initial archive
attempt had a relative Git pathspec error before any container; attempt1 metadata
is retained and the corrected source archive was used for the actual probe.

The native audit helper should positively verify it can capture a synthetic
loopback syscall before any client, rather than accepting an empty trace as proof.
A native arm64 route needs the existing Node22.19.0 arm64 archive (official digest
recorded), Codex's already locked linux-arm64 artifact, and generic provisioning
architecture selection. Request manager approval for these test-infrastructure
changes; no runtime dependency/Node/client version or foreign harness change.
Keep x86_64 native support/gates unverified locally; do not bypass the audit.

## Verified infrastructure checkpoint

Approved candidate pin bdf36bb contains only Codex0.165.0 lock/provisioning/docs
changes. Generic audit/arm64 infrastructure is68b4757; 36 focused tests and the
corrected full884-test suite pass, actual branch88.28%. The original full run's
timer output-synchronization race (883 pass/1 fail) is retained; five targeted
rechecks plus full rerun pass after waiting for the existing send outcome before
Ctrl+C. Timer product behavior/accepted requirements were not changed.

Actual arm64 preflight on68b4757 passes mandatory grandchild trace capture, real
loopback, child IPv4/IPv6/DNS denials and rejection of the deliberate external
attempt. Container removed. Source-archive and script/image hashes are recorded
in arm64-audit-driver.json/probe.json. No Codex client has run yet. Node/client
provisioning and native behavior remain required. Old baseline preflight is
retained under baseline-arm64-audit/; amd64 failure remains unavailable.

## Native arm64 provisioning and first execution

`provision-arm64.py` runs the checked source provisioning script from works/ in a
fresh container, installing only public Node22.19.0 and Codex0.165.0 artifacts.
No Codex client executes during this connected setup. The observed arm64 vendor
path matches the provisioner; lock/archive/binary hashes are in
arm64-provision-manifest.json. Container is disconnected before a local-only
prerequisite image is saved, then removed. No image is published. Native probes
use fresh no-network/no-mount containers from that local image. Reproduce from
works/: `uv run --locked python ../probes/TASK-011/provision-arm64.py`, followed by
`uv run --locked python ../probes/TASK-011/run-native-probe.py SCRIPT NEW_DIRECTORY`.
Use new evidence directory names; preserve earlier attempts.

`native-initial` passed exact --version but FAILED the exec syscall audit:
blocked DNS attempts for chatgpt.com, api.github.com and ab.chatgpt.com. All were
ENETUNREACH; no exception/allowlist is applied. This is failed offline evidence.
The container was removed. Source config schema from the exact pinned commit is
verified by Git blob and SHA-256 in codex-0.165.0-config-source.json.

`native-offline` uses supported explicit check_for_update_on_startup=false,
analytics.enabled=false, feedback.enabled=false, OTEL exporters=none, and feature
remote_models/plugins/remote_plugin/recommended_plugins=false in the private home.
It passes the positive grandchild audit, real external denials, exact version,
actual exec with one fixed loopback Responses reply, no provider rejections and
no non-loopback attempted connection in the actual audited process tree. Native
rollout is preserved from this synthetic-only session. No user configuration,
authentication or session is read. This proves only pinned arm64 exec behavior;
TUI lifecycle/delivery/import/resume remain required, and adapter is unsupported.

## Native import and TUI checkpoints

`native-import` uses the exact retained MIT upstream serializer in the private
container to generate a new legacy session, then actual Codex0.165 exec resume.
Provider input contains two copies each of the repeated user/assistant messages;
the same native ID receives the new completed fixed turn and transcript append
preserves the original prefix. All real connections pass unchanged syscall audit.
No existing native session is overwritten. This establishes the legacy writer
candidate's compatibility, not acceptance of a future product converter.

`native-tui-initial` reaches the fixed reply but fails the audit because the TUI
unconditionally requests raw.githubusercontent.com announcement_tip.toml.
Exact pinned lib.rs/tooltips.rs confirm the call without a local disable at that
call site. Subsequent TUI probes use the supported HTTPS_PROXY/NO_PROXY route
verified in pinned http-client/outbound_proxy.rs: a private loopback fixture
returns503 for every CONNECT without DNS, socket forwarding or tunnel creation.
The direct loopback model endpoint bypasses that rejecting proxy. This is test
configuration only, never product/user configuration. The announcement is NOT
disabled; attempted destination/rejection are recorded honestly. Real network
namespace denial and positive child tracing remain mandatory and unchanged.
Manager explicitly accepted this fixture route with these constraints.

`native-tui-offline` and `native-tui-complete` pass connection auditing and provider
response, but fail controller assertions (first waited for idle instead of done;
next wrote /quit and Enter in one burst, which the TUI treated as pasted text).
They are preserved failed probes. The final `native-tui-quit` separates typing
from Enter, observes completed response and native exit0, and passes actual audit.
TUI makes a second local Responses call for its generated title; this is explicit
fixed provider traffic, not paid inference. Both requests are saved and checked.
Every probe's container is removed, including failed controller attempts.

`native-tui-queue` attempts the shared-daemon path, but Codex exits1 before model
requests because `ps` is absent from the minimal image. The explicit stop returns
notRunning. No queue acceptance or wake is claimed. Requested procps as an OS test
prerequisite; no client/runtime Python dependency change. Native lifecycle/queue
and product implementation remain incomplete.
