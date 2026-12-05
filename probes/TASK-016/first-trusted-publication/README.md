# Initial version through standard Trusted Publishing

Source `523803220918bdb0df45930bdf1c837a6beaf79c` implements current
FEATURE-011 R9, owner authorization recorded by manager in `63ade4a1` and TASK-016.
Four-file product delta: remove only the first-1.0.0 refusal from verifier and
workflow publish condition, exercise the same identity/settings/existing-version
checks for 1.0.0 and 1.0.1, and update works/PUBLISHING.md. Manager owns current
requirements and specification-package publishing guide; their coherent text is
included in this source. Runtime111 files unchanged. Manual dispatch is still
build-only, including tag-like refs and version1.0.0. ExactCI/ancestry/owner guards,
existing-version refusal, same-run tested artifacts, OIDC/attestations/no rebuild
and publication separation are unchanged. No dependencies or extra gates added.

Focused verification from works/:

```
uv run --locked pytest --no-cov -q tests/unit/test_ci_release.py tests/unit/test_release_ci_result.py
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked python scripts/report_ci.py --requirements
uv run --locked python scripts/check_native_acceptance.py
uv run --locked python scripts/lint_workflows.py
```

Mac163PASS1.84s; Linux163PASS1.17s; Ruff337, requirement map complete, static
Native map and checksum-pinned actionlint1.7.12 PASS. Linux exact-source snapshot
in existing ordinary image35d7afc2, networknone/init/capdropALL/UID1000/umask022/
2CPU/2GiB/pids256/read-only source, tests-root PYTHONPATH, uv locked --no-sync,
pytest cache disabled. Log `/tmp/task016-first-oidc-linux.log`; source path in
`/tmp/task016-first-oidc-location`. Container `gh-task016-first-oidc` completed
--rm; absence independently checked. Initial snapshot setup used unsupported
system-Python tar filter argument and failed BEFORE Docker/tests; corrected by
extracting trusted git archive with supported API. No test failure hidden.

No redundant full suite or local Native execution. Two new portable cases derive
next full counts4825Mac/4819Linux; Native12each unchanged. These are expected
counts, not executed full-suite results. Existing CI47515941004 is exact ae983,
not proof for this source. Original source review next, then manager-selected new
exact-commit CI. No developer push/dispatch/tag/publish/account changes. Old38b
Release FAIL remains historical, no eligible distribution pair inferred.

Pending publisher behavior checked against official documentation:
https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/
Owner-reported Pending Publisher is not an independently verified PyPI account
setting, nor a project-name reservation. First successful publication creates the
project and converts the publisher; name ownership must still be checked.

## Original independent source acceptance52380322

Reviewer/1 accepts exact523803220918bdb0df45930bdf1c837a6beaf79c source in this
focused scope, against owner-authorized currentR9/specPUBLISHING63ade4a1.
Verified EXACTfour product paths versus ae983: publishjob removes only1.0.0
exclusion; verifier removes only1.0.0 rejection; tests exercise1.0.0/1.0.1 with
matchingtag and existingversion refusal; product guide uses Pending Publisher.
All111 runtime bytes, dependencies/version and remaining workflow guards unchanged.
Manual dispatch remains build-only for tag-like refs; tagged publication requires
exactSHA latesteligibleCI/effective13success, identity/ancestry/owner guards, build/
29distributionchecks and same-run artifact. Publish remains OIDC-only/download-
only, pinnedPyPA/attestations/no checkout/rebuild/skip-existing.

Own exact gitarchive snapshot pointer/tmp/task016-review-first-publish-location,
uvlocked isolated environment:163PASS2.05s on Mac and163PASS1.05s on Linux in
existing35d7 ordinaryimage, readonlysnapshot/networknone/init/capdropALL/UID1000/
umask022/2CPU/2GiB/pids256/testrootonlyPYTHONPATH/uvlockednosync, --rm. Same focused
command above; Ruff/check+format337 PASS. No Native clients or full-suite replay.
Earlier e0d focused/full7ceb source qualifications remain unchanged; expected
4825Mac4819Linux/12Nativeeach are not executed finalsource counts.

Independent readonly GitHub configuration checks observed pypi customtagv*ONLY,
no reviewers/wait timer, adminbypassfalse; mainprotected existing13CIcontexts,
forcepush/deletefalse, enforce_adminsfalse. No reviewer settings mutation.
Primary PyPI guide linked above confirms firstuse projectcreation/conversion and
no namereservation. Actual Pending Publisher remains owner-reported accountstate,
not independently verified by public API or inferred from project absence.

No source blocker to manager selecting a coherent newhead normalCI AFTER current
ae983CI47515941004 finishes (avoid cancel-in-progress). The active ae983 run is
NOT523source proof. Standard firstpublication is owner-authorized; manualfirst
requirements in older reviews are historical/superseded. TASK016 remainsWORK
until finalexactcommit gates/artifacts/publication-result verification. Current
old38bReleaseFAIL/no pair preserved. No reviewer push/dispatch/tag/publication/
account change. OwnerLICENSE unchangedfac6b5d1 and peer changes preserved.
