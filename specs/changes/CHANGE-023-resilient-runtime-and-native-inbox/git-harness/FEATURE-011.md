# Verification and release

## R1 - Test strategy

Verify public behavior and the small common Command/Harness interfaces. Use
pytest, temporary generated homes, fake adapters/executables and controlled
clocks. Keep regression tests for malformed input, defaults, alias resolution,
concurrent publication, stale native selection/PID/callback, no duplicate workers/events,
normal/abrupt exit, unavailable/busy/uncertain delivery, approval refusal and
portable history integrity. Use real process tests where fake objects cannot
prove foreground/background or cleanup behavior. Never use owner transcripts or
credentials and never spend real inference tokens.

Replace assertions tied only to removed private proof/enrollment structures with
observable behavior tests. Do not delete a failure case merely because the
internal mechanism changes. Trace every affected requirement to its functional
proof in works/docs/testing.md; preserve accepted upstream/probe evidence and
prior failed results. Synthetic route coverage and native context/consumption
are distinct claims. A smaller test suite must still detect wrong recipient,
lost/duplicated history, stale cleanup and broken ordinary TUI startup.

Add owning resilience checks: previous boot and missing private ownership files cannot veto launch; no renamed owner/generation/activation registry; bare/explicit/missing selection and real-live continue/cancel/noninteractive choices; current selection wins over delayed callbacks/finalizers; managed5s collections, parent kill/native survives, subsequent cold catch-up, incomplete native records, faulted atomic saves, RAM cache loss/restart rescanning/idempotence and preserved legacy history. Controlled clocks and exact process/resource events prove scheduling and cleanup; no extra monitoring/report framework or native replay for wording alone.

## R2 - Documentation

`works/README.md` includes installation with uv/uvx, config/trust steps, normal and nested layout, all commands, examples, compatibility matrix, background processes, stop semantics (does not kill harness), Git/privacy, enabling sync and limitations. Include license and third-party notices. Document adapter addition in a short developer section. Verify examples against actual CLI. Do not claim universal support.

## R3 - Release gate

Run tests and build wheel/sdist. Verify packaged resources, entry points and license notices. Install wheel in clean environment; run help, prime and fake adapter tests. Verify PyPI name and publish credentials without printing or storing secrets. Use GitHub Actions and PyPI Trusted Publishing in accordance with R8 and R9. Publishing is an external action requiring explicit owner approval. Do not publish merely because implementation tasks are accepted.
## R4 - Architecture tests

Verify the eleven Command implementations and five Harness adapters through their
public typed interfaces and explicit registries. A fake harness exercises common
registration, probe, launch planning, delivery, portable read/write and config
without concrete-harness imports in Core outside the registry. Verify installed
wheel resources and entry points. Preserve package boundaries; do not test exact
private filenames, helper function bodies or enrollment protocols that no longer
implement a requirement. Keep sufficient integration checks to detect an adapter
leaking native parsing/configuration into common services.

## R5 - Defaults and configuration tests

Verify all FEATURE-001 defaults and public environment overrides, including empty
or invalid values and both configured target components. Shared defaults drive
help and actual behavior. Config is selective/idempotent, preserves user entries,
uses direct unbound callbacks, handles relocated Python as defined in FEATURE-006,
and performs no native trust changes. Installed wheel resources must work.

Run automatically ensures only the chosen harness configuration. Cover explicit
fresh harness, saved harness, interactive missing-selection choice/noninteractive error, explicit switch, unchanged
repeat, invalid settings/no launch, default history, zero-turn exit and read-only
print/dry-run with no writes. Verify normal commands suppress nonfatal warnings,
structured warning fields remain and config required actions use concise stdout.
Actual command errors/exit codes remain. Config/check/previews do not create
history or diagnostic logs simply to retain warnings.

## R6 - Portable test suite

Use the existing pytest/uv development toolchain and lockfile. Test the same
portable functional suite on Linux Python 3.11, 3.12 and 3.13 and macOS ARM64 Python 3.12. These are the release-qualified OS/Python combinations; this CI policy does not add runtime refusal on other Python versions.
Maintain at least 85% total product branch coverage, justified exclusions and the
requirement-to-test map; do not exempt modules or keep obsolete private tests
merely to manipulate the threshold. Failed required tests, unexpected skips or
missing required coverage fail CI. Do not add a test dependency/framework without
owner approval.

Keep deterministic Core/owning-codec tests for all 20 ordered source/destination
combinations; these need not start native clients. Verify content, linked tools,
images/omissions, provenance/projection, repeated identical messages, rotation,
large records, interrupted publication/import recovery, conflicts and no-op.
Use failure injection at actual public storage/process boundaries. Ordinary
functional tests wait for states/events, not short elapsed-time thresholds.
Product transport/shutdown deadlines remain and are tested with controlled time.
Use the standard overall CI watchdog for hangs; no per-phase native watchdog
layers or speed quotas. Preserve wrong-recipient, stale-callback and uncertain
submission/partial-write behavior rather than exact old proof data structures.

## R7 - Native acceptance without inference

Use latest published official Codex, Claude, OpenCode, Pi and Antigravity clients.
Provision dependencies before offline execution; record actual release, OS/CPU,
source and artifact identity in technical reports with normal download integrity.
Never fall back to older releases or gate product operation on those hashes.
Execute only in disposable Linux Docker or isolated standard hosted macOS;
never invoke owner-installed clients (including help/version) or owner profiles.

Use private generated HOME/configuration/workspace, no real credentials and the
existing deterministic local HTTP provider techniques. Support only actual
needed OpenAI Responses/Chat and Anthropic Messages shapes, with fixed replies,
required streaming/tool events and explicit unexpected-request failures. Preserve
applicable session-migrate notices. No real model inference, cloud fallback or
external provider connection; mock titles/auxiliary requests must be recognized
without mistaking them for the target user turn.

Use one shared native test runner for provisioning handoff, process lifecycle,
mock provider, terminal control, evidence and cleanup, with small adapter-specific
behavior/scenario helpers. Reuse the existing pytest, subprocess/PTY/tmux, provider
and platform-isolation tools; no new framework, runtime daemon or fixed LOC/file
count mandate. Remove duplicated controller machinery and trace parsers only as
the simpler runner independently proves their required outcomes. Tests must use
an actual interactive terminal, including required terminal-query responses;
a text echo proxy alone does not prove the real native UI's behavior.

For Linux, an offline Docker network namespace with --network none and enabled
loopback is the network boundary. Verify the effective boundary and local mock
reachability before clients start, and reject any observed external-provider
request. No custom strace/syscall parser is required to re-prove every native
connect/exec/exit if container/network isolation and direct owned process outcomes
already prove the requirement. On hosted macOS retain the effective inherited
non-loopback-denial facility and verify it for clients/children; do not assume
Docker isolation applies to macOS. If enforced isolation cannot be established,
do not run clients or claim native success. No real provider secrets enter either
cohort. Preserve original reports, ownership of spawned children and cleanup;
cleanup failure or missing native outcomes fail the relevant case.

For each adapter, demonstrate ordinary configured TUI registration, first/later
user turn, native delivery to the same actual conversation, truthful idle/busy/
uncertain behavior, run/resume, normal/empty exit and original-worker cleanup.
For all five built-ins, verify completed native submission has short accepted0 output without a fabricated extra receipt; genuine partial/unknown sends remain5 without retry. For Claude, qualify actual direct Inbox Socket receiving context/reply/persisted history with Channels absent and feature fetching/telemetry disabled in the disposable test scope. Native inbound controls remain effective; no borrowed target token or forged sender permission class is required. Reuse fixed mocks with finite observed peer framing, not the obsolete bare-Channel-user oracle. For all five built-ins, verify native-only routing and no terminal capture/paste/
Enter on disabled, missing or failed native delivery. Test the retained shared tmux
transport separately with a future/no-native-SEND test adapter in verified layouts,
including literal paste then separate Enter and existing refusal checks; do not
implement a real future adapter or multiply Native cohorts. No automatic retry.
Native UI Working is observed while a mock response is deliberately pending,
without an Enter-to-paint timing threshold. Unknown mode/layout support remains
explicit; no headless/new-conversation substitution or silent required skip.

Verify each adapter exports/imports through the common model, loads prior context,
completes a new mocked turn and exports only the new canonical suffix. Reuse
unchanged accepted evidence at its actual code/mode scope; changed behavior needs
affected regression evidence. Run the single five-switch Core cycle in
FEATURE-005 R6 on both required OS cohorts. Keep all 20 synthetic routes; do not
add 20 native pairs. A new native pair requires a concrete unresolved integration
issue. Cover regular/nested targets and configured names with focused cases,
not redundant universal matrices.

Verify the reported user failures as regression outcomes: current harness changes
after actual init, ordinary Claude MCP without Channels is valid idle, zero-turn
exit/relaunch works, an inactive appended import can collection/switch, and
Codex auxiliary title threads do not alone invalidate the associated main TUI.
No original failure is declared fixed from a fixture assertion or synthetic pass.

Add focused changed-boundary checks for shared native frontend attachment/exit where Codex/OpenCode/AG adapters use it: closing one view must not stop another view or shared backend. Distinguish independent-writer native refusal, Claude same-transcript risk and Pi/AG unqualified modes. Reuse the existing native runner/cases; do not add an all-five/all-pairs concurrency matrix or claim authenticated AG shared mode from a custom-provider mock. Synthetic source/lifecycle controls cover unexercisable modes with explicit limits rather than owner credentials.

Exact test versions, manifests, failed attempts and bounded results belong in
technical reports. Sanitized public artifacts must not contain real histories,
credentials or native profiles. Native observations and success/exit status come
from the actual owned processes/containers and exported content; do not require
custom syscall-derived evidence when direct observation suffices. All owned test
processes must be stopped/reaped; cleanup never signals unrelated processes.

## R8 - GitHub Actions CI

Use free standard GitHub-hosted runners for the public repository. Add `.github/workflows/ci.yml` at the repository root. Run product steps from `works/`; resolve cache, report, script and distribution paths from that directory. Run on pull_request, push to the default branch and workflow_dispatch. Use ubuntu-latest and standard macos-15 ARM64 for the default portable suite. Test Python 3.11, 3.12 and 3.13 on Linux, and only Python 3.12 on macOS. Keep all three Linux versions in distinct portable cells and one macOS portable cell; do not allocate macOS portable runners for 3.11 or 3.13. Test any additional OS/Python combination explicitly advertised as release-qualified before release. Windows is not a release requirement.

Use the official setup-uv action. Pin external actions to reviewed full commit SHAs and pin uv; native harness clients always use their latest published releases. Use uv sync --locked --dev and uv run --locked pytest. Run lint, requirement coverage, architecture tests and package build/install checks. Run the same five native adapter scenarios and one shared history cycle on provisioned Linux and macOS runners, using platform-specific setup and observations with the same functional criteria. Upload concise test reports and sanitized diagnostics. Do not upload real histories, credentials, or agent session state. Use contents: read, no id-token permission and no publishing secrets. Do not use pull_request_target to execute untrusted code. Use explicit generous overall job watchdogs and whole-adapter/cycle execution limits so hangs terminate with an honest incomplete/failure result, owned cleanup and remaining-case/artifact collection where infrastructure permits. Keep native state/event waits free of per-phase speed quotas. Enable portable Python faulthandler diagnostics without making stack-dump intervals test deadlines. Do not require a self-hosted runner.

Run lint/format/requirements/workflow checks once; retain exactly four required portable functional and branch-coverage cells: Linux 3.11/3.12/3.13 and macOS ARM64 3.12. Each retained cell preserves the existing branch-coverage threshold; do not drop Darwin-only tests. Verify fresh wheel/sdist clean installs once per OS on Python3.12, offline from pre-provisioned locked dependency cache with explicit cold-cache failure. Merge native-version verification into the existing all-client Linux native job rather than four additional image builds. The required set is seven jobs: four portable cells, lint and both native suites. Keep the existing Linux and macOS native jobs separate, both on Python 3.12, retaining all five clients, MCP roundtrips, history cycle and existing isolation/cleanup oracles. Release CI identity validation and default-branch required checks must match this exact seven-name set; missing, failed, cancelled or skipped retained jobs still block release. The existing final same-source stability, build-only Release, independent readiness and publication policy remains, with seven rather than nine required checks per full green run. Use architecture-matching verified provisioning artifacts; do not add an Intel matrix solely to preserve the retired CI runner choice.

Keep only two workflow files: `ci.yml` (CI) contains portable tests, workflow lint,
actual native-version reporting/checks and Linux/macOS functional checks. `release.yml`
(Release) verifies the completed CI result for its exact commit, then performs
release identity, build and publication steps. Use the latest trusted CI run for
that SHA on the default branch (push or manual CI): it and every required job must succeed.
A missing, incomplete, failed or skipped gate blocks the release; do not choose
an older green run to bypass a newer failure. Record the verified CI run identity.
Release does not execute the same CI jobs again. Release runs on version tags and
manual build-only dispatch, not pull requests; CI already covers pull requests.
Do not duplicate the test jobs or retain separate helper/diagnostic workflows.

README and current user documentation describe features, native transports,
setup and actual limitations without concrete harness release numbers or pinned
build support tables. Keep exact release/architecture/artifact data in technical
reports. Preserve original archived changes, task records, fixtures and upstream
or probe evidence; their historical releases are not current support policy.

## R9 - GitHub release and Trusted Publishing

Owner publication sequence: use PyPI Trusted Publishing for every release,
including the first version, 1.0.0. A configured Pending Trusted Publisher creates
the project on its first successful publication. The owner confirmed setup and
explicitly authorized the standard release process including 1.0.0 on 2026-12-05.
Owner-controlled release tags trigger automatic publication after all release
checks and the build pass. No additional manual deployment approval or manual
first upload is required. Ordinary CI and manual build-only runs never publish.

Add `.github/workflows/release.yml` at the repository root. Build and test from `works/`; use `works/pyproject.toml` for the version and `works/dist/` for distribution artifacts. Trigger publication only on a pushed version tag vX.Y.Z (or a documented valid prerelease tag). Allow a manual build-only dry run without publication. Verify the tag equals the package version and its commit belongs to the protected default branch. Require successful tests for the exact release commit, including the native acceptance gates for the advertised support. Build wheel and sdist with uv build. Verify metadata, licenses, entry points and TypeScript resources. Install and smoke-test both distributions in clean environments. Upload the exact tested distributions as one workflow artifact.

Use a separate publish job on ubuntu-latest. Depend on all release gates. Use the GitHub environment pypi restricted to owner-controlled version tags; after Trusted Publishing setup, publication runs automatically without a required manual environment approval. The publish job alone has id-token: write. Download only the distributions from this workflow run. Use the official PyPA pypi-publish action with a reviewed full commit SHA. Do not rebuild, check out or execute project code in the publishing job. Do not configure a PyPI API token. Keep publishing attestations enabled. Do not overwrite or silently skip an existing release version. Prevent concurrent publication of the same version. Create a GitHub Release only after successful publication, if the owner requests it.

Document the setup in this specification package's PUBLISHING.md and `works/PUBLISHING.md`. Configure the GitHub environment and the PyPI Trusted Publisher (a Pending Trusted Publisher for a new project). Configured version-tag publications, including 1.0.0, follow the automatic release policy above. Perform publication and necessary release setup only within explicit owner authorization. Verify the package name before publishing. Report pending owner actions separately from implementation completion.

## R10 - Automation and MCP verification

Use controlled clocks/events for one inactivity message per quiet period, rearming, ignores, pending/uncertain delivery and no offline backfill. Verify output paths from a different watcher cwd, moves/rescans, custom target DIR/FILE and saved-path relocation. Cover live configuration edits leaving identity/delivery/history/workers valid; repeated save/remove, equivalent-worker exclusion, unknown/stale PID, stop/restart, partial restore, fast exit and hook nonblocking behavior. Use owned real processes where lifecycle/stdio/TTY isolation cannot be shown by pure tests.

MCP tests verify modern+legacy protocol/tool discovery, typed public operations, isolated stdin/stdout, result/exit fidelity, no shell interpolation, cancellation/EOF uncertainty, background lifecycle and a new owned tmux window for run. No general raw-exec/private hook/bootstrap tool. Test fresh installed distributions, all10 public operations using generic controls and representative real Core effects; do not multiply every operation by every client unnecessarily.

Verify actual project-local discovery and at least one deterministic MCP tool roundtrip in all five latest native clients with private homes/mock providers on the approved Linux/macOS environments. Reuse adequate unchanged native evidence in scope; retain native Inbox/general-MCP separation and selective cleanup of exactly recognized owned legacy Channels resources, no credentials/paid inference or owner profile changes. Preserve bothOS native functional/history cycle, all four qualified portable coverage cells, seven required CI checks, standard watchdogs and offline distribution verification. Existing final exact-main stability/build-only/Trusted Publishing approval policy applies. Human docs and executable manual examples describe value, setup, saved/inactivity behavior and honest refusal/uncertainty limits without concrete native-version pins.
