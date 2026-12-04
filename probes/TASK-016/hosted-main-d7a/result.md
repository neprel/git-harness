# TASK-016: exact d7 normal CI FINAL FAILURE

[Run47288602456](https://github.com/neprel/git-harness/actions/runs/47288602456),
exact `d7a87018509b19b7013d57f51a37d97c44d02dc6`, attempt1, normal push:
13 jobs,11 SUCCESS and2 Native FAILURE. TASK-016 remains WORK/unaccepted.

[Assessed matrix](result.json), [original collector matrix](final-matrix.json),
[jobs](jobs.json), [artifacts](artifacts.json), [private log provenance](logs.json)
and [exact source/failure mapping](source-failure-mapping.json) retain all results.

## Passing gates

All six portable jobs pass: each Linux Python3.11/3.12/3.13 has4742 tests, each
Mac Intel Python3.11/3.12/3.13 has4748; zero failures/errors/skips. Native18 are
deselected on each OS, plus six Darwin-kernel cases on Linux. Reported branch
coverage ranges85.5769..85.7039%, above the85% gate. This is branch-only report
coverage, distinct from the earlier local total coverage90.95%.

All four pinned version jobs and workflow lint pass. The exact source-selected
functional outcomes are:

| Native selection | Linux | Mac Intel |
| --- | --- | --- |
| Codex |1 PASS31.70s|Outer runner timeout1134s; no completed test count|
| Claude |3 PASS76.05s|3 PASS306.58s|
| OpenCode |3 PASS/1 FAIL62.82s|4 PASS113.22s|
| Pi |1 PASS17.89s|1 PASS54.11s|
| Antigravity |2 PASS43.25s|2 PASS138.84s|
| One shared cycle |1 PASS54.92s|1 PASS135.13s|

Positive counts are tied to exact selected nodes and source assertions. There
are no individual success receipts. Both current cycles and Claude's three
cases on each OS have positive reports; these results do not prove a historical
failure's physical cause. Linux has12 reported tests/11 PASS/1 FAIL. Mac has11
reported completed tests, all PASS, and one Codex component timeout without a
completed test result. No invented Mac Codex assertion failure/count.

## Linux OpenCode initial readiness

Failed node: `tests/native/test_opencode.py::test_send_queue_and_retirement`.
Exact frame `send_controller.py:142` is the initial common check successful-exit
and idle predicate, before its first ordinary MESSAGE. The closed observation
is empty. Complete already-cached job log inspection confirms that the raw
AssertionError tuple containing check stdout/stderr was discarded by the
closed-fact wrapper. Return/status/reason and physical cause are unretained.
[Inspection/source pipeline](../main-d7a-linux-retained-cli-assessment.json).

The subsequently approved fixture-only readiness source66ea30d6, independently
accepted252d98d7, is absent from this run. Its source/focused acceptance does not
close the actual CI gate.

## Mac Codex outer timeout and retained boundary

The exact original [Codex report](macos-native-acceptance-all-1--macos-native-acceptance-codex.json)
has exit4, `outer_runner`, `TimeoutExpired`,1134s. It contains no test counts,
pin or Node receipt. Its bounded incomplete checkpoint is capsule
`controller_wait`, controller `cleanup`, recognized requests main6/title2/unknown0.
These are reached code points/counts, not completed operations or normal cleanup.

Exact source sets `cleanup` before iterating captured native/worker/active
Core-child identities. The next optional marker follows that loop and remaining
native observation. No controller completion/exit, per-owner/worker rows,
forced-cleanup or remaining-native result is retained in the report/log. This
does not identify a specific blocked call; optional checkpoint writes can fail.
The shared capture source uses regular TemporaryFiles and root wait, so an old
descendant pipe-EOF explanation is not established by this evidence. No Codex
fix or timeout increase is selected from these facts.

The main collector deliberately quarantined this non-regular outer/progress
schema. Its initial21-report validation result and original artifact records
remain unchanged. [Supplementary exact-source validation](outer-codex-validation.json)
checks the outer error shape and only the pure stage allowlist plus bounded
counts from exact d7 `codex_progress.py`; no producer/fixture/product import.
The594-byte member is then exported byte-for-byte. All22 exported reports now
equal their original sealed ZIP members. No payload was discarded or normalized.

## Provenance and next gate

All12 ZIP digests/member hashes/run-head bindings and13 raw log hashes/lengths
verify. Private directory `/tmp/task016-main-d7a-ci-private` is0700; each ZIP/log
is0600. The completed Linux ZIP and log are reused from verified original cache
bytes, without refetch. Native artifact IDs: Linux15819471286,
Mac15821630389; metadata/digests and all other artifact IDs are in artifacts.json.

`/tmp/task016-save-main-d7a-ci.py` saved ONCE and now immediately exits with its
FINALIZED guard. NEVER execute it again. Old39 CI/collector remain failed/finalized.
No retry, cancellation, extra Native probe, new CI, Release, tag or publication.
Owner LICENSE/AGENTS and prior acceptance/failure history remain preserved.

Original independent full assessment is required; reviewer d9222a2f separately
reports current CI NOT ACCEPTED. Manager must reconcile the Mac Codex boundary
and choose a concrete reviewed scope before another coherent head/push. Exact
current gates and later build-only Release/workflow archives/owner handoff remain
open; previous Codex acceptance stays qualified historical evidence.
