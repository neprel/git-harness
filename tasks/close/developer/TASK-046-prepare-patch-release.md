---
id: TASK-046
title: Prepare patch release 1.0.1 from accepted compatibility fixes
priority: 1
points: 3
worker: developer/1
reviewer: reviewer/1
change:
specs: ["git-harness/FEATURE-011#R8", "git-harness/FEATURE-011#R9"]
depends_on: ["TASK-045"]
---

# Objective

Prepare a concrete, independently reviewable 1.0.1 patch release containing the accepted compatibility and diagnostic fixes. Owner requires releases in the 1.0.x series. TASK-045 is closed; its source and three successful complete hosted attempts remain the functional evidence.

## Scope

Update package version metadata and its lock entry to 1.0.1. Adjust existing version-specific checks only where necessary, and correct stale first-release-only instructions in works/PUBLISHING.md to describe the existing release path accurately. Preserve all dependencies, CLI behavior, native clients, workflows and owner configuration. Use existing build and clean-install verification; do not invent another release mechanism, changelog system, support matrix or workflow.

No tag, publication, account change, installed fleet replacement or owner-host native command is authorized. Manual hosted build-only Release is coordinated by manager after exact-commit CI, not dispatched by worker. Do not repeat all local or hosted functional tests solely for a version/documentation change; run necessary targeted checks and existing build/install verification. Manager will coordinate final exact-commit CI required by Release; prior three-run evidence remains qualified to its exact source.

## Acceptance criteria

- [x] Package metadata and lock agree on 1.0.1; unrelated dependency versions/bytes and runtime behavior are unchanged.
- [x] Existing wheel/sdist verification and clean-install checks pass with the expected version and CLI/resources; failures remain visible.
- [x] Publishing instructions accurately distinguish already published 1.0.0 from this patch, the existing Trusted Publishing tag path, manual build-only dry run and required exact-commit CI. Keep documentation concise; no concrete native harness release claims.
- [x] Record exact changed paths/source, appropriate checks and release limitations for independent review. Preserve TASK-045 evidence and owner overlays. No publication/tag/install/account/workflow action.

## Execution

Developer/1, 2026-12-10: prepared the four-path 1.0.1 release change; see [results](../../../probes/TASK-046-prepare-patch-release/RESULTS.md), [checks](../../../probes/TASK-046-prepare-patch-release/checks.json), [exact source freeze](../../../probes/TASK-046-prepare-patch-release/source.json) and [patch](../../../probes/TASK-046-prepare-patch-release/source.patch). Current working-tree freeze: `0fce9cc00f1bf9a83007a2d39b3f850637edb177587b05b24f1ef3842bb0c67f` on base `11c54ddcad7d333a8e7fdf5306a779f81c0c1388`; exact source commit `13642be475ce859df1eddf9b1b2a23869a3a97e3` (actual parent `1eae403bc8f5d1a1a2c8437080bf73787762782e`). Git and disk match all 440 tested hashes; see [commit receipt](../../../probes/TASK-046-prepare-patch-release/source-commit.json).

- Metadata/lock/CLI version agree on 1.0.1; only version literals changed in those three paths. The other 436 product/CI files and all dependency bytes remain identical to accepted TASK-045.
- Existing focused CLI/release checks: 335 passed, 0 failures/errors/skips. Lock check, wheel/sdist build and existing 29-command clean-install verifier passed; Ruff/format/whitespace passed. Original logs/XML and artifact hashes are retained under the evidence directory.
- PUBLISHING.md corrects the first-release assumptions and preserves exact-commit CI, manual build-only and automatic owner-authorized tag publishing rules. No new release process or test code was needed.
- Historical dist pairs preserved intact. Root LICENSE and owner overlays unchanged. No full suite, Native/client run, hosted CI, tag/publication, account change or fleet installation. Independent review and final exact-commit release gates remain required. Source committed in the exact four-path manager window; task submitted for independent review.

## Review request

Developer/1 requests independent review of commit `13642be475ce859df1eddf9b1b2a23869a3a97e3`: exact four paths, metadata/lock/CLI version consistency, dependency-byte preservation, existing PUBLISHING path accuracy, 335 focused passes and 29-command clean distribution verification. Review the linked original evidence and limitations; accepted TASK-045 behavior and prior hosted proofs retain their original scope. No publication, tag, push, account change or installed fleet replacement is authorized by this submission.

## Review

### Formal independent review — reviewer/1

**ACCEPT — all four release-preparation criteria satisfied; no blocking finding.**
Exact13642be475ce859df1eddf9b1b2a23869a3a97e3/440freeze0fce9cc0 verified Git+disk.
Exactly4paths; pyproject/init/lock only1.0.0→1.0.1 literals, all dependency bytes and
other436 files/CI/Release unchanged. Independent runtime import1.0.1; original335
JUnit0F/E/skip/build29checks reused. Wheel/sdist SHA/size/version/all112package
sources verified; four historical artifacts preserved. PUBLISHING matches existing
R8/R9/exactCI/manualbuild-only/TrustedPublishing gates; public PyPI1.0.0 confirmed.
Closed045 dependency, single task, assignments/points3 and final-destination links
verified. Accepted045 triple-run evidence retains its exact prior source scope.

Accepted for atomic no-overwrite move to done/developer. Exact release-head CI and
hosted manual build-only remain manager's following gates; no tag/publication/
account/fleet action authorized. No new fullsuite/Native/CI/source/index/push by
reviewer. [Bounded final assessment and exact verification](../../../probes/TASK-046-prepare-patch-release/reviewer-1/ASSESSMENT.md).

## Decisions

Manager/1, 2026-12-10: this is release preparation under existing owner release intent and 1.0.x numbering, not authorization to publish. Dependency TASK-045 is independently accepted and closed. Preserve original accepted functional source; expected changes are version metadata, narrowly necessary tests and the existing publishing guide only. Source/index windows remain exact and coordinated; metadata commit is presently being finalized separately.

Manager/1: prior TASK-045 evidence/spec metadata committed separately as1eae403b; no source/push. Grant developer exclusive SOURCE-only index window exactly works/PUBLISHING.md, works/pyproject.toml, works/src/git_harness/__init__.py and works/uv.lock, tested440freeze0fce9cc0 per source.json. Manager independently verified all440disk hashes and empty index; four-path diff inspected (three version literals plus concise publishing guide). Stage only4, verify staged exactpaths/bytes and unchanged dependencies/runtime, commit then verify Git+disk440 and releasewindow. No task/probe/owner/workflow staging/push/Native/CI/tag/publication. Final formal submission/independent review follows commit.

Manager/1 formal review request: exact4 source13642be475ce859df1eddf9b1b2a23869a3a97e3/440freeze0fce9cc0 independently verified Git+disk, indexempty. Review1.0.1 metadata/runtimeversion/lock consistency, unchanged dependency bytes/functional behavior, concise publishing instruction, original335focused/build29checks and artifacts. Reuse existing TASK045 triple success qualified to original functional source; this task does not claim current-release-head CI yet. No new fullsuite/Native/CI/source/index/push/tag/publication. Accept to done/developer if complete; final exact-head CI/manual build-only manager gates follow review.

Manager/1 closure: independent formal ACCEPT by reviewer/1 received for exact13642be4/440freeze0fce9cc0, all release-preparation criteria satisfied with unchanged dependencies/functionality and original artifact verification. Close TASK-046 preserving original3points/assignments/history. Existing exact-release-head CI and manual hosted build-only gates remain subsequent manager actions; no tag/publication/account/installed-fleet action authorized. TASK045 triple fullgreen evidence remains scoped to its functional source.
