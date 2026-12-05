# Owner guide: Trusted Publishing releases

All configured stable releases, including initial 1.0.0, use GitHub Actions and
PyPI Trusted Publishing. The owner has added a Pending Trusted Publisher and
explicitly authorized the standard first-release publication path. The manager
coordinates the reviewed source, exact-commit CI and release tag. Implementation
acceptance alone does not authorize tags, uploads or account changes.

## Configuration

Use these exact values for the Pending Trusted Publisher on the owner's PyPI
account Publishing page, or the existing project's Manage > Publishing page:

| Field | Value |
| --- | --- |
| PyPI project | `git-harness` |
| GitHub owner | `neprel` |
| Repository | `git-harness` |
| Workflow filename | `release.yml` |
| Environment | `pypi` |

A pending publisher does not reserve the name. Its first successful publication
creates the project and converts the publisher to a normal publisher. Verify
current name availability/ownership and the actual settings before publication;
do not rename the distribution automatically if ownership conflicts.

Protect the default branch, require CI, restrict workflow/tag changes to
maintainers, and restrict environment `pypi` to version tags with admin bypass
disabled. No required environment reviewers are configured. Account/environment
setup belongs to the owner. Do not store a PyPI API token.

## Release checks and publication

Complete TASK-018 and TASK-016 release checks. Keep workflow files in
`.github/workflows/`; run build/test steps from `works/`. A stable `vX.Y.Z` tag,
including `v1.0.0`, must match the package version and a commit on the protected
default branch. Release reuses the latest trusted default-branch CI run for that
exact commit, push or manual, with every required job's effective latest result
successful. Pending, failed, skipped or missing gates block publication; do not
select an older green run or rerun CI inside Release.

The build verifies wheel/sdist metadata, licenses, resources and clean installs,
then uploads exactly the tested pair. The separate publish job alone requests
OIDC permission and downloads that same run's pair. It does not check out, rebuild
or execute project code. Attestations remain enabled; existing versions are
refused, not overwritten or silently skipped. Manual dispatch stays build-only
for all versions and requires no publisher/account reads. Ordinary CI never
publishes. Create a GitHub Release only if the owner requests it.

Verify the resulting project/version and clean installation. Inspect partial
upload failures before any next action; do not delete or overwrite distributions.
See [product publishing guide](../../../works/PUBLISHING.md) for operational detail.

## References

- https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/
- https://docs.pypi.org/trusted-publishers/adding-a-publisher/
- https://docs.pypi.org/trusted-publishers/using-a-publisher/
- https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments
