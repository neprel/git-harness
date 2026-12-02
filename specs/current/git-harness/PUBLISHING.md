# Owner guide: first publication and automated releases

The owner manually publishes the first release, then configures Trusted Publishing
for subsequent automatic GitHub Actions releases. Complete TASK-018 and TASK-016
release checks before publication. Agents do not upload the first release, create
tags or change account settings without explicit owner authorization. Workflow
files stay in `.github/workflows/`; build/test steps run from `works/`.

## 1. Prepare and publish the first release manually

Use the 1.0.x series, starting with 1.0.0. Verify the release commit, tests,
compatibility claims, license notices and `works/pyproject.toml` version. Run CI
and the manual build-only path of `release.yml`; this path must not publish or
need a PyPI publisher. Download the exact tested wheel and sdist from that run.
The owner uploads those artifacts to PyPI using their local publishing account.
Do not rebuild for the upload or place publishing credentials in the repository,
workflow artifacts or task records. Verify the resulting project/version and a
clean installation. No pending publisher is part of this chosen first-release
sequence. This is the owner's release plan, not a claim that PyPI requires it.

## 2. Configure Trusted Publishing after the first upload

Keep the repository public for standard hosted runners. Protect the default
branch, require CI and restrict release workflow/tag changes to maintainers.
Create the GitHub environment `pypi`, restricted to the version tags used by the
release workflow. Routine automatic releases do not require a manual environment
review. Keep workflow permissions read-only except the publishing job's OIDC
permission; do not store a PyPI API token for GitHub Actions.

After the owner controls the published project, configure its Trusted Publisher
on the project's Manage > Publishing page with these exact workflow values:

| Field | Value |
|---|---|
| PyPI project | `git-harness` |
| GitHub owner | `neprel` |
| Repository | `git-harness` |
| Workflow filename | `release.yml` |
| Environment | `pypi` |

The owner performs account/environment setup. Verify the actual repository and
workflow values before setup. Do not push an automatic-publication release tag
until configuration is complete. Resolve name ownership with the owner rather
than changing the distribution name automatically.

## 3. Subsequent automatic releases

For a subsequent 1.0.x version, an owner-controlled `vX.Y.Z` tag triggers release
checks and the build. Verify the tag/package version and protected-default-branch
commit. Only after all required gates pass, the separate publish job downloads
and uploads the exact tested wheel and sdist using Trusted Publishing/OIDC. It
does not rebuild distributions or execute project code. No manual upload or
per-release environment approval is required after setup. Pull-request CI and
manual build-only runs never publish. Create a GitHub Release only on request.

Verify the published version and clean installation. On failure, inspect the
release state before retrying; do not overwrite, delete or silently skip existing
distributions. A partial upload may require a new version. Preserve the first
manual publication as history; do not republish it through a later tag.

## References

- https://docs.pypi.org/trusted-publishers/adding-a-publisher/
- https://docs.pypi.org/trusted-publishers/using-a-publisher/
- https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments
- https://docs.astral.sh/uv/guides/integration/github/
