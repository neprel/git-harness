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


### Manager confirms claim and necessary documentation correction — 2026-12-02

Developer/1 claim88cb05f6 is retained; reviewer/1 remains assigned. Dependencies
TASK-015 and TASK-018 are accepted, with018verdict e2527084. Manager's simultaneous
assignment attempt made no changes because this task was already assigned.

The accepted ac9/manual46825344541 artifact15577708656 is the verified runtime
baseline. Inventory found false packagedREADME foundation/placeholder/Claude
capability statements. Correct only those editorial facts and any directly
related release documentation under this task's existing final-documentation
criteria. No new feature, interface, dependency, platform promise or requirement.
Because README is packaged/long-description input, corrected archives MUST be
newly built and tested; never claim the old ac9artifact contains these changes.
Verify all111runtime sources unchanged, reuse existing native/component evidence,
review the exact editorial diff, and obtain the new tested distributions through
existing normal CI then manual build-only workflow. Do not invent another gate
framework, perform new localNative investigations or weaken existing release gates.

Verify remaining version/default/resource/license/platform-loss/PyPI-name and
installedCLI criteria using isolated state. Record full new archive checksums,
run/head/artifact identities and owner download/manual-publication instructions.
Owner uploads1.0.0 manually, then sets project Trusted Publishing
(neprel/git-harness, release.yml, pypi); subsequent owner-controlled version tags
publish automatically after checks/build. No agent tag/upload/account action.
Preserve all previous source, approvals, failed runs and Native limitations.

Documentation audit: manager aaaebbac authorizes exact editorial corrections to five packaged docs; new tested archives required, oldac9artifact unchanged. documentation-scope.json traces obsolete claims to accepted015/018 and current features. Runtime/tests/scripts/workflows/dependencies/version unchanged; requirementmap passes. Original exactdocdiff review next, before newbuild. PyPI public JSON404 on2026-12-02 (not reservation; owner rechecks upload), pypi-name-check.json.
