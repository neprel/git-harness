# Portable verification

Hosted portable checks run the same Python 3.11/3.12/3.13 matrix on `ubuntu-latest`
and the standard free `macos-15-intel` runner. Native compatibility requires the
separate real-client scenarios; the portable matrix alone does not establish it.

Run from `works/`:

```sh
uv sync --locked --dev
uv run --locked pytest
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv build
uv run --locked python scripts/verify_distribution.py
```

The default pytest selection runs `unit` and synthetic `integration` tests and
excludes the explicit `native` marker. The version foundation checks executable version/integrity. Separate adapter and
shared integration cases check compatibility within their verified boundaries. Missing
native prerequisites fail instead of skipping. Both runtime and collection
skips fail the session; deliberate deselection of native tests in the default
suite is not a skip. No synthetic test result certifies native compatibility.

Every current test runs in a temporary working directory with a newly built
environment, temporary HOME/XDG roots, and an empty controlled PATH. No harness,
tmux, credentials, external endpoint, GPU or model is required. The tests start
their own deterministic loopback provider. Subprocess checks
use absolute interpreter/entrypoint paths. There are no model calls. Coverage
measures all product modules and branches, with an 85% minimum and no module
exclusions. The thin `__main__` wrapper is checked in subprocesses even though
that subprocess coverage is not merged into the parent coverage report.

| Approved requirement | Current tests | Scope and later evidence |
| --- | --- | --- |
| FEATURE-001 R1/R4 distribution | `integration/test_entrypoints.py`; `scripts/verify_distribution.py` | Clean wheel/sdist installs, installed fake interface tests, local-wheel uvx, resources/licenses and repository-only test exclusion; release workflow is later. |
| FEATURE-001 R2/R5 command modules/dispatch | `unit/test_cli.py`, `integration/test_interfaces.py` | All ten help/parser/explicit-unsupported paths, fake command without dispatcher edits. |
| FEATURE-001 R3 errors | `unit/test_cli.py::test_common_error_mapping`, `unit/test_values.py::test_delivery_results_preserve_uncertain_and_deferred_outcomes` | Exit codes and stderr mapping; real transport policy follows TASK-004. |
| FEATURE-001 R6 defaults | `unit/test_cli.py`, `unit/test_values.py` | Every current parser default, explicit overrides, required/conflicting options, durations, cron/zone validation, help, environment snapshots/empty/invalid values and fixed policy values. Automatic discovery remains absent until verified. |
| FEATURE-003 R1 adapter extension | `integration/test_interfaces.py` | Complete typed fake harness flow, native unsupported results and parser options from an adapter. No concrete native imports in core. |
| FEATURE-005 R1–R4/R7 storage | `unit/test_history_codec.py`, `unit/test_history_store.py`, `unit/test_history_rotation.py`, `integration/test_history_recovery.py`; `integration/test_interfaces.py` | Strict versioned codecs, repeated identities, complete source-qualified tools/images/compaction, private-content allowlists, disabled/read-only status, exact native cursors/import projections and loss accounting; default/override/invalid size, UTC/numeric/oversized/rollback rotation; journal/data/index/import interruption, unknown tails and malformed indexes, shared cross-process lease. Owning native formats, twenty synthetic routes and the composed native cycle are traced below. |
| FEATURE-005 R4/R5/R7 sync | `integration/test_synchronization.py`, `integration/test_sync_command.py`, `unit/test_history_preview.py`, `unit/test_import_candidate.py` | Shared checkpoint/materialization, repeated-text and prefix identity, source/target loss accounting, missing histories, divergence, corrupt/failed readback, known/unknown import recovery, hook ownership and memory-only dry-run. |
| FEATURE-002 R4 launch | `integration/test_run_command.py`, `integration/test_launch_handoff.py`, `unit/test_launch.py`, `unit/test_identity_environment.py` | Real owned Python foreground children, new/same/cross-harness resume through synthetic adapters, read-only print, separate duplicate lease, init registration without deadlock, fresh restored-owner handoff probe, stale/PID-reuse rejection, inherited cwd/config and stripped identity, native exit/signal status and missing-init warning without child lifetime bound. No real harness or inference. |
| FEATURE-006 R1/R2/R4-R6 config/prime | `unit/test_configuration.py`, `unit/test_invocation.py`, `integration/test_config_command.py`, `integration/test_prime.py` | Managed text/ignore blocks, literal custom names and persistent history visibility, selective owned-hook/resource upgrade with unrelated matcher/order preservation, invalid JSON/structures/paths and collision refusal, symlinks/modes and file races, dry-run/repeated installs, supported/default/explicit selection, custom shared config plus independent nested launch instructions, isolated runtime version/origin/code guard, <=200-word parser-checked prime, clean-wheel installed fixture/resources/guard checks. Native trust/timeouts/inheritance remain per-adapter verification. |
| FEATURE-004 R2/R3 and FEATURE-001 R6 timer | `unit/test_timers.py`, `unit/test_worker_session.py`, `integration/test_timer.py` | Cron/interval defaults and validation, first tick, monotonic phase and clock jumps, scheduled UTC/DST gaps and folds, full timezone-rule alias identity, bounded coalescing/latest pending tick, busy/unknown/offline/reconnect/uncertain/owner checks, actual foreground/background/dedup/stop/Ctrl+C and explicit logs with synthetic adapters. No native/inference claim. |
| FEATURE-006 R5 resources | `integration/test_interfaces.py`, per-adapter configuration tests and `scripts/verify_distribution.py` | Installed harness-local hooks/plugins/extensions, selective installation and packaged resource/notice checks. Native compatibility retains the per-adapter boundaries below. |
| FEATURE-011 R4/R6 layout/test foundation | `integration/test_interfaces.py`, `tests/conftest.py`, pyproject marker/coverage config | Explicit interfaces, isolated default tests, dev-only pytest/coverage/ruff and locked uv environment. Full requirement-to-test map grows with implemented tasks. |
| FEATURE-011 R1/R6 fake time/processes/corpus | `unit/test_foundation.py`, `unit/test_fixture_corpus.py` | Literal fake executables, clean homes, bounded forced worker cleanup, wall rollback versus monotonic time, immutable four-harness native corpus and explicit lifecycle/failure scenarios. Actual product parsing follows adapter tasks. |
| FEATURE-004 R1/R3 watcher and FEATURE-001 R6 defaults | `unit/test_watcher_batches.py`, `unit/test_watcher_options.py`, `unit/test_watcher_runtime.py`, `unit/test_watcher_command.py`, `integration/test_watcher.py` | Hidden/component globs, both move endpoints, exclusions, default/override timing, ordered bounded batches/rescan, native loss/root recreation, real foreground/background watchdog processes, own-log exclusion/notice and move, other logs, current enrollment, busy/unknown/offline/owner change and no retry after uncertain admission. Synthetic adapter only, no inference. |
| FEATURE-011 R7 provider | `unit/test_offline_provider.py` | Chat Completions, Responses and Anthropic Messages JSON/SSE, tools/results, terminal events, bounded/strict requests, query matching, errors/timeouts/malformed streams, local-only dummy keys and cleanup. No model inference. |
| FEATURE-011 R7 confinement | `unit/test_native_isolation.py`, `scripts/run_native.py --isolation-only` | Unit gate/audit tests plus host preflight: child loopback succeeds, IPv4/IPv6/DNS egress is denied; timeouts do not count as proof. Actual Linux namespace/strace gates remain runner verification work. |
| FEATURE-011 R7 pinned provisioning | `unit/test_provisioning.py`, `native/test_pinned_version.py`, `scripts/provision_native.py` | Exact Node hashes and npm integrity locks, no install scripts or inherited credentials, fail-closed native version gate. Provisioned client execution is opt-in and not a resume/delivery acceptance pass. |

Do not weaken coverage or skip a required test to hide a missing native client.
Both wheel and source distribution exclude repository-only `tests/` and
`scripts/`, including provider, fixtures, native locks and provisioning code.
The sdist retains product source/docs/build metadata, uv.lock and licenses.
This changes the initial TASK-002 sdist policy; its historical probe is preserved.

## Reusable support

`Workspace` creates independent HOME, native config, XDG state/cache/runtime,
temporary and work directories and a controlled executable PATH. `Processes`
owns private process groups, bounds shutdown, forces cleanup of remaining group
members, and closes pipes in fixture teardown. `FakeClock` separates monotonic
and UTC wall time. `FakeHarness` is shared by unit/integration tests; it never
starts a native process. `fixtures.materialize` verifies manifest hashes and
refuses overwrite. All recorded requests and fixture contents must be synthetic.

The provider adapts the reviewed MIT session-migrate implementation. The complete
notice is in `tests/support/LICENSE.session-migrate`. Supply `Step` values to
script text, tool call, error, timeout or malformed-event responses. Only exact
Chat/Responses/Messages paths (with optional `/v1`) are accepted; only the
Messages `beta=true` query is supported. Requests require JSON framing, a model,
valid conversation shape, finite JSON and bounded size/count/time. If credentials
are supplied, only the local dummy `local-dummy` is accepted. Call
`provider.assert_clean()` before accepting a native run. This is a tested wire
subset, not an implementation of every provider API feature.

## Explicit native entry point

Provision first on a **clean Linux ARM64 runner**, with network access for
dependency installation only. `unshare` (util-linux), user/PID/network namespace
support and `strace` are OS prerequisites; use hosted-runner provisioning in
TASK-018. No preinstalled harness, local model, account or key is required.

```sh
uv sync --locked --dev
uv run --locked python scripts/provision_native.py --destination /tmp/NEW_NATIVE_ROOT --client codex
```

Provisioning is data-only. Run the client checks below only inside the private
offline Docker environment prepared by the native workflow, with its provisioned
manifest and private paths; do not run them against host-installed clients.

```sh
uv run --locked --offline --no-sync python scripts/run_native.py --inside --manifest /opt/native/manifest.json --client codex --suite foundation
```

For single-client provisioning and foundation checks, choose `codex`, `claude`,
`opencode` or `pi`. On Linux ARM64, `provision_native.py --client all` provisions
all five clients, including Antigravity; its client checks use the acceptance
suite below, not the four-client foundation suite. Exact pins are Codex
0.165.0 (0.144.4 fixtures remain historical), Claude 2.1.295 (2.1.209 fixtures remain historical), OpenCode 2.0.23, Pi 0.80.6 and Antigravity1.5.20. Node 22.19.0 downloads
from nodejs.org with committed SHA-256 values. Per-client npm lockfiles pin
transitive public-registry integrity. `npm ci --ignore-scripts` installs only
under a new private destination; provisioning executes no harness. Existing
destinations are refused, including partial attempts. Native execution verifies
the lock/binary hashes and versions again under confinement.

Native Linux arm64 provisioning selects the four npm-locked clients, using the same
Node/client versions and a separately verified official Node archive. Claude uses
its already locked glibc optional package without postinstall scripts. OpenCode
selects its already locked glibc ARM executable directly. Pi selects its existing
Node entry through `.bin/pi`, with Node22.19.0 and dependency locks unchanged.
Antigravity uses its separately pinned official standalone artifact. Actual client
execution, including version checks, stays inside private offline Linux Docker.
Artifact selection does not establish native compatibility or adapter support.
OpenCode's opt-in adapter tests are in `tests/native/test_opencode.py`, reusing
the TASK-013 controllers for root/child lifecycle, idle/busy delivery and cleanup,
nested target/configuration/launch checks, and cold history import/recovery/Core
resume. They run the current Python environment's product, with the existing
fixed loopback provider and per-test private paths. Historical frozen probe
archives and passing reports are not their execution source.

Codex's reusable acceptance test is `tests/native/test_codex.py`, with the reviewed
controller, protocol and export helpers in `tests/native/codex/`. It runs the
current Python package; it does not execute an archived product, frozen wheel or
prior passing report. Installed-wheel provenance and configuration checks remain
separate distribution gates. The four-view oracle covers owned-run root discovery,
configuration preservation, idle wake/busy queue, uncertain admission, a nested
target with failed sync, same-SID resume/stale receipt refusal, and fresh native
import with context, prefix and normal finalization. Direct native hook limitations
remain documented in configuration.md.

Codex execution requires a private Linux ARM64 Docker container and refuses other
environments before native client lookup. Invoke the existing adapter suite inside
that container with `--suite adapter --client codex` and its provisioned manifest.
The current-environment suite retains PTY/controller/trace diagnostics but does not
install the probe-only Python exception observer or claim private exception capture.
Hosted Docker/architecture verification remains a separate release gate.

After provisioning, select the mapped adapter cases from `works/` under the same
confinement:

```sh
uv run --locked --offline --no-sync python scripts/run_native.py --inside --suite adapter --client opencode --manifest /opt/native/manifest.json
```

`--suite adapter` and `--suite acceptance` select each client's independent lifecycle
cases. The obsolete incoming-native-pair maps are replaced by one shared native
cycle and a separate twenty-route synthetic cohort in `tests/native/acceptance.json`.
The shared cycle is not launched once per client job. `check_native_acceptance.py`
checks these executable references and all five clients' lifecycle mappings.
Claude busy coverage proves deferred refusal, not queue admission; the shared
cycle verifies nested receiving/registration, not nested Channels delivery.
Hosted all-five provisioning and the shared cycle are verified by the required
CI and build-only release gates. A map reference alone is not execution evidence.
Adapter cases alone do not close
release acceptance. Shell discovery without the owned native
plugin channel stays unsupported. macOS native support remains unadvertised and
subject to its local verification gate.

Before any native client, the audit must capture a real synthetic grandchild
loopback connection; missing or empty capture refuses execution. The local amd64
emulation route failed this control and is not used for native verification.

The launcher constructs a fresh environment, then enters isolated user, PID
and network namespaces. It enables only loopback and tests actual child socket
calls **before** invoking any harness. A PID namespace also bounds detached
descendants: killing its init process removes the contained processes. Each
native client runs under `strace -f -v -s 0` for connect/sendto/sendmsg/sendmmsg. Full
sockaddr/message arrays remain decoded while payload strings are empty. This
keeps credentials out of trace files without hiding later batch destinations.
The mandatory positive precheck must capture traffic; a version-only command may
legitimately have no socket calls. Provider probes require actual loopback
traffic and provider evidence. Attempted external IPv4/IPv6/DNS destinations fail even when the kernel rejected them.
Unknown internet-address trace forms fail closed. Missing namespaces, audit
tools, manifests, binaries or tests are failures, never passed skips.

On macOS, `uv run --locked python scripts/run_native.py --isolation-only`
verifies the loopback-bind/outbound policy and child denial using sandbox-exec.
Audited native client execution is unavailable there and is explicitly refused;
no installed user client is used as a fallback. The macOS Node prerequisite can
be checked with `provision_native.py --destination NEW_PATH --node-only`.
Linux provisioning and audited execution still require real runner verification;
local macOS preflight success does not establish Linux or native adapter support.

Future adapter/integration tasks add native hook/ownership/delivery/resume and
all 12 cross-harness gates to this entry point. The current version check cannot
satisfy those release requirements. A fixed provider response alone does not
prove imported context, same-session append or safe lifecycle cleanup.

Claude's ordinary owned Core case is `tests/native/test_claude.py`, using the
current package and the finite controller/provider in `tests/native/claude/`.
The verified scope is Linux aarch64, Claude2.1.295 glibc and Node22.19.0, inside a
private unmounted Docker container with egress denial and positive syscall audit.
The case checks exact Unicode/multiline safe tmux submission, unsent/busy refusal,
history checkpoint, original timer cleanup, cold resume, clear identity refusal
and normal original-owner finalization. Exactly one user turn plus one title
auxiliary uses two fixed mock responses. Controller budget is85s plus at most5s
cleanup within90s; audit budget103s. Native messaging admission, busy queuing,
nested layout, fresh ownerless history import and migration routes remain outside
this case. The partial acceptance mapping intentionally leaves those gates open.

To run only this case in that already confined container after provisioning:

```sh
uv run --locked pytest -o addopts= -m native tests/native/test_claude.py --native-client claude --native-manifest /opt/native/manifest.json
```

The gate validates the current package, not a frozen product wheel or old report.
Installed-wheel origin/byte parity remain separate package checks. It retains
bounded test-only observations of actual foreground/geometry/frame stages; these
never alter native facts, public results or product functions. A passing ordinary
case does not resolve ownerless import inactivity or replace the other required
Claude and hosted acceptance cases.

Claude's imported-context case is
`tests/native/test_claude.py::test_imported_core_context`. Its file-only canonical
seed uses existing decoder/checkpoint APIs without claiming a native source
process. Public write_history creates a pending candidate; actual common recovery
and repeat sync admit/read back/reuse it. One imported TUI receives ordered prior
user/assistant context plus one new turn, preserves the native/canonical prefix,
finalizes normally and reuses the same candidate afterward. The fixed provider
allows one main request and at most one known title auxiliary. It runs the current
package, with the same private-container boundary and85+<=5TOTAL90/audit103 budgets;
installed-wheel provenance is separate. It does not load archived product bytes
or passing reports. No native API queue, all-route or hosted pass is implied.

The ordinary owned-supervisor fixture applies the existing guarded lifecycle
hook edit in a fresh private workspace and verifies that no MCP configuration
exists before or after. It keeps actual workspace consent, owner, empty composer,
tmux delivery, history and cleanup checks. This is private test preparation;
public configure still installs both hooks and Channels resources. The separate
Channels case exercises full public configuration, explicitly accepts THIS managed
server and verifies startup, delivery and busy handling. Unit tests retain full
configuration merge, conflict, idempotence and installed helper checks.

| Claude requirement | Executable checks | Verified boundary |
| --- | --- | --- |
| FEATURE-008 lifecycle; FEATURE-003 runtime | `unit/test_claude_supervisor.py`, `unit/test_claude_managed.py`, `native/test_claude.py::test_owned_core_ordinary` | Requested SID, exact process/profile, cold resume/clear refusal, original receipt and normal exit; unpaired callbacks have no cleanup authority |
| FEATURE-003 R3 delivery | `unit/test_claude_observation.py`, `unit/test_claude_composer.py`, `native/test_claude.py::test_owned_core_ordinary` | Exact idle120x40 input, Unicode/multiline paste plus separate Enter, unsent/busy refusal; no native queue claim |
| FEATURE-008 Channels; FEATURE-003 routing | `unit/test_claude_channel.py`, `unit/test_claude_configuration.py` | Portable MCP framing, parent/scope predicates, Core publication/routing and bounded IO. `native/test_claude.py::test_channels_existing_tui` runs the current package. TASK-027 r7 verifies ordinary exact delivery/UNCERTAIN5/busyDEFERRED3; no admission/queue claim |
| FEATURE-008 channel transcript; FEATURE-005 prefix safety | `unit/test_claude_channel_history.py`, `unit/test_claude_history.py` | Actual r8 graph fixture retains all22row edges, USER5/attachment6..9/assistant10 and original cursor rules. Known channel USER survives sync; other metadata/branches stay excluded and legacy v2 ordinary no-op/append retains v2; selected channel history conflicts before publication without rewrite |
| FEATURE-006 direct End; FEATURE-008 original owner | `unit/test_claude_channel_end.py`, `unit/test_claude_supervisor.py` | Fake Native OS boundary with real Core sync/disposable workers, captured environment, failed-sync stop, duplicate/delayed callbacks and same-SID newer owner protection. MCP publication can be gone. r8 verifies real automatic unsynced suffix/cursor and original timer stop after MCPdeath, before manualsync, within3s |
| FEATURE-005 R4/R5; FEATURE-008 history | `unit/test_claude_import_activity.py`, `integration/test_claude_materialization.py`, `native/test_claude.py::test_imported_core_context` | Sealed projection/known writers, common admission/recovery/reuse, actual receiving prior context/new turn/prefix and normal finalization |
| FEATURE-006 config | `unit/test_claude_configuration.py`, ordinary native case, clean installed-wheel check | Python-generated selective hooks, preserved unrelated entries, installed helper origin; native trust remains manual |
| FEATURE-011 platform | `unit/test_claude_support.py`, `unit/test_claude_native_gate.py` | Exact Linux aarch64/295 scope; all native gates refuse before lookup on other architectures |

The maintained Channels case is `tests/native/test_claude.py::test_channels_existing_tui`,
with `tests/native/claude/channel_*.py`. It uses the current Python package and
fresh workspace, never a frozen product/wheel or prior report as an execution
source. It combines accepted r7 idle/busy/no-extra-MAIN and r8 graph/finalization
oracles. One ordinary explicit-opt-in TUI, one held fixed MAIN/at most one known
TITLE, one never-firing1h timer/check1h, controller180s/audit200s. Native tests are
explicit opt-in and excluded from portable runs. This promoted composition was
source/portable checked; its actual evidence is the qualified r7/r8 executions,
not a new native run during promotion.

The case refuses outside private Linux ARM64 Docker before client lookup. The
private container must have canonical `api.anthropic.com` and
`platform.claude.com` mapped to127.0.0.1 (Docker `--add-host`), capability to bind
its loopback443 fixture, existing OpenSSL/tmux/strace, and the provisioned pin.
No host DNS/hosts/trust is edited. TLS verification uses an ephemeral normal CA;
normal startup/eligibility/policy responses are fixed locally. Synthetic audit
control and non-loopback confinement checks precede Native. Native read buffers,
argv/environment payloads and unrelated system/private text are not exported.

Inside that confined provisioned environment, from works/, invoke the individual
case through uv/pytest with `-o addopts= -m native --native-client claude
--native-manifest /path/manifest.json tests/native/test_claude.py::test_channels_existing_tui`.
The native map uses this case for required busy handling: confirmed busy returns
DEFERRED3 with no extra MAIN, per FEATURE-003 R2/FEATURE-008 R2. This proves safe
refusal, not queue admission. Nested receiving and registration map to the single
shared five-client cycle, dispatched only in the global run. This does not prove
nested Channels delivery. Executable references and actual hosted results remain
separate; hosted acceptance runs this case together with the other required cases.

Portable support tests cover strict HTTP/TLS request caps, normal consent,
renderer boundaries with fakes, automatic suffix/prefix/source and worker refusal.
The real tmux query-echo and separate-PTY observations are explicit opt-in checks
in `native/test_claude_channel_renderer.py`; default tests do not require tmux.
The portable checks verify echo flags and native input/cursor-reply routing;
they do not claim real terminal rendering. Actual graph and
content-free split-exit regressions live in `tests/fixtures/claude/` and
`unit/test_claude_channel_native_proof.py`. They inspect metadata with current
codec/parser, not an archived product. Original r8 driver/capsule FAILED remains
preserved: its parser missed Native's unfinished/resumed exit_group(0). Separately
reviewed raw actual state proves normal exit/automatic cleanup; the maintained
parent/hook parser requires matching PID/resume plus independent exit0 and handles
that form. The worker parser also accepts an exact-PID zero unfinished entry
followed by actual terminal exit0 in the required signal/hook/parent order;
a nonreturning worker exit does not require a literal resume row. Channels-only
strace `-q` preserves terminal status; payload suppression and destination audit
remain enabled. No exit0 is inferred from a dead process alone.
No Native rerun was used to repair an offline parser.

Explicit development-channel selection must be at the start of native options,
or after UUID `--session-id`, `--resume` or `-r`. Prompt text after `--`, option
values and other ambiguous prefixes do not establish enablement. Put the native
channel flag first; no new Core command option or automatic opt-in is introduced.


## Pi adapter acceptance

`tests/native/test_pi.py` and `tests/native/pi/` promote the accepted TASK-014
oracles to the current Python package. They do not execute a frozen product,
old wheel or passing report. Runtime path and all91Python/TypeScript resources
are checked again in the controller. Installed-wheel/sdist parity is a separate
distribution gate. The suite refuses non-Linux/aarch64/private-Docker environments
before native client lookup, then uses the existing provisioning and syscall
audit foundation, private profiles and dummy local credentials.

Invoke `scripts/run_native.py --manifest /path/manifest.json --client pi --suite adapter`
through uv inside the private provisioned Linux ARM container. Native tests remain
explicit opt-in and are excluded from portable runs. This one composition uses
two sequential interactive TUIs, exactly three fixed MAIN responses, zero AUX
requests and one3600s timer. It covers selective configuration, actual owner/check,
wrong-owner refusal, idle/busy uncertain delivery, same-SID reload/timer preservation,
normal shutdown, missing-source restore/reuse, nested explicit loading and Core
B resume with ordered prior context, exact canonical suffix/source/no-op/finalizer.
PTY input waits for new actual echo; unknown input gets no Enter/retyping. Owned
work/cleanup/audit budgets are125/15/150s; partial reports, TTY, native/canonical
files and provider/audit diagnostics are retained on failure.

The current-runtime port was source/fake and collection checked without repeating
accepted native/model runs solely for promotion. Original qualified evidence is
tracked at [TASK-014](../../probes/TASK-014/final-acceptance-map.md), including the
failed partial attempts and subsequent accepted reconciliation. Its version/OS
boundaries remain explicit. Pi adapter case registration does not register
cross-harness routes or replace the required hosted release gates.

## Antigravity adapter acceptance

`tests/native/test_antigravity.py` and `tests/native/antigravity/` use the current
installed wheel and the pinned Linux ARM64 Antigravity CLI1.5.20 direct artifact.
The data-only provisioner validates the existing official archive and binary;
it does not use npm or execute a host client. `provision_native.py --client all`
combines the four existing npm locks and this artifact on Linux ARM64, including
the existing Claude ELF and Pi addon integrity metadata. `--native-client antigravity`
selects its two maintained cases. See the
[test instructions](../tests/native/antigravity/README.md) for explicit invocation.

The shared finite fixture budget is45s per planned actor plus DEFAULTS.timeout
(currently15s) per fixed MAIN exchange: delivery120s/checkpoint150s/full180s,
with capsule finalization15s (135/165/195s). The two-case Antigravity acceptance
runner and its existing `adapter` alias allow135+165+15=315s; other clients and
foundation/cycle retain120s. Positive controller messages/history reads use default15s
and CLI wrappers allow20s including startup/finish grace. The first-response hold
uses the remaining controller deadline. This changes test allocation on both OSes,
not product defaults, deliberate negative/polling timeouts, configured3s hooks,
request quotas or functional assertions. All prior accepted and failed records
retain their original timing qualifications. See the linked test instructions;
macOS native parity still requires complete actual acceptance.


Run only in a private provisioned Linux ARM64 Docker environment with network
`none`, fresh state, loopback fixed responses and the existing syscall audit.
The finite composition uses two sequential ordinary-terminal TUIs, four fixed Main
responses and at most two exact title requests. A tmux cat pane renders output;
the Native processes run separately without TMUX environment or pane authority.
Normal Native PID/birth/executable/cwd, configured target and captured HOME are
verified independently of later public callers.

The final changed-boundary scenario covers disabled-history preservation, nested
automatic completed-turn checkpoint before manual sync, then the same existing-session prerequisite and automatic checkpoint in a fresh
regular launch, repeated no-op and normal exits. Accepted import/summary and sender/trigger behavior
remain separate unchanged components.
Checkpoint reply evidence comes from coherent same-session Native assistant history. UI
predicates apply only to consent, literal seed input and normal quit confirmation.
Checkpoint phase completion uses actual Stop and a newer verified idle publication;
model request counts do not imply a fixed number of stored Native events.
The test observer reads facts only and cannot invoke checkpoint or repair history.
Accepted sender/busy/watcher/timer components and retained full composition source
remain separate; their six-Main replay is not a prerequisite of this checkpoint proof.

The minimal case passed automatic checkpoint before manual sync, repeat no-op and
actual normal Native exits in both directories, independently accepted as a bounded
positive. An earlier registered session missed its checkpoint despite a later idle
publication; the cause remains unresolved. Diagnostic-only changes do not establish
a timing fix. The first natural turn establishes registration and does not prove
inference-free fresh ID discovery or automatic capture before the first receipt.
Earlier failed/partial records and qualifications remain in TASK-026. No hosted,
other-platform, arbitrary-layout, automatic-compaction identity or cross-route
claim follows. TASK-015 and TASK-018 remain separate gates.


The pinned Antigravity delivery/trigger mode can display completed responses
that do not appear in its persisted SQLite history, including after normal
exit. The gate proves delivery with the exact displayed response, a new verified
fully-idle Stop and current owner/SID, then checks worker cleanup and normal
exit. Final export compares all readable persisted Native events with Core,
including the original prefix, ordering, provenance, unique identities and
reported Native codec losses. It records how many controlled displayed trigger
events are absent from Native persistence in the content-free observation
summary. Git Harness neither reconstructs those events from the screen nor
claims lossless export of every displayed turn.

## Cross-harness integration

The approved verification strategy has three parts: twenty synthetic actual-Core/
owning-codec directions; accepted native import/export, prior-context/new-turn
and suffix proofs for each adapter at its current pin/mode; and one actual-Core
five-switch native cycle Codex -> Claude -> OpenCode -> Pi -> Antigravity -> Codex.
These are not twenty native pair passes. Reuse valid independently accepted
per-adapter evidence. Add a targeted pair only for a concrete unresolved issue.

`tests/integration/test_cross_harness_routes.py` runs all twenty directions in
default pytest. Real Core synchronization and independently parsed destination
formats preserve rich events, repeated Unicode, linked tools, supported images,
compatible summary, provenance, IDs and explicit losses. External native process/
API boundaries are modeled. Two repeated all-five codec cycles and independent
nested foreground/background targets test prefix/candidate reuse and cleanup.
Existing history fault/recovery and extension tests remain required.

`tests/native/test_cross_harness_cycle.py::test_one_core_cycle_loads_context_and_appends_at_each_switch`
is the shared native cycle, using current installed product bytes and all five
clients. It creates private nested profiles, launches actual public Core run/sync
paths in ordinary PTYs, validates exact ordered receiving context and completed
new Native replies, owning readback/canonical suffix, original prefix/event IDs,
repeat sync no-op, normal exits and original owner cleanup. Startup wrappers and
known title requests never substitute for a Main turn or history proof.

Exact verified Linux ARM64 pins are Codex0.165.0, Claude2.1.295, OpenCode2.0.23,
Pi0.80.6 and Antigravity1.5.20. Provisioning is separate from execution. Native
execution requires private network-none Docker, controlled HOME/cwd/credentials,
fixed loopback responses, finite request/time bounds, verified non-loopback denial
including descendants, syscall audit and actual container removal. Never launch
Codex or Claude on the host. Other native platforms remain unclaimed; hosted
acceptance uses the isolated Linux ARM64 execution below.
Missing prerequisites or required skips fail; diagnostics are separate opt-in
nodes and never an implicit extra replay. No paid inference is used.

Local TASK-015 evidence combines the independently accepted r8 five-switch
context/newturn/suffix/prefix/no-op proof with separately verified final Codex
normal close after correction of a known wrapped-title fixture guard. The r8
whole-run failure remains preserved; the targeted close is not relabelled as a
full rerun. See [acceptance trace](../../probes/TASK-015/acceptance-map.md) and
[qualified native evidence](../../probes/TASK-015/codex-close-diagnostic.md).
Queue admission, clean/nested native layouts, lifecycle, fault/event/loss coverage
and hosted release requirements remain independent. Claude busy deferral is not
queue admission. Hosted CI and build-only release acceptance are verified
separately. Publication remains an owner action.

### Hosted execution selection

The reusable native acceptance workflow builds the current installed wheel and
combined manifest on standard public ubuntu-24.04-arm. Six sequential private
offline Docker containers run codex, claude, opencode, pi, antigravity and finally
the one shared cycle. Each adapter node is deduplicated within its selection;
the shared cycle is excluded from per-client dispatch. The synthetic20route
cohort remains in portable pytest. Existing controller/model/budget/ownership/
audit assertions remain unchanged. Claude busy coverage means DEFERRED refusal;
shared nested coverage means receiving/registration, not nested Channels delivery.
Antigravity delivery uses the independently assessed oneTUI/fiveMain/twoAux prefix;
its separate fourMain checkpoint case remains required. No sixMain replay.

All native execution, including client versions, stays inside Docker. Networknone,
loopback DNS, private canonical Claude hosts, audited descendants, no mounts,
finite CPU/memory/PID limits, inner exit checking and export/removal/absence checks
apply. Only content-free summary JSON is uploaded; private Native state and raw
transcripts stay in disposable containers. CI owns Native execution on PRs; Release
PR runs portable build/install checks and skips its duplicate Native gate and
release-artifact build. Manual build-only and tag Release execute all gates and
produce exact tested artifacts; manual runs never publish. Required jobs report
their actual test counts and fail on missing prerequisites, required skips or
failed assertions. Each release must pass the gates for its exact commit.
