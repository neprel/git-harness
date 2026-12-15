# TASK050 source commit and fresh unreleased1.0.3 pair

Developer/1. Source commit `5291b9bbdee0f0cfb4348e9ebd2a708ccfc0be04` parent2332dcd5, canonical440 `70a11c02acb77d82000119ce312dd18d937d9208a040e9b4c4214662f62645cd`. Exactly8 reviewed source paths committed; no specs/task/probe/root owner overlays were staged. All440 commit and working-tree bytes match the reviewed freeze. Index window released immediately after receipt; index remains empty and source worktree clean. Root LICENSE preserved. See backend-reader-source-commit.json and commit-output.

Fresh wheel/sdist1.0.3 built with unchanged `uv build`, no version/dependency/source edits. Only the fresh pair is at works/dist root. Prior1.0.3 pair moved unchanged to works/dist/task050-prior-1.0.3-backend-sink; prior1.0.2 pair in task050-prior-artifacts remains byte-identical. Relocation and original hashes are in backend-package-prior-artifacts.json; earlier evidence files were not rewritten.

| Artifact | Bytes | SHA256 |
|---|---:|---|
| wheel | 326436 | ca2ff479714f453b8c97a075626ca73c134a46f10fc02b9ca060e1826868342a |
| sdist | 337392 | f271ac5cb470f758dcf3fc5d2abfd606ad27ecdabf9d9f5c732fa803da64e108 |

Existing verify_distribution.py **29 checks PASS** against exactly this pair, including clean installs, CLI/git entrypoints, guarded installed invocation, packaged resources/notices, runtime-only dependency checks, existing installed interface/config/invocation tests, isolated uvx and uv tool install under disposable HOME. No owner tool installation, host Native or inference. Exact standard build/distribution commands and logs are preserved.

Both archives contain all112 runtime .py/.ts files with source-exact hashes. The sdist17 documentation/metadata files (including updated CLI, notices/license, pyproject/lock) match current source. Wheel license/notices are source-exact. Two additional clean disposable installs, wheel and sdist, verify every112 installed file against the same source manifest, noneditable site-packages origin, both TS resources and exact console entrypoint/version. Those6 ordinary uv/Python commands and results are in backend-package-installed.json. Initial read-only static audit accidentally selected system Python3.9 without tomllib; corrected to uv-controlled Python, with no archive rebuild/source change and no distribution test failure.

All583 prior entries across25 immutable evidence packets verified. Historical artifacts are preserved; new artifacts have fresh hashes and their own exact-source qualification. No Native rerun: the ONLY actual Linux test remains3b7a3d89/1PASS34.534s with original PARTIAL4-row trace, while corrected70a11c02 reader has separately reviewed16-row retained replay. Runtime bytes match that Native payload, but this package verification is not actual Native execution against the rebuilt pair or macOS. Actual Mac hook cause and hosted blocker remain unknown/open. No false completed=exit0, slot mapping or formal acceptance claim.

WORK. Exact source commit/index receipt and package evidence ready for SAMEreviewer. No push/hostedCI/publication, owner config/install/session action or new Native/model test. Only later manager sequencing can authorize subsequent release/hosted actions.
