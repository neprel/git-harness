# Owner publishing guide

The owner approved PyPI distribution/executable `git-harness`, Python package
`git_harness` and repository `neprel/git-harness`. All configured stable releases,
including initial version 1.0.0, use Trusted Publishing through `release.yml`.
The owner has added a Pending Trusted Publisher and authorized this standard
publication path. The manager coordinates the reviewed release commit and tag;
implementation work alone does not authorize tags or account changes.

## Prepare the release

Complete TASK-018 and TASK-016 checks before publication. Verify the intended
public repository, release commit, approved support claims, package name and
`works/pyproject.toml` version1.0.0. The recorded PyPI404 from2026-11-27 did not
reserve the name; verify current name availability/ownership before publication.
A Pending Trusted Publisher also does not reserve the project name.
Do not rename the distribution automatically if the name is unavailable.

Run CI and the manual build-only `release.yml` workflow. Manual dispatch cannot publish, even with tag-like refs, and does not require
a PyPI publisher or `pypi` environment setup. PRs use CI; Release has only manual
and version-tag triggers. Before building it verifies the latest trusted default-branch
CI run (push or manual) for the exact release commit, including its current attempt
and all thirteen required successful jobs. Missing, pending, failed or skipped gates
block the release; an older green run cannot bypass a newer failure. Release records
the CI run identity and does not run those test jobs again. Manual dispatch stays
build-only for every version, including 1.0.0. Its exact tested wheel and sdist
are available as artifact `distributions-COMMIT`; this is a dry run, not publication.
A version-tag run builds, tests and publishes its own exact artifact pair. Do not
rebuild or substitute files in the publish job. Verify the resulting project/version
and a clean installation after publication.

New workflows may require default-branch registration before GitHub accepts a
manual dispatch. An infrastructure PR build does not establish that registration.
No tag, release, merge, upload or account change is authorized by this guide alone.

## Trusted Publishing configuration

Protect the default branch, require complete CI,
and restrict workflow/tag changes to maintainers. Keep workflow permissions
read-only except the publishing job's OIDC permission. Create GitHub environment
`pypi` with custom deployment policy restricted to version tags (`v*`), keeping
admin bypass disabled for those restrictions. Configure no required environment
reviewers: configured releases proceed automatically after checks/build,
without another manual deployment approval. The verifier checks these existing
settings; it does not create or modify them. Do not store a PyPI API token.

For the first release, the owner configures a Pending Trusted Publisher under
their PyPI account's Publishing page. After its first successful use, PyPI creates
the project and converts it to a normal publisher without further configuration.
For an existing project, the same values appear under Manage > Publishing:

| Field | Value |
| --- | --- |
| Project | `git-harness` |
| GitHub owner | `neprel` |
| Repository | `git-harness` |
| Workflow filename | `release.yml` |
| Environment | `pypi` |

Verify actual repository/workflow values before setup. Do not push an automatic
publication tag until setup and release gates are complete. Account/environment
setup remains an owner action. The pending configuration is owner-reported;
verify that its values and the GitHub environment match before publication.

## Version-tag release behavior

An owner-controlled stable `vX.Y.Z` tag, including `v1.0.0`, triggers publication
only after successful checks and build. Prerelease publication is not configured.
Tag/package version must match; checkout must match the event SHA and belong to
the protected default branch. Existing PyPI versions are refused, never replaced
or silently skipped. Inspect partial-upload failures before choosing a new version;
do not automatically overwrite/delete distributions or enable skip-existing.

The two workflows are `ci.yml` (portable Linux/macOS Python3.11/3.12/3.13,
workflow lint, latest resolved native versions and both-OS functional gates) and
`release.yml` (completed exact-commit CI result verification, identity, build and guarded publish).
The portable Linux/macOS jobs, latest-client native foundation,
actual adapter acceptance and shared integration gates remain required for the
advertised support. The local TASK-015 strategy is twenty synthetic actual-Core/
owning-codec directions, accepted per-adapter native proofs and one all-five
Core native cycle. One cycle is not twenty native pair passes. These required
native gates and the build-only release path have hosted verification; each
release must pass its exact-commit gates. See [test guide](docs/testing.md).
Passing version-only checks or executable-reference metadata is not acceptance.

The build verifies wheel/sdist metadata, clean installs, licenses, resources and
development-code exclusions. It uploads exactly the tested distributions. The
separate publish job waits for release gates, alone requests `id-token: write`,
uses environment `pypi`, downloads only this run's artifact and calls the pinned
PyPA action with attestations and `skip-existing: false`. It does not check out,
rebuild or execute project source. Release concurrency prevents simultaneous
publication of the same tag. Ordinary CI/manual build-only never publish.
Create a GitHub Release only if requested by the owner.

## Local review and pending owner actions

From `works/`, use locked uv tests, lint/workflow validation, build and clean
artifact checks. Keep only the intended wheel/sdist pair in the verifier's input
directory; do not delete historical evidence to resolve an ambiguous dist folder.
CI reports aggregate counts/coverage and sanitized diagnostics, never native homes,
auth stores, raw transcripts or request bodies. Native verification uses private
profiles and verified OS-appropriate non-loopback denial. Verified support is
bounded by the documented native interfaces, configured modes and actual
verification reports; see
the test guide for accepted component/cycle evidence and exact-release gates.

Remaining release actions are separate from implementation completion: verify
publisher/environment/tag restrictions, accept exact-commit CI and release checks,
then use the authorized version-tag publication path and verify installation.
No account settings, publication or tag have been changed by this implementation.

References: [PyPI Pending Trusted Publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/),
[PyPI existing project publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/),
[PyPI OIDC publishing](https://docs.pypi.org/trusted-publishers/using-a-publisher/),
[GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments),
[uv GitHub Actions](https://docs.astral.sh/uv/guides/integration/github/).
