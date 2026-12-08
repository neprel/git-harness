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

- [x] Resolve latest official Codex, Claude, OpenCode, Pi and Antigravity releases;
  old native release locks, URLs, expected executable hashes/sizes or test literals
  cannot silently keep verification on an earlier build. Do not fall back to an
  older release to make an incompatible latest contract pass.
- [x] Retain normal package/download/extraction integrity and private installation.
  Record actual resolved releases/platforms/artifacts in manifests/reports; version
  assertions compare observed installation with that resolution, not old constants.
  Preserve unrelated uv/dependency/action integrity and product test tooling.
- [x] Mock changing official registry/release metadata to verify latest resolution,
  failure propagation and truthful reports. Keep historical fixtures/evidence;
  update current capsule/acceptance assumptions without dropping real contract,
  isolation, cleanup, incomplete-report or admission assertions.
- [x] Keep the existing two workflows, native per-adapter cases and one shared
  cycle. No updater service, extra workflow or speculative architecture matrix.
  Verify existing workflow/release checks still identify the required gates.

## Execution

Paused at a safe checkpoint for returned TASK-041 R1 correction. The only product-
tree WIP is tests/support/provisioning.py: latest npm resolution and freshly
generated install-lock flow are drafted but unverified and uncommitted. No other
provisioning/capsule/workflow file changed; a multi-file patch was rejected before
applying. Preserve this WIP without reset/stash; it must not enter TASK-041 commits.
WIP file SHA256: `6f68716fe80faef2a89a681a5eda4178313f191743b106919a3da1f60b8a0911`.
Official Antigravity releases/latest metadata was read without downloading or
executing a native artifact; both required OS assets publish SHA256 digests.
Resume TASK-043 after the higher-priority correction checkpoint. No native/CI/push.

Resumed after corrected TASK-041 sourcebc11fae9/submission81ddd6fd returned to
global review. Checkpoint WIP hash was verified unchanged and excluded from all
TASK-041 snapshot tests/wheel/commits. Continue only TASK-043; any further returned
correction retains priority.

Manager/1 assigned after CHANGE-012 verification and TASK-041 submission. Evidence:
probes/TASK-043-latest-harness-verification/. No native owner-host execution,
paid inference, new dependency, hosted dispatch, push or publication in this task.

Latest-provisioning implementation now covers fresh npm latest resolution/lock/ci,
official Antigravity latest metadata/digest extraction, current capsules/cycle and
sanitized reports. Existing Docker builds bypass layers so latest is resolved
again. Historical lock/pin JSON bytes are retained. Targeted307 tests passed;
full portable verification is running. No product adapter source changed.
Public npm metadata observations are retained under the task probes: Pi latest
uses dist/bundle/cli.js, unlike the historical dist/cli.js; the installer resolves
the actual npm .bin/pi symlink. This is relevant to TASK-042 actual entry checks.
Antigravity metadata evidence recapture returned HTTP403 rate limit exceeded;
recorded as a real failure with no retry/fallback/download, not compatibility proof.
Earlier read-only API observation confirmed both current required assets have
published digests. Actual latest native compatibility remains TASK-044.

Final worker submission: source `50e09fda5a7cc7dc4cb91b3ba35134971e4ea412`, exact23paths
verified against tested worktree bytes; source commit excludes runtime/fixtures,
old lock/pin JSON, owner overlays and LICENSE. See
[task evidence](../../../../probes/TASK-043-latest-harness-verification/README.md)
and [verification](../../../../probes/TASK-043-latest-harness-verification/verification.json).
Full portable5063P/18native deselected/61warnings, combined90.95%, actual branch
85.6624% (85%floor). Ruff, actionlint, existing native-selection and CI summary
checks passed. Changing latest metadata, normal install/download integrity,
failures/no fallback, capsule refusal and truthful sanitized reports are covered
by mocks/data-only fixtures. Old evidence bytes and Node/dependency integrity
remain; exactly two existing workflows/cases/cycle retained.
No installed latest/native/managed-fleet claim: actual native integration is044.
Official API403 limitation and public npm metadata are recorded in probes.

## Review request

Review source `50e09fda5a7cc7dc4cb91b3ba35134971e4ea412` against CHANGE-012 and the four
criteria above. Verify latest acquisition, fresh integrity/provenance and failure
propagation, current capsule/report changes and preserved existing CI/release
functional guards. Review scope excludes runtime041/042 and latest native proof044.
No owner-host native execution, hosted dispatch, push or publication is authorized.


## Review

## Decisions

Initial estimate8: existing installer/report routes are reused; latest official
Antigravity acquisition is the main source uncertainty to investigate explicitly.

Manager decision: latest provisioning is independent of the Codex runtime review.
Proceed with this priority-1 task while reviewer assesses TASK-041 exact source;
no full native CI or unrelated adapter implementation is authorized here.

Manager/1 routes submission34ba6aa7/source50e09fda to reviewer/1. Verify all four
criteria, actual latest resolution/no old-version fallback, normal install/digest
integrity, actual manifests/capsule expectations and unchanged required CI gates.
Agy API403 and zero native execution remain explicit limits, not latest native
acceptance. Review frozen source while TASK-042 runtime work proceeds separately.
