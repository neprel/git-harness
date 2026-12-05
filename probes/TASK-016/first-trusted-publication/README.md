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
