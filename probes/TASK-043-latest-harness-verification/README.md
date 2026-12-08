# TASK-043 latest native verification

Source revision: `50e09fda5a7cc7dc4cb91b3ba35134971e4ea412`; exact23changed paths and
SHA256 bytes: [source receipt](source-receipt.json). No product adapter source changed.

Every npm install resolves the official registry's latest tag online, writes the
resolved exact dependency into a fresh private package/lock, checks public-registry
integrity, installs with npm ci without lifecycle scripts and verifies the actual
installed package version and executable containment. It records the resolved
version, package, platform, executable and fresh lock digests. The old committed
locks are retained as historical data; the installer does not read them.

Antigravity resolves the official GitHub latest release, requires exactly one
matching platform asset and its published SHA256 digest, downloads with the
existing finite-budget/checksum helper, and extracts exactly one regular positive-
size executable. It records the release tag, URL, archive and executable digests.
There is no release/build/size allowlist or fallback to an old URL. Standalone
fixture provisioning now takes a new private destination; the maintained fixture
instructions match that test-only invocation.

Current capsules and the shared cycle verify these actual manifest digests rather
than old release constants, committed lock hashes or binary hashes. Actual native
version output still has to match the resolved manifest in the existing isolated
version gate. Antigravity's owner receipt hashes the actual process executable.
Optional Pi clipboard binaries, when present, retain their actual integrity and
OS/CPU observations; their absence or changed bytes no longer require an obsolete
distribution. Real lifecycle, process identity, isolation, cleanup, history,
admission and incomplete-report assertions remain. Node integrity is retained.

Existing Docker build steps use --no-cache so another verification cannot reuse
an earlier latest installation layer. Exactly two workflows, their job identities,
existing platform matrix, per-adapter cases, shared cycle and release result guards
remain. Sanitized reports contain actual release and artifact observations, without
private install/lock/archive paths.

## Verification

[Verification record](verification.json): full portable suite **5063passed**, 18native
deselected, 61warnings; combined90.95% and actual branch85.6624% (85%floor).
[JUnit](portable-junit.xml), [log](portable-macos.log),
[coverage](portable-coverage.json), [CI summary](portable-summary.json).
Ruff and actionlint passed; [native selection](native-selection.json) remains complete.

Targeted tests model changed releases on successive resolutions, registry failure,
malformed latest metadata, fresh-lock integrity/version mismatch, installed-version
mismatch, missing/escaped executables, archive member substitution and changed
artifacts. Capsule tests use real hashes of data-only files, preserve refusal
before native preparation and assert truthful actual-version report projection.
They are included in the full suite. Earlier targeted run:307passed.

[Scope audit](scope-audit.json) records unchanged historical install-lock/pin bytes,
unchanged runtime/fixtures/dependencies and the preserved owner LICENSE digest.

## Metadata and limits

[Official metadata observation](official-metadata-observation.json) and the four
*-latest-metadata.json files contain read-only public npm responses. Pi's latest
entry is dist/bundle/cli.js; .bin/pi resolves the actual installed entry, with no
old path assumption. This matters to TASK-042 runtime validation separately.

The earlier read-only official Antigravity API response had the two required
platform assets and SHA256 digests. Evidence recapture returned HTTP403 rate limit
exceeded. The observation records this failure; no retry, archive download or
fallback occurred. There is no raw successful Antigravity response in this evidence.

No native harness was downloaded or executed, no owner configuration/history was
changed and no hosted CI/push/publication was performed. Metadata availability,
portable success and source integrity do not prove latest native compatibility or
managed-fleet readiness. Those native integration obligations remain TASK-044.
