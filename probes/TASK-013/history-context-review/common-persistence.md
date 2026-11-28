# Independent common opaque-context checkpoint assessment

Reviewer: reviewer/1. Exact product
`cb58947fd284ec4ae146853e02a683887096731b`; scope approved CHANGE-006.
Result: common persistence/roundtrip component verified; no correction requested.
Native origin/v2/import compatibility and full CHANGE-006/TASK-013 remain open.

Inspected source and new substantive tests in isolated exact git archive. Optional
NativeSession/SessionCheckpoint opaque strings preserve old absent fields and
omit None on disk; provided invalid checkpoint/candidate values fail parsing.
Candidate repeated result, completion and post-index crash retirement compare
context exactly. Successful promotion preserves it, and subsequent checkpoints
retain it. A changed existing nonnull context conflicts. Common code has no
OpenCode parser, extra store, public setting or LaunchRequest change.

Current selected descriptor/proof validation remains first; retained-context
ambiguity remains unchanged. Captured-directory exception is limited to reads
without enrollment, outside selected source, with exact persisted candidate or
checkpoint context. Returned cwd must be canonical absolute; harness/SID/context
round-trip is checked. Adapter still owns actual native origin/location/prefix
verification. The now-removed duplicate caller-cwd check in verify_import does
not bypass identity: read already validates it, and fresh WriteHistoryResult
still undergoes the strict target-cwd identity check before readback/persistence.
Projection/content/cursor validation and fresh inactive-import probe continue
before mapping. Reconstructed alias result reaches those checks unchanged.

New tests exercise actual common candidate recovery from an alias with one
synthetic native write, subsequent checkpoint reuse, changed context/relative cwd/
missing projection/active importer failures with state preserved, strict selected
and fresh-write cwd, missing selected proof even with saved context, old shape,
exact candidate promotion and post-index interruption mismatch. These are neutral
file-backed harness tests, not native origin verification.

Independent full macOS Python3.13 suite:1552 passed,1 deliberate native deselection,
8 SQLite resource warnings,52.82s;90.79% combined coverage. [Coverage](common-coverage.json).
Changed five source/test files pass Ruff/check-format. Commands from exact
snapshot works/:

```
uv run --locked --python 3.13 pytest
uv run --locked ruff check src/git_harness/history.py src/git_harness/session.py tests/integration/test_synchronization.py tests/unit/test_activation.py tests/unit/test_history_store.py
uv run --locked ruff format --check src/git_harness/history.py src/git_harness/session.py tests/integration/test_synchronization.py tests/unit/test_activation.py tests/unit/test_history_store.py
```

Executor Linux1552 evidence inspected, not independently rerun. Its source archive
SHA25665c6873ef7f7848e684a6a077f02470c60af44d59a251c9d12dbdca138a3b04b
independently equals `git archive cb58947 works .github/workflows`. Both snapshot
and executor exact archive exclude uncommitted native origin.py. No new native,
build or distribution campaign. No paid inference. Native replacement/projection
receipt/interrupted import proof still needs adapter implementation and independent
verification under approved scope before CHANGE-006 completion. TASK remains
assigned work/incomplete; no spec synchronization/archive or task acceptance.
All reviewer checks ended/nativeclear. No product/spec edits; owner AGENTS.md/
LICENSE and peer native-origin draft preserved.
