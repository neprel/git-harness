# CHANGE-011: Native Linux/macOS parity

Status: owner-approved requirement; independent specification review pending.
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

Pending reviewer/1.
