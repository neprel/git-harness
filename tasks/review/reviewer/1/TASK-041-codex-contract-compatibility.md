---
id: TASK-041
title: Remove Codex release and CI build restrictions
priority: 1
points: 8
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-006#R1", "git-harness/FEATURE-007"]
depends_on: ["TASK-011", "TASK-028"]
---

# Objective

Make Codex operations depend on the actual required contract and OS interfaces,
so compatible updates and Apple Silicon configuration are not rejected by CI pins.

## Scope

Codex adapter, registration, executable/probe/RPC, history/storage/context and
affected tests. Owner authorized release/hash removal and OS-based compatibility;
the bootstrap exception permits existing sessions and the previous Codex channel.
Use CHANGE-012 replacements for affected requirements, its base for unaffected
requirements. Other adapters and shared latest provisioning are separate tasks.

## Acceptance criteria

- [x] Remove Codex CPU allowlists and preselected native release/build byte/hash
  vetoes from all runtime paths, including hooks, RPC and history/context.
  Preserve actual executable/entry, process/birth/UID/peer/home/cwd/SID and required
  interface/data validation. An actual incompatible contract keeps its truthful
  existing failure; no fabricated admission or uncertain retry.
- [x] Installed-wheel config dry-run and idempotent installation work in private
  launch/config directories on this macOS ARM host without executing a native
  client or changing user configuration. Preserve installed Git Harness invocation
  version/origin/resource binding and unrelated settings.
- [x] Changed application releases/build bytes with the same contract pass;
  wrong process/peer/session, malformed required contracts, stale callbacks and
  uncertain outcomes remain refused. Keep internal codec IDs/schema/cursor/prefix
  integrity and existing readable histories; do not add a history migration.
- [x] Preserve observed native release metadata when available without replacing
  it with an old constant. Exact source, meaningful tests and limitations recorded;
  native latest integration follows TASK-044, not a portable compatibility claim.

## Execution

developer/1 started after confirming TASK-011 and TASK-028 in close/developer.
Read task-solve, task/spec playbooks and QUALITY. Applicable reviewed CHANGE-012
replacement contracts and recorded base requirements loaded; no task transitions
or scope changes made during implementation. Codex-focused641 tests pass. Private
installed-wheel configuration on Darwin arm64 passes dry-run, idempotence, user
content and installed-invocation verification with zero native invocations.
Final source `9e5e8f44`: nine Codex runtime files, nine affected test files and
private installed-wheel reproducer. Final642 focused tests and5032 portable tests
pass;18native explicitly deselected,61warnings, branch90.95%. Ruff/format32 and
owned-path diff checks pass. Final wheel bytes match current Codex source;
its isolated configuration/invocation receipt and initial/final portable outputs
are preserved under [evidence](../../../../probes/TASK-041-codex-contract-compatibility/README.md).
Existing validated opaque history-context bytes remain unchanged on reads;
fresh observations/imports retain actual release or unknown. No runtime native
client, inference, user configuration, workflow/dependency change, publication,
push or fleet provisioning. Native latest compatibility remains TASK-044.
Root LICENSE hash preserved. Executor verification is not independent acceptance.

Manager assigned developer/1 after final CHANGE-012 artifact verification. Evidence:
probes/TASK-041-codex-contract-compatibility/. No native owner-host testing,
dependency addition, publication, push or extra fleet/session provisioning.

## Review request

Submitted to global review inbox under the adopted task protocol. Manager routes
to original reviewer/1. Verify exact source, all four criteria and recorded limits;
no live native or user configuration claim is made.

## Review

Manager/1 routed to original reviewer/1 after submission6e6b37fd. Review exact
source9e5e8f44 against approved CHANGE-012 revision6180aaa7 and base533d8693;
verify all four criteria, actual changed-release/build positives, retained
identity/contract/codec protections and private installed-wheel ARM config.
Portable results do not prove latest native compatibility; that remains TASK-044.

## Decisions

Initial estimate8: one adapter across configuration, live identity and sealed
history paths; existing interfaces/tests are reused. No CPU port is planned.

Manager/1 authorizes this bootstrap repair under owner-approved CHANGE-012,
approved artifact revision 6180aaa78cae2ad2b0135ff204ce4529492b7a07. Owner explicitly permits
work without Git Harness while repairing it; normal fleet readiness is not
claimed. Only this task is personally assigned now; other work remains queued.
