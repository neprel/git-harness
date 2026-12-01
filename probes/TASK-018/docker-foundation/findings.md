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
