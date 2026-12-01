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

## Independent component review — reviewer/1, 2026-12-01

ACCEPT qualified release-policy component8cafa8d7b0a0f7a927226caa0449d000e69b6a44,
ONLY .github/workflows/release.yml, works/PUBLISHING.md, works/scripts/verify_release.py,
works/tests/unit/test_ci_release.py and related TASK-018 evidence/record. The same
commit's TASK-015 acceptance records remain a separate durable verdict.

Independent exact snapshot /tmp/task018-review-release-8cafa8d7/works:
26release-policy checksPASS4.91s/Ruffformat2; checksum-pinned actionlint1.7.12
validates all root workflows with exit0/no diagnostics. From works/:
`uv run --locked pytest --no-cov tests/unit/test_ci_release.py`,
`uv run --locked python scripts/lint_workflows.py`.
[Independent controls](review-controls.log), [raw actionlint output](review-actionlint.log).
No package/runtime change justified a rebuild or broad portable/native replay.

Matches explicit owner532cfd10/current011R9: initial1.0.0 is owner manual upload
of exact tested build-only artifacts, then existing-project Trusted Publishing;
subsequent owner-controlled tags publish automatically after required gates/build.
Manual/PR build-only returns before account/environment reads. Initial1.0.0 tag
fails identity and is independently excluded from publish job. Later exact tag/
version/SHA/repository/protected-branch checks stay; existing version refuses.
Required-reviewer rules now refuse as inconsistent with automatic publication,
while tag-only deployment/admin-bypass restrictions remain. No extra owner
per-release environment approval is introduced.

All publish job needs/artifact selection, job-only OIDC, pinned PyPA action, no
source checkout/project execution/rebuild, attestations, no skip-existing and
concurrency rules remain unchanged. Product guide aligns first manual bootstrap,
no CI secret/pending publisher requirement, then existing project setup and later
automation; actual repository/name/settings checks remain pending owner actions.
Official primary PyPI/GitHub references above independently inspected: job-level
OIDC and optional reviewers are supported; owner-first manual upload is project
policy, not a claimed platform prerequisite.

No blocking component finding. This verifies local source/controls/syntax only,
not actual hosted CI, owner settings, upload/tag/account changes or full TASK-018/
TASK-016 acceptance. All five-client/native-case/hosted composition gaps remain
independent. Reviewer Native executions0, publication/tag/account actions0; root
AGENTS/LICENSE and peer source untouched. Future commits use --only exact paths.
