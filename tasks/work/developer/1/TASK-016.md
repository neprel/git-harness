---
id: TASK-016
title: Prepare release candidate
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-001", "git-harness/FEATURE-006", "git-harness/FEATURE-011"]
depends_on: ["TASK-015", "TASK-018"]
---

# Prepare release candidate

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-016/`.

Finalize documentation, compatibility table, licenses, build and install tests. Prepare publication instructions.

## Acceptance criteria

- [ ] Use the owner-approved 1.0.x series: initial release 1.0.0, matching package metadata, --version, distribution filenames and release examples.

- [ ] All release gates pass or blockers explicitly reported.
- [ ] Wheel includes executable plugins/extensions and license notices. No JSON hook templates.
- [ ] PyPI name checked; clean install verified.
- [ ] Prepare exact tested artifacts for the owner's manual first publication; after that, document Trusted Publishing setup for automatic subsequent version-tag releases. Agents do not perform the initial upload.

- [ ] Verify that all harness-local integration resources are included in the wheel and can be installed from it.

- [ ] Verify documented defaults and environment variables match the installed CLI and tests.

- [ ] CI passes on the required Linux/macOS Python matrix. Required Linux native acceptance gates pass. Record macOS native compatibility evidence and any limitations.
- [ ] Verify requirement-to-test map and at least 85% branch coverage. Verify wheel and sdist clean-install smoke tests.
- [ ] Verify release workflow build-only dry run and artifact handoff. Verify OIDC permission separation and nonpublishing bootstrap/build-only paths without publishing; subsequent configured version tags publish automatically without a required manual environment approval.
- [ ] Give the owner the exact repository and workflow values for PyPI Trusted Publishing. List manual actions. Do not create a release tag or publish.

## Execution

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.


### Owner publication sequence — manager/1, 2026-12-01

The owner publishes 1.0.0 manually from tested artifacts, then configures the
project's Trusted Publisher. Later releases publish automatically via GitHub
Actions after version-tag release gates/build pass. Follow current FEATURE-011 R9
and PUBLISHING.md; no agent upload, tag or account action is authorized now.

### Claimed after dependencies accepted — developer/1

TASK-015 and TASK-018 are in done. Reuse accepted exact ac9 evidence and
artifact15577708656 where applicable. Begin source/documentation release audit;
no new runtime, native experiment, tag, publication or account action authorized.
First finding: packaged README retains stale foundation/placeholder/native-gate
statements and omits accepted Channels delivery from its matrix. Task requires
final documentation; clarify the narrow editorial correction and resulting
artifact provenance with manager before changing tested package inputs.
