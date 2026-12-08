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

- [ ] Remove Codex CPU allowlists and preselected native release/build byte/hash
  vetoes from all runtime paths, including hooks, RPC and history/context.
  Preserve actual executable/entry, process/birth/UID/peer/home/cwd/SID and required
  interface/data validation. An actual incompatible contract keeps its truthful
  existing failure; no fabricated admission or uncertain retry.
- [ ] Installed-wheel config dry-run and idempotent installation work in private
  launch/config directories on this macOS ARM host without executing a native
  client or changing user configuration. Preserve installed Git Harness invocation
  version/origin/resource binding and unrelated settings.
- [ ] Changed application releases/build bytes with the same contract pass;
  wrong process/peer/session, malformed required contracts, stale callbacks and
  uncertain outcomes remain refused. Keep internal codec IDs/schema/cursor/prefix
  integrity and existing readable histories; do not add a history migration.
- [ ] Preserve observed native release metadata when available without replacing
  it with an old constant. Exact source, meaningful tests and limitations recorded;
  native latest integration follows TASK-044, not a portable compatibility claim.

## Execution

Manager assigned developer/1 after final CHANGE-012 artifact verification. Evidence:
probes/TASK-041-codex-contract-compatibility/. No native owner-host testing,
dependency addition, publication, push or extra fleet/session provisioning.

## Review request

## Review

## Decisions

Initial estimate8: one adapter across configuration, live identity and sealed
history paths; existing interfaces/tests are reused. No CPU port is planned.

Manager/1 authorizes this bootstrap repair under owner-approved CHANGE-012,
approved artifact revision 6180aaa78cae2ad2b0135ff204ce4529492b7a07. Owner explicitly permits
work without Git Harness while repairing it; normal fleet readiness is not
claimed. Only this task is personally assigned now; other work remains queued.
