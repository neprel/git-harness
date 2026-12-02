# TASK-018 whole-task acceptance — reviewer/1

ACCEPT exact tested product/workflow head
ac9ce28e4f47d213fde672e05d537b47077e2880. All acceptance criteria are verified.
TASK-017 is accepted in done. Earlier independent component/source reviews and
findings remain preserved. No previous failed run is changed into a success.

| Acceptance criterion | Independent evidence |
|---|---|
| Locked Linux/macOS Python3.11/3.12/3.13 CI, lint, branch floor and package smoke | CI46823880731+PR46823880734+manual46825344541 SUCCESS;18 portable reports3472PASS each/no failure-error-skip, actual branch coverage minimum85.078534%;3 lint jobs pass. Prior source-floor tests and current29 release controls pass. |
| Pinned isolated native mock tests | CI and manual each11PASS across six fresh cases, including ONE shared all-five Core cycle each;12 foundation jobs pass across3 runs. Exact native report pins, run/head/digest and saved JSON bytes verified. No version-only substitution or twenty-pair claim. |
| Failure/skip reporting and sanitized artifacts | Independent report/isolation controls, reviewed run_native/report_ci schema/gates and current workflow syntax checks; current reports have no failures/errors/skips; actual artifact members contain only sanitized JSON or the two distributions. Historical failure diagnostics remain qualified. |
| Release identity, gates, contents and build-only nonpublication | Exact-head workflow_dispatch manual SUCCESS; build depends on portable/foundation/identity/native; build29 clean checks verified from private job log and independently reproduced on the downloaded exact wheel/sdist. Publish SKIPPED. Tag/version/checkout/default-branch/existing-version controls pass. |
| First manual upload, then separate automatic Trusted Publishing | Reviewed specification and both publishing guides agree. v1.0.0 automatic publication refused; manual/PR cannot publish. Subsequent tag job alone has OIDC, pypi environment, exact-run artifact download, pinned official PyPA action, attestations and no rebuild/checkout/project execution/token/skip-existing. No per-release environment-review requirement is introduced. Pending owner setup/upload is separate from implementation acceptance. |
| Action/uv pins, syntax and real build-only path; no tag/publication | All actions have reviewed full SHA pins; uv0.13.0 pinned; reusable workflow syntax/map checks pass. Current29 release-control tests pass. Successful exact manual path and publish SKIP independently verified. No tag/upload/account action was performed. |

[Pre-manual evidence](review-pre-manual-evidence.json) independently verifies all13
CI/PR artifact ZIP digests and report bytes, exact heads and PR merge250e660a full
tree28212f89 equal to rawac9. All works/workflow files remain byte-identical to
independently reviewedb961611b;179 independent focused source/isolation controls,
Ruff299, requirement map and workflow lint apply. Current3472 full-suite raw
JUnit and4551/5348 branches85.097% were independently recomputed earlier; this
review does not claim another complete portable-suite execution.

[Manual artifact evidence](review-final-artifacts.json) independently downloaded
all8 artifacts and verified live head/run/digest plus six native and six portable
report byte matches. Manual native artifact15578146995 ZIP SHA
7a7437be33218106f5a114c7ef3e7571057cdb3a6980c7d93e66bee4feeb37d9.
This gives22 actual native passes across two successful runs, not twenty native
pair routes. The existing Antigravity qualification remains Native7 canonical
records/Core-loss equality with three displayed trigger responses absent from
native persistence; no lossless display-history claim. Oldef08 worker exit form
and6ed raw-reply timeout cause remain UNKNOWN.

[Distribution artifact15577708656](https://github.com/neprel/git-harness/actions/runs/46825344541/artifacts/15577708656)
is the exact tested owner input, expires2026-12-16T06:39:07Z. ZIP SHA256
cb76e5069bb28f3f8f24812c81e522b0488b4ec3f47b66ccbf2cd47cdb0832d1.

| File | SHA256 |
|---|---|
| git_harness-1.0.0-py3-none-any.whl |237d698b9620bb40e7c28e793aaaf4d4a2a8ac018336a8df1c20c514c60f6083|
| git_harness-1.0.0.tar.gz |e88fb32e475031c0769cbd56aaf0e2af548e0cea4fcf460634c9bfc9a09eb3a3|

[Source comparison](review-distribution-source.json) verifies111 wheel runtime
files and128 sdist source files byte-for-byte against exactac9, metadata,
console entry point, TypeScript resources, license/third-party notices and
development-directory exclusions. [Hosted29 clean checks](review-build-verification.json)
are extracted without exporting raw logs. [Independent29 clean checks](review-clean-distributions.log)
use these independently downloaded files, copied to the isolated source snapshot's
works/dist, with uv and clean temporary environments; no replacement distribution
was built. [Independent29 release controls](review-release-controls.log) pass0.39s.
[Actual members](review-artifact-members.json) confirm no raw homes/transcripts.

Reproduce from works with uv run --locked and the two review_verify_*.py scripts;
run verify_distribution.py against exactly the downloaded pair (no uv build).
The source-comparison helper uses the private location pointer produced by the
final-artifact verification script. Tests used the isolatedb961 snapshot, identical
to ac9 for all works/workflow files. Source code, owner AGENTS.md/LICENSE edits and
peer files are preserved. No reviewer coding client/model invocation, dispatch,
retry, cancellation, tag, publication, repository/account settings change or product edit.
Owner first publication and later environment/Trusted Publisher setup remain
separate authorized owner actions; TASK-016 may now use this accepted evidence.
