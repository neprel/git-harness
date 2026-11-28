# CHANGE-007 implementation review, round 1

Reviewer: reviewer/1. Exact product: e7816038b003ef48b4cdd299ce5157aea5c7a766.
Result: return this component to developer/1 for two concrete corrections before
its bounded native oracle. TASK-013 stays work/incomplete with its original
executor/reviewer and prior findings preserved. No product files changed.

## R1 — WAL metadata read prevents subsequent cold launch (blocking)

cold.py metadata opens SQLite mode=ro without immutable mode. On a checkpointed
WAL database with no existing sidecars, that read creates -wal/-shm files. Native
uses WAL (pinned core/database/database.ts), but the new fixture uses default
rollback journaling. launch.py:67 then refuses any existing -wal, including the
sidecar just created by its own successful actual read/import verification.

Reproduction changes only the existing fixture DB to PRAGMA journal_mode=WAL
before running the executor's public candidate interruption/preview/recover-once/
launch test. Import and recovery succeed; adapter.launch then raises ValueError
"native storage needs a verified actual history read". Thus the intended cold
run route cannot proceed even after the requested actual read. Separate raw
metadata diagnostic starts with no WAL, observes WAL after metadata, and still
observes it after gc.collect. This is not evidence of an external active writer.
The connection context manager also does not close sqlite3 connections (resource
warnings observed). Do not simply ignore a possibly nonempty WAL or delete it.
Correct this metadata/plan interaction with a WAL-mode regression while retaining
pure preview, exact native identity and no direct native database writes.

## R2 — metadata lock wait exceeds the caller's history-read budget

cold.py:metadata uses sqlite3.connect(... timeout=1) and has no Budget argument.
After cold export, transfer calls it without accounting for remaining time. With
an exclusive WAL lock held by a separate real SQLite connection, actual read with
ReadHistoryRequest(timeout=0.5) takes approximately 1.15 seconds and returns5.
The provided reproduction executes actual adapter import and cold reader with the
literal fake native executable; no SQLite API or lock failure is mocked.

The selected history request must bound the database wait using its remaining
budget, as it already bounds native CLI wait. Preserve uncertain output on lock
failure. This is the existing bounded-timeout requirement, not a new interface or
architecture. Pure launch metadata should remain non-mutating as proposed.

## Independent checks and reproduction

Exact git archive snapshot: /tmp/git-harness-review-TASK-013-e781603/works.
CPython3.13.0 via uv --locked; product commands executed there. 163 focused checks
pass with --no-cov; Ruff check/format pass for18 files. An initial coverage-enabled
selection had one fake-child readiness timing failure and partial-suite coverage
below85; the same focused selection passes without coverage. This is recorded as
a test timing observation, not a product defect. No full suite/native acceptance
is asserted. Both targeted reproductions fail deterministically in the separate
run retained as reproduction.txt.

To reproduce, git archive exact product into a fresh directory; copy reproduce.py
from this directory to snapshot works/tests/unit/reviewer_cold_probe.py; then from
snapshot works run:

    uv run --locked --python 3.13 pytest -q --no-cov -s tests/unit/reviewer_cold_probe.py::test_wal_public_candidate_then_launch tests/unit/reviewer_cold_probe.py::test_cold_read_total_timeout

The fixture's fake executable and SQLite database are isolated temporary files.
No native process/provider/container or paid inference was used. All checks ended;
native resource remains clear. Owner LICENSE/AGENTS and peer changes preserved.

## Actual-run final verification clarification

Manager authorized this implementation clarification within approved CHANGE-007.
Source inspection confirms launch.interactive final synchronize uses
SyncRequest(dry_run=True) to prevent canonical/index/import mutation while checking
the final history pin, even though the command is an actual interactive run.
Propagating that flag unconditionally into ReadHistoryRequest incorrectly treats
this internal verification as public preview and refuses the required cold read.

A minimal explicit private keyword at synchronize, defaulting read-preview intent
to request.dry_run, is consistent with the approved actual-command CLI exception.
Only actual interactive final verification overrides the read intent to false.
Keep request.dry_run=True there: store.preview, no native import/materialization,
changed-result/SID rejection, unchanged pin and subsequent writer guards stay.
Carry the selected read intent through the central read function so recovery reads
also see it. Public sync --dry-run and run --print retain the default and never
initialize a cold native helper. No public flag, new operation, profile fields,
context heuristic or adapter authority is needed.

Verify an actual interactive run reaches the final read with preview=false while
the canonical writer remains a preview; separately public preview must still
refuse before any cold invocation. This is source design assessment only, not
verification of an implementation or closure of R1/R2; corrected exact source and
regressions are still due from developer/1 before native proof.
