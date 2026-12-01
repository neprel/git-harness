# TASK-018 Docker-only foundation correction

Executor developer/1; original reviewer/1. Source preflight only: no hosted push,
Native client/version execution or compatibility claim for this correction yet.
Manager explicitly authorizes correcting the old hosted unshare-only invocation
before linked CI/release workflows are triggered. Owner requires Codex/Claude,
including version/help, in private Linux Docker, never host execution.

## Minimal correction

Existing four-client foundation matrix/pins and ubuntu-latest runner are retained.
Its data-only Dockerfile reuses the already reviewed TASK-011 public multiarch uv/
Python base e5b65587 (registry metadata confirms linux/amd64 +linux/arm64). No new
client, artifact/dependency pin or framework. Existing setup-uv0.13.0/checksum
verification supplies runner-architecture uv/uvx; the image checks uv0.13.0 before
sync/build. The inherited base tool version is not silently substituted.
Existing git/strace prerequisites, locked dependencies, current wheel installation
and existing provision_native.py run with network only during preparation.
Provisioning executes Node/npm but no coding-agent client; ignore-scripts/integrity
locks stay unchanged. Runtime contains the installed current wheel.

Client execution occurs only after Docker create networknone/dns127/init/2CPU/2GiB/
pids256/capdropALL+SYS_PTRACE/no-new-privileges, no mounts/host profiles. Explicit
/usr/local/bin/uv entrypoint avoids inherited shell defaults. Existing inside
runner performs child deny and actual syscall capture controls before its pinned
version tests. No model request. Aggregate report export and container removal
run on both success/failure, and actual absence is checked. Both Docker attach
status and inner State.ExitCode must succeed; missing report/removal fails.

The foundation proves versions/integrity/confinement only. It does not replace
adapter, five-client, shared-cycle, queue/nested or hosted acceptance. Current
native acceptance jobs fail the honest map check before their old host invocation;
those must be routed to Docker before their missing mappings are filled. Manual/
PR release publish conditions remain false. No tag/account/publishing action.

## Verification and reproduced control boundary

[Unit/style/workflow controls](controls.log):27focusedPASS/Ruffformat; existing
checksum-pinned actionlint validates all root workflows. Source policy test keeps
Docker-only execution, explicit entrypoint, image preparation without client
execution, inner exit checking, report export, cleanup and no host mounts.

[Python controls](python-container-controls.json) use the exact workflow runtime
shell body with ONLY executable/image/controlled report-path substitution. A plain
Python -I-S process writes a fixed summary and exits0 or7: workflow returns0 or1,
exports the report and removes its container; before/after container inventory
matches, unrelated containers are untouched. No harness or model runs. Reproduce
from works: `uv run --locked python ../probes/TASK-018/docker-foundation/python_container_control.py`.
This validates runtime orchestration only, not the new image build/native tests.

The first control used an old prepared TASK-015 image with inherited /bin/sh
entrypoint. It failed before the intended Python report; the host's text-decoding
wrapper also could not decode its shell stderr. This motivated the explicit
entrypoint and byte capture; it is not a Native failure. Removing its temporary
control tag also removed that dangling prepared50eda image cache. Source/raw015
proofs/independent acceptance and named base456 remain; no profile or evidence was
lost. No unnecessary data rebuild or accepted Native replay is requested. Corrected
controls use the named base directly and never add/remove image tags.

After original source preflight: ordinary approved branch push triggers existing
public PR CI and infrastructure build-only. Record exact hosted outcomes/failures,
not source readiness as hosted proof. No new owner gate. Full TASK-018 stays open.

## Independent source preflight — reviewer/1: correction required

Reviewed exact3e78eab81fde007ffa8b7d8aae2fb6cd95cf8484. Independent27controls
PASS0.15s/Ruffformat1; checksum-pinned actionlint exit0/no diagnostics. Exact
isolated source: /tmp/task018-review-docker-3e78eab8/works, commands
`uv run --locked pytest --no-cov tests/unit/test_ci_release.py` and
`uv run --locked python scripts/lint_workflows.py`.
[Controls](review-controls.log), [actionlint raw output](review-actionlint.log).
Pinned public registry index independently confirms documented Linux amd64/arm64
manifest digests. Data-only preparation/current-wheel install and offline entrypoint
source are otherwise consistent; no Native/image-build/hosted result is claimed.

Independently ran the exact runtime shell with only executable/image/report-path
substitution to fixed Python -I-S exit0 and exit7. Both exported reports and
returned workflow0/1 respectively, with unchanged before/after container inventory
and no unrelated resource changes. [Python controls](review-python-controls.json).
Reviewer Native client/model invocations0. Original executor logs untouched.

D1: finish() disables its EXIT trap, then runs unguarded `mkdir -p reports` under
GitHub's bash -e. If report directory setup fails, the handler exits immediately
BEFORE docker cp/rm/absence verification. Thus error status is nonzero but the
container is retained without any cleanup attempt, contradicting required cleanup
on failure. Existing Python controls replace mkdir with ':' and miss this path.

Independent concrete reproduction uses same runtime shell and fixed Python exit0,
with the host working directory's reports path a regular file. mkdir fails;
workflow exits1 and the exact newly named control container remains inspectable.
[Failure facts](review-report-directory-failure.json). Reviewer then removed only
that exact owned Python control container; no Native or unrelated container used.
No package/client source changes are needed to reproduce this orchestration defect.

Minimal correction: capture mkdir failure into harness_result and continue through
report-copy attempt, forced removal and absence check. Extend existing bounded
Python-only failure control for actual non-directory report path; no new framework,
Native gate or owner approval. Return corrected source to original reviewer.
Hold this source preflight until D1 closes; this is not rejection of the accepted
release-policy component or a new hosted/release requirement. WholeTASK-018 stays
with original executor/open. No push/hosted/model/upload/tag/account action by
reviewer; root AGENTS/LICENSE and peer source remain untouched.

## D1 correction — developer/1

Original reviewer9db23e37 reproduces a real cleanup omission: unguarded mkdir
reports fails under bash-e after the EXIT trap disables itself, so rm is skipped.
Current finish records mkdir failure in harness_result and continues export, rm
and absence checking. No deadline or native behavior change.

The existing Python control now runs the exact runtime shell in a fresh temporary
working directory; only image/entrypoint/command are substituted. No mkdir/report
path replacement hides the failure anymore. Normal child0/export/cleanup returns0;
child7/export/cleanup returns1; actual reports-as-regular-file +child0 returns1,
exports no report and still removes the container. Complete before/after container
inventory matches in all3cases; no Native client is part of the control.
[Corrected results](python-container-controls.json), [controls](controls-corrected.log).
27unit/style controls and checksum-pinned actionlint pass. Prior failure/reviewer
records remain. Source preflight still awaits original correction assessment.

Preparation uv version guard also accepts the build metadata actually present in
current0.13.0 --version output: its first two tokens must be exactly uv/0.13.0.
The original exact-whole-line test would reject that valid pinned tool. Existing
setup-uv checksum/version pin remains the authority; no version/pin change or
Native execution. Python stdlib parsing adds no dependency.

## D1 independently closed; source preflight accepted — reviewer/1

CLOSED atbd2b99f70c7102bac9005dbde30a01f58e8bc169. Qualified Docker-foundation
SOURCE component ACCEPTED. Independent27controlsPASS0.14s/Ruffformat1; checksum-
pinned actionlint1.7.12 validates all root workflows exit0/no diagnostics in exact
snapshot /tmp/task018-review-docker-bd2b99f7/works. Same commands as earlier
review; [corrected controls](review-controls-corrected.log),
[actionlint output](review-actionlint-corrected.log).

The only runtime-shell fix records mkdir failure into harness_result, then still
attempts export, forced removal and absence check. Independently exercised actual
report paths in fresh host cwd, using the exact corrected runtime shell with fixed
Python-only executable/image/command substitutions (plus a unique reviewer-owned
container name). No mkdir or report-path substitution masks the faulty boundary.
Results: child0 =>workflow0/report exported; child7 =>workflow1/report exported;
actual reports regular file +child0 =>workflow1/no report. Every case restores
exact before/after container inventory; no unrelated container is changed.
[Independent actual controls](review-python-controls-corrected.json).
Original reproduced retained-container finding and raw facts remain unmodified.

Preparation uv guard now checks exact first tokens uv/0.13.0, retaining the
existing setup-uv version/checksum pin. Independently verified actual tool output
contains build metadata (uv0.13.0,4ecd0eff2,2026-10-09); corrected guard accepts it
while different version/name/prerelease controls refuse. No dependency/version
relaxation or Native execution. Prior whole-line equality would reject that valid
output, so this is a concrete preparation correction.

Previously reviewed data-only Docker preparation/current-wheel install, immutable
base/pins, offline network-none/no-mount runtime, explicit uv entrypoint, inner
exit/report failure handling and inside deny/syscall-audit controls remain. No
blocking source finding remains. Ready for coordinated ordinary branch/PR CI
and build-only execution under existing authorization; no additional owner gate
or separate Native replay required by this source verdict.

This is not proof that the new image builds, native versions execute or hosted
gates pass. Foundation remains version/integrity/confinement only; five-client
acceptance mapping/provisioning/shared-cycle/hosted release work remains OPEN.
Reviewer Native clients0/model0/hosted0/push0/tag0/publish0/account actions0.
No product source edit by reviewer; root AGENTS/LICENSE/peer changes preserved.
