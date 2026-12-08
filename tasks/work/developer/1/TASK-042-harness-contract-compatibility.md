---
id: TASK-042
title: Remove release and build restrictions from the remaining adapters
priority: 2
points: 13
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-012"]
depends_on: ["TASK-012", "TASK-013", "TASK-014", "TASK-026", "TASK-027", "TASK-028"]
---

# Objective

Allow compatible Claude, OpenCode, Pi and Antigravity updates without application
release, CPU, native binary or distribution-module allowlists.

## Scope

Runtime adapters, managed native hooks/plugins/extensions, history/context and
affected tests for these four harnesses under CHANGE-012. Preserve their actual
delivery/lifecycle/history contracts. No new provider, transport or framework.

## Acceptance criteria

- [ ] Remove application release vetoes, CI CPU tuples, preselected binary
  hashes/sizes and distribution-module hashes/counts across all four adapters,
  including native resources, cold operations and history/context paths.
- [ ] Preserve actual executable/package/entry/resource routing, original process
  identity, peer/session/cwd/home/profile and required schema/API/SDK validation.
  Pi must identify its actual installed entry/extension; Antigravity must identify
  the actual captured native ancestor, not trust an arbitrary first ancestor.
- [ ] Retain internal format versions, prefix/cursor integrity, callback/owner
  checks, unsupported/unknown outcomes and no uncertain retry/fallback. Observe
  real release metadata when available; do not fabricate old native release data
  or introduce migration/new public interfaces.
- [ ] Per adapter, verify changed-release/build positives with the same required
  contract and meaningful malformed-contract/wrong-owner/stale-callback negatives.
  Record exact source/evidence and limitations; TASK-044 covers latest native use.

## Execution

Claimed developer/1 after TASK-043 submission and verified closed dependencies
TASK-012/013/014/026/027/028. CHANGE-012 approved revision6180aaa7 remains the
requirement source. Start with actual entry/ancestor identity and adapter contract
audit; no native owner-host execution. Evidence:
probes/TASK-042-harness-contract-compatibility/. Keep owner configuration and
historical evidence unchanged. No native owner-host tests, push or publication.

## Review request

## Review

## Decisions

Initial estimate13: coordinated removal across existing four adapter contracts;
ancestry and package-entry identity are the main uncertainty. Report material
effort/scope deviation rather than adding speculative abstraction or requirements.
