# Verification and release

## R1 - Test strategy

Use pytest with temporary homes, mock executable commands, fake clock and fake adapter. Unit tests must not need AI credentials. Test malformed input, symlink aliases, hidden globs, atomic writes, stale PID reuse, concurrent init/stop, delayed hooks, duplicate triggers, approval states, timeouts, uncertain delivery, offline recovery and session switching. Use process-level tests for foreground/background and worker cleanup. Verify no LLM invocation by infrastructure. Use the native acceptance suite in R7. Do not use paid inference in any test. Test all 20 synthetic Core/codec routes and the native per-adapter/all-five cycle proofs in R7. Record evidence and explicit omissions. Never use user transcripts or secrets as test fixtures.

## R2 - Documentation

`works/README.md` includes installation with uv/uvx, config/trust steps, normal and nested layout, all commands, examples, compatibility matrix, background processes, stop semantics (does not kill harness), Git/privacy, enabling sync and limitations. Include license and third-party notices. Document adapter addition in a short developer section. Verify examples against actual CLI. Do not claim universal support.

## R3 - Release gate

Run tests and build wheel/sdist. Verify packaged resources, entry points and license notices. Install wheel in clean environment; run help, prime and fake adapter tests. Verify PyPI name and publish credentials without printing or storing secrets. Use GitHub Actions and PyPI Trusted Publishing in accordance with R8 and R9. Publishing is an external action requiring explicit owner approval. Do not publish merely because implementation tasks are accepted.
## R4 - Architecture tests

Verify that all ten commands have separate modules and implement Command. Verify that all five harnesses have separate packages and implement Harness. Run a fake command through the common CLI. Run a fake harness through discovery, probe, launch planning, delivery, portable history read/write and configuration. Do not require changes to common services to register the fake harness. Verify that core code has no concrete harness imports outside the explicit registry. Verify all native resources are available from the installed wheel. Document the two interfaces and the procedure to add a command or harness.

## R5 - Defaults and configuration tests

Test every default in FEATURE-001 R6. Verify normal run creates/enables common history without prior explicit sync for fresh and existing configured targets, captures completed conversation through existing lifecycle checkpoints, reuses a saved session and appends no duplicates on an unchanged repeat. Verify read-only check/preview/dry-run and config do not enable history. Preserve the verified inactive empty-Codex exception with a newly enabled empty store, and refusal for known lost/corrupt history. Verify normal human/JSON CLI execution emits no nonfatal warning lines, preserves structured warning fields and actual command errors/exit codes, retains available existing diagnostics and creates no log for a read-only command. Test through existing command/adapter/installed and isolated native homes; add no timing assertion or framework. Test all three environment variables when unset, overridden, empty and invalid. Verify help and actual behavior use the same defaults. Test non-destructive configuration merge, including existing hook arrays, repeated configuration, invalid JSON and dry-run. Verify the wheel does not contain Codex or Claude JSON configuration templates.

For all five adapters, verify the FEATURE-006 R1 direct hook/callback command
against actual generated configuration and installed entry points. A package
version/content update at the same executable/module location must not reject a
previously generated command. Check previously supported and newer compatible
hook payload forms, unknown optional fields, missing essential data, unchanged
native output and the original runtime/session/target/lifecycle outcomes. Test
selective merge, repeated config and unrelated user hooks without installing or
migrating the old inline bound commands. Reuse existing unit/integration/native
homes, latest-client mock endpoints and both-OS acceptance; do not add an old
binary-version matrix or spend real inference tokens.


## R6 - Portable test suite

Use pytest. Keep test dependencies in the development dependency group. Commit `works/uv.lock`. Run product commands from `works/`. Separate tests into unit, integration and native groups. The default `uv run --locked pytest` runs the unit and synthetic integration groups without installed harnesses, tmux, model credentials, a GPU or a local model. Use explicit opt-in for native tests. Do not skip required tests because a harness is absent from the default environment.

Use synthetic records for all five harnesses. Include native history, tool calls and results, compaction, branches, invalid records, lifecycle payloads and endpoint responses. Pin the fixture format and version. Use temporary home, configuration, state and workspace directories. Do not read the user's real sessions, credentials, hooks or tmux server. Use fake executables on a controlled PATH, fake HTTP/socket services, a fake clock and real temporary files and worker processes as applicable. Test the actual adapter logic, not only the fake Harness interface.

Test all ten commands, all public options and defaults, all environment variables, output, exit codes, all supported event formats, all adapters, safety and failure paths. Test all 20 ordered cross-harness routes with synthetic fixtures and independent target parsing. Test repeated synchronization, crash recovery, conflicts, history rotation, ownership and no duplicate events. Verify source history remains unchanged. Test actual installed CLI entry points and packaged integration resources.

Maintain a requirement-to-test map in `works/docs/testing.md`. Measure branch coverage with a development-only coverage tool. Require at least 85% total branch coverage of product code. Coverage does not replace requirement tests. Do not exempt a module to meet the threshold. Document justified exclusions. Fail CI on a failed required test, unexpected skip or coverage below the threshold.

Owner clarification: functional CI tests verify states and results, not runner
speed. Do not add short per-test, per-phase or CLI-wrapper time limits or elapsed
wall-time assertions to ordinary functional verification. Wait for the required
readiness, completion, input and lifecycle events. Use the overall CI job watchdog
for a hang; do not build additional fixture watchdog layers or increase constants
to mask a failure. Test deadline behavior with controlled time and explicit I/O
boundaries so the test reaches the intended stage. Preserve specified product
CLI/runtime deadlines, original ownership/delivery/history/cleanup protections,
exact outcome assertions and the prohibition on retrying uncertain messages.

## R7 - Native acceptance without inference

Execute native client verification in disposable Linux Docker containers or
isolated standard GitHub-hosted macOS runners, with private HOME/configuration/
state/workspace and local mock APIs. The approved macOS parity extends the earlier
Linux-only test location; it never authorizes the owner's host-installed clients,
including version/help checks, or access to their settings, sessions or credentials.
Portable fakes do not authorize access to actual local clients or user state.

Use the MIT-licensed session-migrate test provider and synthetic fixture techniques as source references. Inspect tests/offline_provider.py and native test scripts at the reviewed revision. Reuse only required code and retain notices. Keep the provider under `works/tests/support/`. Do not include it in the runtime package.

Run the latest published harness executables against a deterministic loopback HTTP provider. Support the OpenAI Chat Completions and Responses protocols and Anthropic Messages protocol only as needed by the tested clients. Implement required streaming, tool-call, tool-result and terminal events. Return fixed responses. Record requests and verify the imported conversation reaches the receiving client, a new turn completes and native history can be read again. Use no model inference, real or simulated credentials for external services, or external provider requests. Dummy credentials are local test values only. Reject unexpected endpoints and requests. Add tests for provider errors, timeouts and malformed events.

Resolve and provision the latest published release of each harness and required native prerequisites on clean GitHub runners. Record the actual resolved releases/artifacts in technical reports and manifests. Use official sources and normal package/download integrity; do not compare a new release to an old CI binary hash. Never fall back to an older release merely to obtain a passing result. Do not depend on preinstalled user harnesses. Use an isolated tmux server or PTY where necessary. Deny non-loopback network access for the native test execution, including child processes. Verify the deny rule. Separate dependency installation from offline execution. If a platform cannot enforce isolation, do not run the native harness there; report this limitation. Do not pass real credentials, OAuth state or provider secrets to tests. Fail if a test attempts an external provider connection. Terminate all child processes after each test.

For each of Codex, Claude, OpenCode, Pi and Antigravity, verify discovery, config installation, hook/plugin startup and shutdown, registration, native delivery, idle wake, busy queue, check, run/resume and safe cleanup. Verify each adapter's native export/import, prior-context loading, completed
mocked turn and exported suffix; reuse applicable accepted contract/mode evidence where
applicable. Execute the one five-switch native Core cycle in FEATURE-005 R6,
checking those actual receiving/suffix semantics at every switch. Twenty synthetic
Core/owning-codec combinations plus these per-adapter and cycle native proofs
replace universal pairwise native runs. Report them under their actual names,
never as twenty native pair passes. Add a targeted native pair only for a concrete
unresolved integration issue. Preserve queue, nested, lifecycle, cleanup, fault,
event/loss and hosted release gates; no blanket native replay is required. Test clean and nested project layouts. Required native gates must not silently skip. An unavailable interface or unprovisionable harness blocks the corresponding support claim and release until resolved or the owner approves a scope change. A synthetic pass is not proof of native compatibility.

For native-field compatibility under FEATURE-003 R6, use focused existing
adapter tests to verify that an added unknown field and omitted nonessential
field keep the requested behavior with a warning, while missing essential data
ends only the affected command with a clear error and no fabricated success.
Check preserved required conversation content, source/cursor proofs and message
recipient/admission behavior. Assert required functional content rather than
complete equality to an old native payload merely for metadata shape. Reuse
existing warning/error output; no compatibility registry or new logging service.

For interactive diagnostic capture under FEATURE-003 R6, verify the same file
from Core and its owned Claude helper with default/custom registration directory
and filename settings and an explicit file target. Verify append preservation,
readability and documented location; ordinary CLI stderr remains unchanged.
Use ordinary subprocess/PTY controls to prove Python diagnostics reach the file
while native TUI/direct-child fd2 remains the original terminal and guarded
invocation checks remain intact. For the owned Codex app-server exception in
FEATURE-003 R6, verify backend stderr reaches the same already-open diagnostics
file, backend stdin/stdout remain unchanged and TUI stderr stays inherited.
Use ordinary child controls; direct native writes do not imply Python deferred
write-loss detection or sanitized native output. Verify opening failure prevents native spawn. After a
successful open, verify write/flush failures during preparation before spawn,
the native lifetime and final flush use the same deferred policy: preserve the
existing launch/lifetime/cleanup, report at command completion after any native
exit, and prevent a false successful command status. Reuse the existing native
adapter selections and single shared cycle with their original inputs, predicates,
context/prefix/no-op/exit/ownership/quota/audit assertions. Retain and independently
inspect captured diagnostic files; a clean TUI screen alone is not success proof.
Do not claim this captured-cycle evidence proves unwrapped mixed-stream display
behavior or the cause of earlier hosted runs.

Optional local smoke tests may use installed OpenCode and Pi on macOS and an explicitly configured local model. Run them only on request, with no cloud fallback. They are not required for CI or release and must not access the user's real history. No test may spend paid inference tokens.

Owner clarification: in the controlled macOS Claude normal-End test, the original
timer may exit0 or conflict6. Do not require the End hook to win a race with the
worker's existing owner-loss check. Acceptance still requires verified original
PID/birth and exit event, normal native exit0, timer alive before exit then dead
with no records, unchanged registration, automatic End history/prefix/cursor
proof and manual no-op sync, with no forced cleanup. Retain the actual signed
worker status; other statuses/signals fail. This is fixture-only and does not
change runtime conflict handling or unknown/replacement refusal tests.

Local Linux verification may run in disposable Docker containers. Record the source revision, image identity, CPU architecture, commands and results. Apply the same isolation and audit requirements as other tests. This local evidence does not replace the required hosted CI runs.

## R8 - GitHub Actions CI

Use free standard GitHub-hosted runners for the public repository. Add `.github/workflows/ci.yml` at the repository root. Run product steps from `works/`; resolve cache, report, script and distribution paths from that directory. Run on pull_request, push to the default branch and workflow_dispatch. Use ubuntu-latest and macos-15-intel for the default portable suite. Test Python 3.11, 3.12 and 3.13 on each. Test any additional Python version advertised as supported before release. Windows is not a release requirement.

Use the official setup-uv action. Pin external actions to reviewed full commit SHAs and pin uv; native harness clients always use their latest published releases. Use uv sync --locked --dev and uv run --locked pytest. Run lint, requirement coverage, architecture tests and package build/install checks. Run the same five native adapter scenarios and one shared history cycle on provisioned Linux and macOS runners, using platform-specific setup and observations with the same functional criteria. Upload concise test reports and sanitized diagnostics. Do not upload real histories, credentials, or agent session state. Use contents: read, no id-token permission and no publishing secrets. Do not use pull_request_target to execute untrusted code. Use the standard GitHub Actions job execution limit; do not impose shorter workflow job caps that turn slower functional verification into cancellation. Do not require a self-hosted runner.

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
