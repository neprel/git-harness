---
id: TASK-043
title: Verify latest published harnesses in existing CI
priority: 1
points: 8
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-011#R7", "git-harness/FEATURE-011#R8"]
depends_on: ["TASK-018"]
---

# Objective

Every native verification provisions the latest published releases of all five
harnesses and reports the actual resolved artifacts and versions.

## Scope

Existing native provisioning, test-only dependency installation/locks, manifests,
capsules, report/version assertions and existing CI/release gate integration.
Runtime adapters are TASK-041/042; final integration is TASK-044.

## Acceptance criteria

- [ ] Resolve latest official Codex, Claude, OpenCode, Pi and Antigravity releases;
  old native release locks, URLs, expected executable hashes/sizes or test literals
  cannot silently keep verification on an earlier build. Do not fall back to an
  older release to make an incompatible latest contract pass.
- [ ] Retain normal package/download/extraction integrity and private installation.
  Record actual resolved releases/platforms/artifacts in manifests/reports; version
  assertions compare observed installation with that resolution, not old constants.
  Preserve unrelated uv/dependency/action integrity and product test tooling.
- [ ] Mock changing official registry/release metadata to verify latest resolution,
  failure propagation and truthful reports. Keep historical fixtures/evidence;
  update current capsule/acceptance assumptions without dropping real contract,
  isolation, cleanup, incomplete-report or admission assertions.
- [ ] Keep the existing two workflows, native per-adapter cases and one shared
  cycle. No updater service, extra workflow or speculative architecture matrix.
  Verify existing workflow/release checks still identify the required gates.

## Execution

Manager/1 assigned after CHANGE-012 verification and TASK-041 submission. Evidence:
probes/TASK-043-latest-harness-verification/. No native owner-host execution,
paid inference, new dependency, hosted dispatch, push or publication in this task.

## Review request

## Review

## Decisions

Initial estimate8: existing installer/report routes are reused; latest official
Antigravity acquisition is the main source uncertainty to investigate explicitly.

Manager decision: latest provisioning is independent of the Codex runtime review.
Proceed with this priority-1 task while reviewer assesses TASK-041 exact source;
no full native CI or unrelated adapter implementation is authorized here.
