# Portable verification

Hosted portable checks run Python 3.11/3.12/3.13 on `ubuntu-latest` and Python 3.12
on the standard `macos-15` ARM64 runner. Native compatibility requires the
separate real-client scenarios; the portable matrix alone does not establish it.

Run from `works/`:

```sh
uv sync --locked --dev
uv run --locked pytest -o faulthandler_timeout=120
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv build
uv run --locked --no-sync python scripts/verify_distribution.py --prepare-cache
uv run --locked --offline --no-sync python scripts/verify_distribution.py
```

The default pytest selection runs `unit` and synthetic `integration` tests and
excludes the explicit `native` marker. The version foundation checks executable version/integrity. Separate adapter and
shared integration cases check compatibility within their verified boundaries. Missing
native prerequisites fail instead of skipping. Both runtime and collection
skips fail the session; deliberate deselection of native tests in the default
suite is not a skip. No synthetic test result certifies native compatibility.

Ordinary-Python tests of actual Darwin kernel primitives carry `darwin_kernel`. They run on Darwin and are explicitly deselected
elsewhere. Simulated platform/metadata checks and common functional tests remain
on both OSes. This does not exempt any executed or collected skip from the
existing failed-session policy, including required Native cases.

Every portable test runs in a temporary working directory with a newly built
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
| FEATURE-001 R2/R5 command modules/dispatch | `unit/test_cli.py`, `integration/test_interfaces.py` | Operational help/parser/explicit-unsupported paths and the MCP entry, fake command without dispatcher edits. |
| FEATURE-001 R3 / FEATURE-003 short submission results | `unit/test_human_results.py`, `unit/test_native_message_output_oracles.py`, `integration/test_message.py`, `integration/test_timer.py`, `integration/test_watcher.py`, `unit/test_mcp_facade.py` | Completed submission0 versus unknown5 without receipt/model-completion claims, one attempt, brief typed human errors, actual initialized worker records/names/IDs/counts, quiet/verbose and stable machine fields. Native output remains unfiltered; no Native freshness execution is implied. |
| FEATURE-001 R3 errors | `unit/test_cli.py::test_common_error_mapping`, `unit/test_values.py::test_delivery_results_preserve_uncertain_and_deferred_outcomes` | Exit codes and stderr mapping; real transport policy follows TASK-004. |
| FEATURE-001 R6 defaults | `unit/test_cli.py`, `unit/test_values.py` | Every current parser default, explicit overrides, required/conflicting options, durations, cron/zone validation, help, environment snapshots/empty/invalid values and fixed policy values. Automatic discovery remains absent until verified. |
| FEATURE-003 R1 adapter extension | `integration/test_interfaces.py` | Complete typed fake harness flow, native unsupported results and parser options from an adapter. No concrete native imports in core. |
| FEATURE-003 R6; FEATURE-011 R7 interactive diagnostics | `unit/test_diagnostics.py`, `integration/test_interactive_diagnostics.py`, `integration/test_run_command.py`, `unit/test_claude_launch.py` | Resolved default/custom/explicit target file, append/private/readable diagnostics, Core plus exec-helper Python boundaries with original direct/child PTY fd2, ordinary CLI stderr, best-effort open/write/flush failures preserving launch, status, cleanup and guarded invocation. No native client or inference. |
| FEATURE-005 R1–R4/R7 storage | `unit/test_history_codec.py`, `unit/test_history_store.py`, `unit/test_history_rotation.py`, `integration/test_history_recovery.py`; `integration/test_interfaces.py` | Strict versioned codecs, repeated identities, complete source-qualified tools/images/compaction, private-content allowlists, disabled/read-only status, exact native cursors/import projections and loss accounting; default/override/invalid size, UTC/numeric/oversized/rollback rotation; journal/data/index/import interruption, unknown tails and malformed indexes, shared cross-process lease. Owning native formats, twenty synthetic routes and the composed native cycle are traced below. |
| FEATURE-005 R1/R4/R7; FEATURE-008 R2 Inbox history | `unit/test_claude_inbox_history.py`, `unit/test_claude_channel_history.py`, `unit/test_claude_history.py`, `unit/test_claude_storage.py`, `unit/test_history_store.py` | Strict persisted peer USER text/provenance, full/suffix/repeat and branch/pending guards; validated v3 unread-Inbox transition, consumed-omission refusal, unchanged imported cursor/projection through reload/repeat, default foreign-format refusal and context/selection zero-publication controls. Retained private43 source replay proves the mapping omission/correction only; actual Native receiving/persistence/resume/busy/bothOS remain TASK-108. |
| FEATURE-002 R4; FEATURE-006 R1/R6 selected run setup | `integration/test_run_setup.py`, `integration/test_config_command.py`, `integration/test_run_command.py`, owning-adapter configuration suites | Seven retained auto-config scenarios: fresh/saved/no-op/explicit switch/missing selection/invalid settings/external canonical target; same selective config operation; required setup stdout vs quiet/dry-run and suppressed warnings; read-only print; existing interactive diagnostics; installed module, standalone and Git external entry points outside repositories. No native trust grant or Native client invocation. |
| FEATURE-005 R1/R4/R5/R6; FEATURE-006 R3 lazy checkpoints | `unit/test_lazy_checkpoint.py`, `unit/test_pi_storage.py`, `unit/test_pi_managed.py`, `unit/test_claude_import_activity.py`, `unit/test_claude_supervisor.py`, `unit/test_pi_registration.py`, `unit/test_opencode_registration.py`, `integration/test_cross_harness_routes.py`, `integration/test_run_command.py` | Positively ended linear/imported suffix once, prefix/projection/cursor/loss retention and branch/unknown refusal; stop-only native shutdown; captured post-exit checkpoint and cleanup; verified zero-turn absence versus known lost history; local Git remote/clone with new roots/HOME/model and exactly one receiving suffix. Synthetic process/codec/Core proof; changed actual Native claims remain gated. |
| FEATURE-002 R6; FEATURE-005 R2/R4/R5/R6/R7 portable Git continuation (CHANGE-015) | `unit/test_history_store.py`, `integration/test_history_recovery.py`, `integration/test_synchronization.py`, `integration/test_run_command.py`, `unit/test_launch.py`, `unit/test_history_origins.py`, `unit/test_current_native_session.py`, `unit/test_native_contexts.py`, `integration/test_launch_handoff.py`, `integration/test_cross_harness_routes.py` | Shared index2/local checkpoint1 with retained older refs; legacy reading and metadata-only normal conversion; paired crash/recovery before publication; exact-prefix pull with independent metadata generations; local-only pin races/orphan state; same/different receiving selection with/without copied descriptor, unchanged reuse/new provenance, preview immutability, active/unknown local writer and known/unknown import refusal/recovery. Python fake foreground run/process publication is ordinary evidence, not actual Native handoff. |
| FEATURE-005 R4/R5/R7 sync | `integration/test_synchronization.py`, `integration/test_sync_command.py`, `unit/test_history_preview.py`, `unit/test_import_candidate.py` | Shared checkpoint/materialization, repeated-text and prefix identity, source/target loss accounting, missing histories, divergence, corrupt/failed readback, known/unknown import recovery, hook ownership and memory-only dry-run. |
| FEATURE-002 R4 launch | `integration/test_run_command.py`, `integration/test_launch_handoff.py`, `unit/test_launch.py`, `unit/test_identity_environment.py` | Real owned Python foreground children, new/same/cross-harness resume through synthetic adapters, read-only print, one current-Native advisory, init registration without deadlock, exact captured descendant and target CAS, stale/PID-reuse rejection, inherited cwd/config and stripped identity, native exit/signal status and missing-init warning without child lifetime bound. No real harness or inference. |
| FEATURE-006 R1/R2/R4-R6 config/prime | `unit/test_configuration.py`, `unit/test_invocation.py`, `integration/test_config_command.py`, `integration/test_prime.py` | Managed text/ignore blocks, literal custom names, default history ignores and explicit Git inclusion, selective owned-hook/resource upgrade with unrelated matcher/order preservation, invalid JSON/structures/paths and collision refusal, symlinks/modes and file races, dry-run/repeated installs, supported/default/explicit selection, custom shared config plus independent nested launch instructions, isolated runtime version/origin/code guard, <=200-word parser-checked prime, clean-wheel installed fixture/resources/guard checks. Native trust/timeouts/inheritance remain per-adapter verification. |
| FEATURE-004 R2/R3 and FEATURE-001 R6 timer | `unit/test_timers.py`, `unit/test_worker_session.py`, `integration/test_timer.py` | Cron/interval defaults and validation, first tick, monotonic phase and clock jumps, scheduled UTC/DST gaps and folds, full timezone-rule alias identity, bounded coalescing/latest pending tick, busy/unknown/offline/reconnect/uncertain/owner checks, actual foreground/background/dedup/stop/Ctrl+C and explicit logs with synthetic adapters. No native/inference claim. |
| FEATURE-006 R5 resources | `integration/test_interfaces.py`, per-adapter configuration tests and `scripts/verify_distribution.py` | Installed harness-local hooks/plugins/extensions, selective installation and packaged resource/notice checks. Native compatibility retains the per-adapter boundaries below. |
| FEATURE-011 R4/R6 layout/test foundation | `integration/test_interfaces.py`, `tests/conftest.py`, pyproject marker/coverage config | Explicit interfaces, isolated default tests, dev-only pytest/coverage/ruff and locked uv environment. Full requirement-to-test map grows with implemented tasks. |
| FEATURE-011 R1/R6 fake time/processes/corpus | `unit/test_foundation.py`, `unit/test_fixture_corpus.py` | Literal fake executables, clean homes, bounded forced worker cleanup, wall rollback versus monotonic time, immutable four-harness native corpus and explicit lifecycle/failure scenarios. Actual product parsing follows adapter tasks. |
| FEATURE-004 R1/R3 watcher and FEATURE-001 R6 defaults | `unit/test_watcher_batches.py`, `unit/test_watcher_options.py`, `unit/test_watcher_runtime.py`, `unit/test_watcher_command.py`, `integration/test_watcher.py` | Hidden/component globs, both move endpoints, exclusions, default/override timing, ordered bounded batches/rescan, native loss/root recreation, real foreground/background watchdog processes, own-log exclusion/notice and move, other logs, current enrollment, busy/unknown/offline/owner change and no retry after uncertain admission. Synthetic adapter only, no inference. |
| FEATURE-011 R7 provider | `unit/test_offline_provider.py` | Chat Completions, Responses and Anthropic Messages JSON/SSE, tools/results, terminal events, bounded/strict requests, query matching, errors/timeouts/malformed streams, local-only dummy keys and cleanup. No model inference. |
| FEATURE-011 R7 confinement | `unit/test_native_isolation.py`, `scripts/run_native.py --isolation-only` | Unit gate/audit tests plus host preflight: child loopback succeeds, IPv4/IPv6/DNS egress is denied; timeouts do not count as proof. Linux namespace and inherited macOS sandbox controls are verified separately by their real-client hosted gates. |
| FEATURE-011 R7 latest provisioning | `unit/test_provisioning.py`, `native/test_pinned_version.py`, `scripts/provision_native.py` | Exact Node hashes and npm integrity locks, no install scripts or inherited credentials, fail-closed native version gate. Provisioned client execution is opt-in and not a resume/delivery acceptance pass. |

Do not weaken coverage or skip a required test to hide a missing native client.

The shared native cycle includes a Git boundary before receiving context, a new
turn and re-export. It uses independent roots rather than an all-pairs Native
matrix. The existing `tests/native/acceptance.json` selection and source-reference
checks remain authoritative; each result identifies its fixture, runtime and
installed payload. Historical archives and cancelled runs do not qualify a new
source revision. See [portable handoff evidence](history.md#git-handoff).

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
support is an OS prerequisite. Linux Channels lifecycle evidence also needs
`strace`. Use hosted-runner provisioning in TASK-018. No preinstalled harness,
local model, account or key is required.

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
suite below, not the four-client foundation suite. Every provisioning resolves the
latest official client release without an older-release fallback. Node 22.19.0
remains a checked prerequisite from nodejs.org; its archive hashes and unrelated
uv/dependency/action integrity are retained.

Each npm client gets a new private package manifest and integrity lock for that
resolution; npm ci runs without lifecycle scripts or inherited credentials.
Codex, Claude and OpenCode select the current platform's actual native optional
package. Pi resolves its installed .bin/pi entry without a fixed distribution
layout. Antigravity resolves the official latest release's platform archive and
published digest. The manifest records actual versions, platforms, artifact URLs
and install-lock/archive/executable digests. Integrity and actual version output
are checked again under confinement. Existing and partial destinations refuse.
Acquisition failures or incompatible latest contracts fail; they do not select an
old build. GitHub release metadata can use the existing CI read token only
during data-only preparation: Linux supplies an ephemeral BuildKit secret and
macOS scopes the token to its preparation step. Native execution receives no job
token; manifests/reports retain only public source URLs and artifact facts. Data-only acquisition does not establish native compatibility.

OpenCode's opt-in adapter tests are in `tests/native/test_opencode.py`, reusing
the TASK-013 controllers for root/child lifecycle, idle/busy delivery and cleanup,
nested target/configuration/launch checks, and cold history import/recovery/Core
resume. They run the current Python environment's product, with the existing
fixed loopback provider and per-test private paths. Historical frozen probe
archives and passing reports are not their execution source. One existing managed-launch
subcase holds work in two fixture SIDs on the same backend. Normal Core view
exit must leave both executions and the shared backend alive, before explicit
fixture-only interruption/cleanup. Owning Python/API detach controls do not
qualify that changed Native path; its actual execution remains TASK-108. No new job or pair is added.

Codex's reusable acceptance test is `tests/native/test_codex.py`, with the reviewed
controller, protocol and export helpers in `tests/native/codex/`. It runs the
current Python package; it does not execute an archived product, frozen wheel or
prior passing report. Installed-wheel provenance and configuration checks remain
separate distribution gates. The five-view oracle covers explicit fresh-root creation,
configuration preservation, idle wake/busy queue, uncertain admission, a nested
target with failed sync, same-SID resume/stale finalizer refusal, and fresh native
import with context, prefix and normal finalization. Direct native hook limitations
remain documented in configuration.md. TASK-105 source alignment observes the
actual remote frontend independently of its Native-owned backend and requires
that backend/socket and another Native API connection to survive view exit.
Parent-restored workers must close while the backend remains alive. An external
CLI timer is not borrowed by the parent; a surviving timer receives exact fixture
cleanup. Otherwise its exact closed record and current Native result are recorded
without inferring why it ended. Only
fixture-created private daemon processes are cleaned after all views.
Complete empty same-SID resume and genuine
fresh replacement remain distinct. Changed Native execution is TASK-108-held.

Codex execution requires private Linux ARM64 Docker or the disposable hosted
macOS ARM64 environment described below. Other native test environments refuse
before client lookup. Invoke the existing adapter suite under that confinement
with `--suite adapter --client codex` and its provisioned manifest.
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
plugin channel stays unsupported. macOS evidence is limited to the configured
current hosted macOS modes below; no owner-installed local client is used.

Before any native client, the shared runner verifies inherited confinement in an
ordinary Python child: loopback connects, and external IPv4/IPv6/DNS calls fail
with an actual denial or unreachable errno. A timeout is not denial evidence.
Missing confinement, manifests, binaries or tests fail rather than skip.

Linux uses fresh user, PID and network namespaces with only loopback enabled,
or the approved network-none Docker boundary. The PID namespace bounds detached
descendants. Hosted macOS uses inherited `sandbox-exec` confinement. Both paths
use the same owned process capture and cleanup; fixed mock requests establish
actual loopback traffic and preserve the adapter's request/admission oracles.
No custom syscall-address parser or tracer is required as network proof.
Linux Channels retains a scoped trace for its original hook/worker exit ordering
oracle; that lifecycle observation is separate from the network boundary.
Local owner clients, including version/help, remain excluded. Local preflight
alone proves no native support.

Adapter/integration cases check native hook ownership, delivery and resume.
Version checks alone cannot satisfy those release requirements. A fixed provider response alone does not
prove imported context, same-session append or safe lifecycle cleanup.

Claude's ordinary owned Core case is `tests/native/test_claude.py`, using the
current package and the finite controller/provider in `tests/native/claude/`.
The existing Claude verification uses a checked Node prerequisite on Linux ARM64 in
private unmounted Docker, and on disposable hosted macOS ARM64 with its native
artifact and inherited sandbox. The respective egress/ownership controls apply.
The current ordinary case uses native Inbox submissions with telemetry and
nonessential traffic disabled, no Channels/development flag. It retains exact
fresh/resume receiving context, fixed replies, canonical prefix/provenance,
original timer cleanup, clear recipient refusal and normal Core exits. Exactly
one fresh and one resumed main turn are required; each may have one unique known
title auxiliary (two to four requests total). Native queue/policy behavior is
separate from completed CLI submission. Imported context, direct existing-TUI
Inbox and the shared nested cycle remain separate required cases.

The direct existing-TUI node retains its historical collection name
`test_channels_existing_tui`, but now uses `inbox_controller.py` and the common
fixed-gateway capsule. It checks one actual Inbox consumer with flags off, held
busy-state observation and an actual second Inbox submission, literal receiving context and reply,
normal Native0, then **explicit** post-exit sync/repeat and exact timer cleanup.
Direct callbacks do not claim automatic bulk history or borrowed worker cleanup.
While the first main reply is held, the direct case observes BUSY and submits
exactly one distinct follow-up. Its completed CLI submission and exact second
receiving context/reply are separate assertions; after Native0 explicit sync must
contain all four exact events. Two main classes plus at most one unique known
title for each have the same finite total quota4 used by the ordinary case.
Unknown shapes, refusal/drop/no receiving or missing history fail rather than
claiming a universal Native queue/policy guarantee. The managed ordinary busy
probe retains a separate foreign-recipient zero-write negative.
Managed periodic/final history and parent-created worker cleanup are checked in
the ordinary/other existing managed cases. The exact TASK102 Native peer-envelope
digests are a finite TEST oracle; provider exposure does not prove transcript
representation. A differing selected persisted USER fails with private selected
source retention; no runtime peer-text normalization is performed.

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
package with the same private-container boundary; installed-wheel provenance
is separate. The whole-case watchdog below does not replace functional oracles. It does not load archived product bytes
or passing reports. No native API queue, all-route or hosted pass is implied.

The disposable ordinary/Channels fixtures use named project MCP approval for
`git-harness` and disable unrelated/general-tool servers. Imported context keeps
Channels disabled. These test-only settings do not grant user approvals or change
public configure. The Channels case retains folder trust, explicit development
opt-in/warning confirmation, real transport, delivery, busy, history and worker/exit
oracles. Reports disclose no actual MCP consent-menu coverage; manual-menu logic
and its negative/slow/stuck controls remain independently unit tested.

| Claude requirement | Executable checks | Verified boundary |
| --- | --- | --- |
| FEATURE-008 lifecycle; FEATURE-003 runtime | `unit/test_claude_supervisor.py`, `unit/test_claude_managed.py`, `native/test_claude.py::test_owned_core_ordinary` | Requested SID, exact process/profile, cold resume/clear refusal, original receipt and normal exit; unpaired callbacks have no cleanup authority |
| FEATURE-005 R4/R5 parent and cold catch-up | `unit/test_launch_periodic.py`, `unit/test_launch.py`, `unit/test_pi_storage.py`, `unit/test_pi_managed.py`, `unit/test_antigravity_checkpoint.py`, `integration/test_run_command.py`, `integration/test_cross_harness_routes.py` | Serial wait5/checkpoint without overlap/backlog, actual owning Claude/AG dispatch, selection/takeover guards, transient recovery, zero-turn checks, explicit saved-history choice outside locks, real killed Python parent with surviving child and startup catch-up, unchanged NEW-F Pi suffix/import/cursor/projection/idempotence. Existing storage crash/import tests retain atomic recovery. Controlled source proofs do not establish actual Native restart/bothOS; TASK-108 holds those gates. |
| FEATURE-003 R3 delivery | `unit/test_claude_inbox.py`, `unit/test_claude_inbox_binding.py`, `unit/test_claude_managed.py`, `integration/test_message.py` | Native session/socket association, one exact submission, no terminal capture/paste/Enter or retry after a partial write; no extra acknowledgement or model-completion claim. Actual Native receiving/reply/persistence and bothOS qualification remain TASK-108. |
| FEATURE-008 native Inbox; FEATURE-003 routing | `unit/test_claude_inbox.py`, `unit/test_claude_inbox_binding.py`, `unit/test_claude_configuration.py` | NDJSON framing, completed submission0 versus unavailable/partial-unknown5, same-child endpoint/context publication with an intervening checkpoint, foreign-source refusal and exact owned legacy Channels cleanup preserving general MCP. Pure socket/configuration controls do not establish Native policy acceptance, reply or persisted format; TASK-108 holds actual fresh/resume/clear and bothOS verification. Archived Channels reports retain their historical scope. |
| FEATURE-008 channel transcript; FEATURE-005 prefix safety | `unit/test_claude_channel_history.py`, `unit/test_claude_history.py` | Actual r8 graph fixture retains all22row edges, USER5/attachment6..9/assistant10 and original cursor rules. Known channel USER survives sync; other metadata/branches stay excluded and legacy v2 ordinary no-op/append retains v2; selected channel history conflicts before publication without rewrite |
| FEATURE-006 direct End; FEATURE-008 original source and resources | `unit/test_claude_start_hook.py`, `unit/test_claude_supervisor.py`, `unit/test_lazy_checkpoint.py`, `integration/test_worker_lifecycle.py` | SID-only End/reload/A-B-A callbacks cannot borrow today's Native selection or worker handles. Managed parents retain their actual original Native source and exact created resources; normal child exit precedes guarded original-source checkpoint and cleanup. Different-frontend selection and concurrent publication refuse old writes. Owned Python/socket/worker controls establish these boundaries; changed actual Native receiving, persistence, clear and bothOS qualification remain TASK-108. Historical Channels End-pair evidence remains at the v1.0.9 source. |
| FEATURE-005 R4/R5; FEATURE-008 history | `unit/test_claude_import_activity.py`, `integration/test_claude_materialization.py`, `native/test_claude.py::test_imported_core_context` | Sealed projection/known writers, common admission/recovery/reuse, actual receiving prior context/new turn/prefix and normal finalization |
| FEATURE-006 config | `unit/test_claude_configuration.py`, ordinary native case, clean installed-wheel check | Python-generated selective hooks, preserved unrelated entries, installed helper origin; native trust remains manual |
| FEATURE-011 platform | `unit/test_claude_support.py`, `unit/test_claude_native_gate.py` | Configured Linux/macOS interfaces; existing CI CPU selection; unsupported native test environments refuse before lookup |

## Historical Channels evidence through 1.0.9

The former Channels case was `tests/native/test_claude.py::test_channels_existing_tui`,
with `tests/native/claude/channel_*.py`. Its retained historical controls used the then-current Python package and
fresh workspace, never a frozen product/wheel or prior report as an execution
source. It combines accepted r7 idle/busy/no-extra-MAIN and r8 graph/finalization
oracles. One ordinary explicit-opt-in TUI, one held fixed MAIN/at most one known
TITLE and one never-firing one-hour timer. Native tests are
explicit opt-in and excluded from portable runs. This promoted composition was
source/portable checked during promotion; later combined Native qualification
is recorded separately below. Historical r7/r8 results retain their own scope.

The case permits private Linux ARM64 Docker or disposable hosted macOS ARM64
under the respective confinement before client lookup. The
private container must have canonical `api.anthropic.com` and
`platform.claude.com` mapped to127.0.0.1 (Docker `--add-host`), capability to bind
its loopback443 fixture, existing OpenSSL/tmux/strace, and the resolved manifest.
No host DNS/hosts/trust is edited. TLS verification uses an ephemeral normal CA;
normal startup/eligibility/policy responses are fixed locally. Synthetic audit
control and non-loopback confinement checks precede Native. Native read buffers,
argv/environment payloads and unrelated system/private text are not exported.

Inside that confined provisioned environment, from works/, invoke the individual
case through uv/pytest with `-o addopts= -m native --native-client claude
--native-manifest /path/manifest.json tests/native/test_claude.py::test_channels_existing_tui`.
The historical native map used this case for busy handling: confirmed busy returned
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

Archived TASK-069 evidence ([v1.0.9 source](https://github.com/neprel/git-harness/tree/v1.0.9))
covered the former Channels stdio standby, empty
standard discovery, ping and EOF. That bridge and its dedicated tests were
removed by TASK-103; current Inbox controls are mapped above.
`unit/test_claude_start_hook.py` uses an owned Python process and native-shaped
PID metadata, not a native client. Actual native startup publication, UI and
callback ordering remain TASK-068/070 acceptance gates. Raw delayed SID-only End
after same-PID A→B→A cannot identify its original label. Existing source locators
showing another label cause direct End to refuse, including after reload;
disposable successor workers remain running. Captured receipts retain
post-capture successor protection, without a new event-token mechanism.

Explicit selection can follow UUID `--session-id`, `--resume` or `-r`, and known
leading `--model VALUE` or `--model=VALUE`. Values, prompt text, `--`, missing
values and unsupported prefixes do not establish selection. Put the native
channel flag first in setup examples; no automatic opt-in is introduced.
`unit/test_field_warnings.py` verifies per-command/helper lifetime, independent
harness/operation/field keys, existing-thread propagation, quiet read-only paths
and reset after errors. Essential field validation remains an error.


## Pi adapter acceptance

The current source oracle expects accepted0/`Message sent.` for a completed
supported SDK follow-up, preserving separate receiving/history/normal-exit gates.
It does not require an extra acknowledgement. Prior installed uncertain-only
observations remain historical; current actual Native/bothOS qualification stays
with TASK-108, not these portable presentation checks.

`tests/native/test_pi.py` and `tests/native/pi/` promote the accepted TASK-014
oracles to the current Python package. They do not execute a frozen product,
old wheel or passing report. Runtime path and current packaged Python/TypeScript
resources are checked again in the controller. Installed-wheel/sdist parity is a
separate distribution gate. The suite permits private Linux ARM64 Docker or
disposable hosted macOS ARM64 before native lookup, then uses existing provisioning,
OS-appropriate confinement, private profiles and dummy local credentials.

Invoke `scripts/run_native.py --manifest /path/manifest.json --client pi --suite adapter`
through uv inside the private provisioned Linux ARM container. Native tests remain
explicit opt-in and are excluded from portable runs. This one composition uses
two sequential interactive TUIs, exactly three fixed MAIN responses, zero AUX
requests and one3600s timer. It covers selective configuration, actual owner/check,
wrong-owner refusal, idle/busy completed submission, same-SID reload/timer preservation,
normal shutdown, missing-source restore/reuse, nested explicit loading and Core
B resume with ordered prior context, exact canonical suffix/source/no-op/finalizer.
PTY input waits for new actual echo; unknown input gets no Enter/retyping. Owned
limits come from `pi_timing` in `tests/support/acceptance.py`; partial reports,
TTY, native/canonical files and provider/audit diagnostics stay in private failure
evidence. The shared whole-case watchdog below applies; original timing records remain
historical.

The required first-run and resume now both select the supported managed shell
recipe in a private installation tree, retaining its selected Node/profile and
install-root environment. After the original managed owner exits normally and is
positively ended, the actual Native SDK appends a synthetic empty assistant error
and its null context edit to that captured file. Core must checkpoint the explicit
loss and preserve the physical/canonical prefix before the existing missing-source
restore and managed resume checks. An extended ownerless import is still refused.
This is a controlled SDK-producer case, not an owner transcript or a claim that a
natural provider failure occurred. The three fixed MAIN requests remain unchanged.

The current-runtime port was source/fake and collection checked without repeating
accepted native/model runs solely for promotion. Original qualified evidence is
tracked at [TASK-014](../../probes/TASK-014/final-acceptance-map.md), including the
failed partial attempts and subsequent accepted reconciliation. Its version/OS
boundaries remain explicit. Pi adapter case registration does not register
cross-harness routes or replace the required hosted release gates.

## Antigravity adapter acceptance

`tests/native/test_antigravity.py` and `tests/native/antigravity/` use the current
installed wheel and the latest resolved official Antigravity CLI artifact in the
existing isolated test environment.
The data-only provisioner validates the existing official archive and binary;
it does not use npm or execute a host client. `provision_native.py --client all`
combines the four existing npm locks and this artifact on each verified OS, with
its exact Claude executable and Pi addon integrity metadata. `--native-client antigravity`
selects its two maintained cases. See the
[test instructions](../tests/native/antigravity/README.md) for explicit invocation.

Functional Antigravity observations wait for the required state and release events.
They have no per-step readiness quota. The whole-case and containing CI-job
watchdogs below bound hangs. Product deadlines, hook/status budgets, the timer
interval, request quotas, identity checks and functional outcomes stay unchanged.
Deadline tests use controlled time or explicit I/O boundaries.


Run only in private provisioned Linux ARM64 Docker with network `none` and syscall
audit, or disposable hosted macOS ARM64 with inherited sandbox confinement. Both
use fresh state and fixed loopback responses.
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


The configured Antigravity delivery/trigger mode can display completed responses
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
and suffix proofs for each adapter in its configured mode; and one actual-Core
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

`tests/native/test_mcp_switch.py::test_generated_mcp_and_native_tmux_survive_managed_switch`
adds one representative Claude→Codex switch in the same selected folder. Actual
native clients run inside a private real tmux pane with an owned attached client;
the gate verifies current visible-TUI identity, its distinction from the Codex
backend, successor association and predecessor refusal. Generated general MCP
stays enabled with native startup/exposure defaults. Each side must perform an
actual config preview/no-write roundtrip; genuine advertised discovery may precede
the config tool, but an emitted search or configured server alone cannot pass.

The receiver must consume the known Unicode/multiline context. After normal
managed exit, the gate checks durable canonical conversation, current linked tool
pairs, prefix/provenance and original Native/worker cleanup. It does not replace
these checks with a full pre-exit read or a synthetic native checkpoint.
The first owner saves a named one-hour timer. Normal exit must stop its worker
without removing the definition; the receiving owner must restore a different
verified worker without another timer-start command. Final exit and explicit
removal must leave no worker or saved timer. The timer does not fire during this
case; portable tests cover tick and inactivity behavior. The same representative
switch requires a stable public logical ID, an actual Native process replacement,
and a late original-parent cleanup attempt that leaves the successor worker running. These
checks do not broaden the two-client/default-MCP/real-tmux scope.
Named tool approvals and trust for only the exact disposable project are explicit
fixture prerequisites; consent-menu UI coverage is false. The older five-client
ring uses short fresh text and disables both Claude MCP servers, `git-harness`
(Channels) and `git-harness-tools` (general tools), in its source and receiver
profiles. The separate composition above checks default general MCP. These cases
complement the twenty synthetic codec routes; they do not certify all client
pairs, long-lived owner profiles or arbitrary attachment modes.

Existing native jobs use Linux ARM64 and macOS ARM64 with the latest official
clients. Actual release/artifact observations are stored in technical reports.
Provisioning is separate from
execution. Both use controlled HOME/cwd/credentials, fixed loopback responses,
finite bounds and verified non-loopback denial including children. Linux adds
network-none Docker, child confinement checks and actual container removal; hosted Mac uses
inherited sandbox policy and owned process cleanup. Never invoke owner-installed
Codex or Claude, including version/help. Other native architectures/platforms and
unconfigured attachment modes remain unverified.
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

The implemented `CI` workflow defines seven jobs required by release verification:
three Ubuntu portable cells for
Python 3.11/3.12/3.13, one macOS ARM64 portable cell for Python 3.12, one lint job,
one Native Linux job and one Native macOS job. Lint/format/requirements/workflow
checks run once. Linux's existing native
job also executes the four actual client-version foundation checks; they are not
four separate Docker jobs. Both distributions are built/clean-installed once per
OS, on Python 3.12, with fresh artifacts and offline verification after cache
preparation. All four portable coverage cells remain required.

Native jobs use `ubuntu-24.04-arm` and `macos-15`. Standard selection runs each
client's acceptance nodes once, then the two Native integration cases and the
existing owned-Python MCP window/EOF control; adapter nodes are
deduplicated. There are 17 adapter nodes, including one real MCP tool roundtrip in
each of the five hosts, plus the shared six-phase cycle and the representative
default-MCP/real-native-tmux switch. The separate window/EOF control uses owned
Python adapters rather than coding clients. The twenty synthetic
Core/codec routes remain in the portable matrix. CI dispatch has the same required
selection; there is no permanent diagnostic selector or additional test matrix.

Each native job installs the current wheel and provisions latest official clients
as data before confinement. Linux uses separate private network-none containers
with loopback mocks, finite resources, owned-child checks and reports-only binds.
Mac uses the inherited OS confinement and fresh private fixture state. A failed
whole client/cycle case is retained while remaining cases continue; missing
prerequisites or skips fail. Private Native trees/raw transcripts are not uploaded.
Only the existing bounded synthetic summaries cross the public report boundary.

Explicit generous job watchdogs bound the CI jobs. Each whole client/cycle call
has a 900-second watchdog, including normal cleanup; expiry is incomplete/exit124,
not a functional PASS. Captured cleanup/report attempts do not guarantee every
possible descendant or hard-kill path. Portable pytest prints diagnostic stacks
after 120 seconds without imposing a test deadline. No extra per-startup/per-turn
speed quota is used; readiness, input, history, admission and normal-exit predicates
remain intact. Product operation deadlines still apply.

Only `CI` and `Release` workflows are used. Release requires the latest trusted
exact-default-branch commit's CI result, including the current attempt and all
seven successful jobs; failed, missing, incomplete or skipped checks block it.
An older green run does not bypass a newer failure. Build-only manual Release
validates the exact artifacts and never publishes; tag publication remains a
separate authorized step. The documentation-inclusive final source must pass the
release gates. Historical attempts do not replace them.

The accepted implementation baseline `c6a93db3` / public `1ad16284` has actual
both-OS passes for all 17 adapter nodes (including five MCP hosts) and both
integration cases in [CI 51313079679](https://github.com/neprel/git-harness/actions/runs/51313079679).
That cohort had six passed jobs and an unacquired macOS Python 3.12 cell with
explicit ARM capacity annotations; the selected acquisition retry also did not
execute. These are scoped native results, not all-seven CI, branch-protection or
release success. Final documentation-inclusive CI/distribution/privacy checks
remain required before publication.

### Hosted macOS native verification

Current hosted native qualification is macOS ARM64, alongside Linux ARM64 Docker.
It exercises the configured Codex owned/ordinary TUI, Claude ordinary/explicit
Channels/imported modes, OpenCode service/plugin, Pi extension and Antigravity
checkpoint/delivery, plus all five project-local MCP roundtrips, the shared cycle
and the representative default-MCP/private-tmux switch. The actual native
artifacts and environment belong in CI reports. This
does not certify arbitrary window/attachment modes, client interfaces, Windows
or universal safe terminal delivery. Fixture approval has no consent-menu coverage;
normal user trust/approval remains required.

### Historical Intel evidence

The following older Intel records remain useful within their exact recorded
artifacts, modes and sources. They are not relabeled ARM results or current release
gates. Busy Claude deferral is not queue admission; older nested receiving-cycle
proof does not establish nested Channels delivery. Keep history loss and uncertain
admission limits explicit.

Accepted component records are [Codex](../../probes/TASK-028/codex-existing-progress-actual-review.md),
[Antigravity](../../probes/TASK-028/agy-owned-fixture-actual-review.md),
[OpenCode](../../probes/TASK-028/opencode-location-actual-review.md),
[Pi](../../probes/TASK-028/pi-pump-worker-actual-review.md), and Claude
[Channels](../../probes/TASK-028/claude-ingress-menu-actual-review.md),
[import](../../probes/TASK-028/tmux-sanitize-actual-review.md) and
[ordinary resume](../../probes/TASK-028/claude-resume-marker-actual-review.md).
Claude's three subcases passed in separate recorded runs, not an invented
all-three success run. Each record retains exact head, artifact, pin and mode
qualifications; Linux TASK-018 evidence remains separately accepted.

The [accepted Mac shared cycle](../../probes/TASK-028/mac-shared-cycle-success-review.md)
ran as47255549111 at4292542d11211014100c6067b571afc05d836863:1PASS146.59s,
zero errors/failures/skips/deselected. Its positive dot/counts and exact selected
source enforce six views, five Main turns, canonical event counts2..12, receiving
context, plain-message suffix/prefix/unique IDs, repeated sync no-op, normal0/original
owners gone and no forced cleanup. The public counts-only report has no individual
success receipts. Broader event/loss coverage retains separate synthetic and
per-adapter proof. Earlier failed cycles remain failures with their recorded
unknown causes; later success does not explain them. No accepted case was replayed
solely for this documentation reconciliation.


The later TASK053/TASK054 source correction changed the shared-cycle fixture to
start without an index and with native profile/XDG selectors unset. It uses one
actual initial turn and five switches (six fixed Main responses), then checks
lifecycle-captured canonical context after normal exit before explicit sync.
The Codex/Claude/Pi capsules use distinct private custom roots; OpenCode retains
distinct XDG roots and Antigravity its separate HOME. The older five-Main record
above did not qualify that revision. The current implementation baseline above
supplies separate combined Native evidence; each record keeps its own source scope.

Watcher recipient-relative path and one-shot inactivity contracts (CHANGE-018,
FEATURE-004 R1/R5) map to `unit/test_watcher_batches.py`,
`unit/test_watcher_runtime.py`, `unit/test_watcher_options.py`,
`unit/test_watcher_command.py` and `integration/test_watcher.py`. Controlled
monotonic clocks verify quiet boundaries, filtering/rearm, stale pending refusal
and uncertainty; existing owned workers exercise physical filesystem delivery.

Saved definition/identity separation and stop-before-delete (CHANGE-018,
FEATURE-004 R6 / FEATURE-002 R7) map to `unit/test_trigger_definitions.py`,
`unit/test_saved_trigger_commands.py`, existing Core/adapter/worker suites and
`integration/test_watcher.py`. Controls preserve earlier identity/context guards,
cover concurrent writes, partial start failure and reused/unknown worker refusal,
and exercise saved watcher/timer execution through owned Python adapters.

## Manual checks in a disposable project

Use a build containing the documented features and your selected client's normal
setup/trust. For automated qualification, use the isolated mocked environments
above, never an owner profile. Manual observations do not replace CI, and receipt
of a message is not proof of model completion.

1. Preview `config --harness codex --dry-run` in a disposable agent folder; confirm
   no file changed. Apply setup, inspect only the selected local entries and follow
   the printed native trust/loading actions. Repeat config and check it is unchanged.
2. Start two normally configured test sessions in separate launch folders. Check
   each target, send one distinctive synthetic message with a reply target and
   observe the receiving turn. On unknown/uncertain state, inspect rather than retry.
3. From the project root, watch a synthetic file with a recipient in a nested agent
   folder. Check that include/ignore patterns use the command cwd but emitted paths
   are relative to the recipient (for example `../../../sample/file.txt`). Try a
   move and an ignored change. With `--inactive-for`, observe one quiet notification,
   no periodic repeat, then rearm with a new matching change.
4. Save one named watcher and timer with `--save -b`. Inspect `check --json`, stop
   one and confirm its definition remains. After normal TUI exit, a new managed
   run should restore missing definitions once. Stop during that run and confirm
   it stays stopped; remove should stop the associated execution then delete only
   that saved definition. Do not bypass an unknown worker identity.
5. In each selected native host, approve the local `git-harness-tools` entry and
   discover its ten tool schemas. Use a config dry-run to a synthetic destination
   and verify a real result/no writes. General Claude MCP tools are separate from
   Channels opt-in. Preview `run` for a separate target: it creates no window.
   An intentional actual MCP run needs tmux and returns a new owned window/attach
   locator; it never pastes into the current pane. Check worker/window lifetime
   after MCP disconnect according to the [MCP guide](mcp.md).
6. Inspect history in the disposable project. Verify default ignore rules, then
   explicitly select only synthetic portable index/JSONL data for a Git handoff.
   Keep private runtime/native profile files out. See [handoff](history.md#git-handoff)
   for receiving behavior and loss/recovery limits.

## General MCP facade

Generic SDK modern/legacy stdio, ten-tool/schema/CLI fidelity, missing-tmux errors,
private input and cancellation/EOF worker ownership controls remain portable.
The real external tmux control uses the existing native opt-in marker. Run the
exact node in a prepared isolated environment on each supported OS:

```sh
uv run --locked --no-sync pytest -m native --no-cov -q tests/integration/test_mcp_stdio.py::test_explicit_run_owns_new_windows_and_continues_after_mcp_eof
```

This node uses owned Python adapters and a private tmux context, never credentials,
owner profiles or model calls. It verifies literal argv, distinct owned windows,
registration, continued native-window lifetime after MCP EOF and normal Core exit.
A missing tmux prerequisite is an environment failure, not a passing functional
gate. The standard integration selection now includes this exact node in both
prepared native jobs. Native-host MCP config-preview success is a separate claim
from generic MCP window/EOF lifetime; final-source qualification must verify
both. Earlier native-host summaries do not certify the newly wired control.
