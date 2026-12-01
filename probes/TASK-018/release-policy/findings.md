# TASK-018 owner publication sequence alignment

Executor developer/1; original reviewer/1. Scope source-only release component,
whole TASK-018 stays open. Owner decision532cfd10/current FEATURE-011 R9 and spec
PUBLISHING: owner manually uploads first1.0.0 exact build-only tested artifacts,
then configures existing project Trusted Publishing; later owner tags publish
automatically after checks/build without another manual environment approval.
No upload, tag, account/environment change or inference authorized/performed.

## Changes

works/PUBLISHING.md follows that exact sequence and separates pending owner
setup from implementation status. Historical PyPI404 remains dated and explicitly
not a reservation. Native verification wording matches approved20synthetic +
per-adapter reuse +one Core cycle; map/hosted gaps remain TASK-018 work.

verify_release.py keeps exact event/ref/version/SHA/repository/default-branch
identity checks, tag-only deployment policy and existing admin-bypass restriction.
It removes required owner-reviewer admission and rejects required-reviewer rules
that conflict with automatic publication. It refuses initial1.0.0 tag publication;
manual/PR build-only still returns before account/environment reads. The publish
job independently excludes v1.0.0, retaining all existing needs, artifact identity,
OIDC-only permission, environment, pinned PyPA action, attestations and refusal of
existing versions. No new runtime/adapter/queue/native gate or dependency.

## Verification

[Controls](controls.log):26PASS/Ruffformat2, synthetic only. New tests verify
manualfirst1.0.0 without account reads, initial-tag refusal, subsequent1.0.1 exact
identity/settings checks without manual reviewers and existing-version refusal.
Original mismatch/permissions/artifact/no-exec/concurrency controls remain. No
full portable rerun or package rebuild for unchanged runtime; full TASK-015
review uses its exact committed snapshot, separately from this working component.
Workflow syntax PASS with existing checksum-pinned actionlint1.7.12;
[actionlint record](actionlint.log), exit0/no diagnostics for all root workflows.

Official references read2026-12-01: PyPI using-a-publisher documents job-level
id-token/write and existing-artifact publishing without API token;
GitHub manage-environments documents that configured protection rules apply to
jobs and that reviewers are optional. They do not require owner-first manual
publication; that sequence is the explicit project owner decision.

- https://docs.pypi.org/trusted-publishers/using-a-publisher/
- https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments

Current hosted/all-five provisioning/cycle composition and exact evidence-to-case
mapping remain open. No metadata pass is substituted for execution, no Native
replay is performed to make labels green, root LICENSE remains untouched.
