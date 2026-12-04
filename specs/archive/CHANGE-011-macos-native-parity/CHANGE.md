# CHANGE-011: Native Linux/macOS parity

Status: implemented and independently accepted; synchronized and archived 2026-12-04.
Manager: manager/1. Reviewer: reviewer/1. Implementation: TASK-028.
Date: 2026-12-02.

## Approved source

The owner requires the same tests on macOS and Linux because Git Harness supports
both platforms, including integration tests with real harness executables on
free GitHub-hosted runners where available. Standard hosted macOS/Linux runners
are free for this public repository: [GitHub runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).
Repository visibility was verified as public on2026-12-02.

This authorizes isolated hosted macOS native tests with mock APIs. The earlier
Linux-Docker-only rule continues to protect the owner's local Codex/Claude
instances; it does not prohibit the newly requested disposable GitHub macOS job.
No owner's local client/configuration/session is used. No paid inference or paid
runner is authorized.

## Requirement delta

- Run the same portable suite and native functional scenarios on Linux and macOS.
  Cover the existing five adapters and shared history cycle; preserve the actual
  existing delivery outcomes, context/loss checks and interface semantics.
- Select an available standard free macOS runner for portable and native jobs;
  `macos-15-intel` is the current choice. This supersedes FEATURE-011 R8's literal
  `macos-latest` label, retaining the same Linux/macOS Python3.11/3.12/3.13 portable
  matrix and functional criteria. Repeated ARM runner-acquisition cancellations
  and successful hosted Intel preflight46857952203 justify this engineering
  selection; it adds no paid runner or all-architecture requirement.
- Provision real pinned native clients on each free standard hosted OS runner.
  Record OS/CPU/artifact identity. A Linux container on a macOS host is Linux
  evidence, not macOS native evidence. Existing Linux Docker isolation remains.
- Enable the existing adapter capabilities on verified macOS builds. Replace
  Linux-specific implementation assumptions only where necessary to provide the
  existing functions on macOS. Do not merely bypass platform guards.
- Keep temporary HOME/config/state/workspace, local mock endpoints, no real
  credentials/inference, bounded execution and cleanup. Preserve the existing
  non-loopback-denial requirement; report a concrete platform limitation before
  running an unisolated native client. No additional security framework.
- Check functionality with stable observations. Do not require identical OS
  syscall traces, screen redraw timing or process metadata representation.
  Equivalent observations must establish the same required function/identity.
- Report a missing artifact/interface or actual functional gap explicitly. Do not
  substitute fake tests, silent skips or a Linux-only pass for macOS acceptance.
  Report material interface/dependency/scope changes before implementation.

No new commands, transport hierarchy, history model, defaults, Windows support,
account changes or publication authorization. Existing accepted Linux evidence
and review history remain valid within their recorded scope.

## Affected specifications

| Current source | Supplement during implementation |
|---|---|
| SPEC.md; FEATURE-003/006 | Existing interface and configured-TUI behavior apply on both OSes. |
| FEATURE-007/008/009/010/012 | Add verified macOS implementation/evidence to existing Linux adapters; current pin/mode limitations remain historical facts until new proof. |
| FEATURE-011 R7/R8/R9 | Add required real-client hosted macOS scenarios beside Linux; same functional criteria, platform-specific setup/observation only. |
| TASK.md | TASK-028 is a dependency of final release TASK-016. |

TASK-028 first inventories native artifacts and minimum platform-specific gaps,
then implements and verifies parity. Original reviewer independently checks the
specification and task before implementation and accepts actual hosted evidence.
TASK-016 retains release preparation but waits for TASK-028 acceptance. After
acceptance, synchronize current specs and archive CHANGE-011 under the same name.
CHANGE-010 and all existing archives/review records are preserved.

## Review

Specification/task REVIEW PASS — reviewer/1,2026-12-02. The delta traces to the
owner's explicit same-functional Linux/macOS request. It preserves existing
interfaces/delivery outcomes/context/loss/lifecycle/isolation and the same required
scenarios, allows OS-appropriate positive observations, and keeps missing artifacts
or interfaces explicit. No additional platform, architecture matrix, command,
dependency or broader security framework is inferred. TASK-028 dependencies
TASK-017/018 are accepted;28 task IDs are unique. TASK-016 correctly remains held.

Independent primary-source check: the [GitHub standard runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
lists standard macOS Intel/ARM runners and free use for public repositories;
repository API reports private=false/visibility=public. Choose a compatible FREE
standard label after artifact inventory, not a paid/larger runner or a Linux
container relabeled as macOS. No second owner confirmation is needed for the
already approved hosted-macOS/mock scope.

Minimum source inventory for the assigned implementation (not new requirements):

| Area | Existing blocker / reusable behavior |
|---|---|
| Platform and exact client identity | Codex adapter/registration, Claude supervisor, Pi native and Agy native gate LinuxARM; OpenCode adapter/registration gates Linux. Runtime executable/Node fingerprints also bind Linux artifacts. Select and verify actual macOS artifacts for the existing pins before enabling capabilities; a platform-guard removal alone cannot pass. |
| Provisioning | provision_native.py and client_executable/install_client reject non-Linux clients. Four npm locks already contain Darwin optional artifacts and a NodeDarwinARM archive is pinned, but selection/install logic still hardcodes Linux. Agy standalone provisioner is LinuxARM-only; obtain its actual official macOS artifact or record a blocker. Do not silently change versions. |
| PID/peer/writer ownership | Codex api._peer, Pi protocol.peer_identity and OpenCode witness use Linux SO_PEERCRED. Codex runtime reads /proc/PID/fdinfo to bind a known writer lock. Claude metadata/import_activity bind /proc PID namespace/start/executable to native-published fields. Implement verified macOS equivalents of the SAME PID/UID/birth/SID/writer facts; inspect actual native Mac formats, do not guess or weaken guards. |
| TTY and private paths | tmux has a Linux /proc foreground proof and a conservative non-Linux tcgetpgrp path; verify recipient foreground ownership on Mac. Private fixtures allocate under /tmp while Workspace preserves the supplied path and several ownership checks require canonical paths. Canonicalize fixture roots where needed; do not relax native path binding or add public layout constraints. |
| Native test execution and isolation | Capsules/cycle assert LinuxARM+Docker; run_audited_client refuses anything except Linux strace. Existing Darwin sandbox-exec confinement is only a starting implementation, not full native audit acceptance. Port same functional cases to private hosted macOS processes with verified child non-loopback denial and cleanup. Claude Channels canonical-host/TLS/port setup and Linux syscall lifecycle traces need actual Mac setup/equivalent positive observations, not identical syscall spelling. |
| Shared code to reuse | Common command/Harness interfaces, storage/history/projection/loss rules, atomic files, fcntl.flock locks, psutil PID/birth logic and Darwin sysctl boot UUID support already exist and portable CI exercises shared behavior. Reuse them; no new registry, broker, authentication layer or history model. |

The existing required scenario selection and ONE shared cycle apply on both OSes;
this does not request twenty native pair runs or blanket optional diagnostic
replays. Keep native opt-in/consent, real configuration/resources, actual receiving
context/new suffix, busy/uncertain semantics, owner/stale callback protections,
bounds and normal worker/child cleanup. Pin/mode/OS support claims require actual
new hosted proof. Existing Linux passes remain valid only in their recorded scope.

This verdict unblocks assigned TASK-028 inventory/implementation under approved
scope. It is NOT task completion or accepted macOS compatibility. No Native
client/version/help, owner's host state, source implementation, tests, image,
workflow dispatch, push, tag, publication or account action occurred in review.
Concrete setup choices and evidence remain developer/manager work; material
interface/dependency/scope changes follow existing coordination, without a new
approval framework. After actual acceptance, sync current specs/archive the same
CHANGE-011; leave CHANGE-010/history intact.


## Owner-approved amendment: Claude optional process-start token

Status: owner-approved 2026-12-03; implemented and independently accepted under TASK-028.

Owner decision: «при переводе часов назад и повторном PID может принять старую
запись за новую — принимаем, это редкий случай». Proposal review:42541d81;
exact non-equivalence/counterexample remains part of the review history.

On Darwin only, when pinned Claude omits `procStart`, keep full-precision OS
PID/birth, UID, executable pin, SID/cwd/profile, stable file/process observations
and captured receipt protections. Permit registration/activity/history-reader
verification using Native `startedAt` generation after OS birth and no later
than the already verified file write timestamps. A present invalid or mismatched
`procStart` still refuses; Linux behavior remains unchanged. No helper, compiler,
profile relaxation, inferred token or Native-file modification is introduced.

Owner-accepted limitation: this chronological check does not preserve
the prior stale-record guarantee when clock rollback and PID reuse make an old
record's timestamps appear newer than the current process. The same observable
data can describe either a fresh publication or that stale case. Full OS process
identity and original callback/worker receipt checks still apply.

Implement the small Darwin-only rule consistently in metadata/import activity,
and independently review present-token refusal, stale-record ordinary cases,
format/units and all remaining guards before the three actual hosted cases.
Document this exact limitation in current Claude requirements on implementation
acceptance. This approval changes only the stated missing-token guarantee;
other ambiguous or invalid observations remain unknown.

Source/counterexample: TASK-028 optional-procStart requirement trace and reviewer
proposal. Earlier approval/review records remain unchanged.


## Completion

TASK-028 accepted32fb2335 after independent source/functional/component reviews
and shared macOS cycle acceptance1cc112d1 (run47255549111). Final source de471bfa
retains the verified configured modes and limitations. Current SPEC/platform
requirements and FEATURE-010/011/012 are synchronized; the Claude missing-token
limitation was already synchronized in FEATURE-008. All prior approvals, findings
and failed actuals remain in the task/probes/Git history. Owner's minor workflow
clarification is directly in current FEATURE-011: only CI and Release.
Exact final aggregate CI, build-only artifacts and publication handoff remain
TASK-016; this archive does not authorize tagging or publishing.
