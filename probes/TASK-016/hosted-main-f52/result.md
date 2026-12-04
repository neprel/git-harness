# TASK-016: exact f52 normal CI FINAL FAILURE

[Run47297996500](https://github.com/neprel/git-harness/actions/runs/47297996500),
exact `f52d5afd10c098ce251c0025ef4c096c23054b79`, attempt1/normal push:
13 jobs,12 SUCCESS and one Mac Native FAILURE. TASK-016 remains WORK/unaccepted.

[Assessed result](result.json), [original collector matrix](final-matrix.json),
[jobs](jobs.json), [artifacts](artifacts.json), [private log provenance](logs.json),
[source/failure mapping](source-failure-mapping.json).

## Passing gates

All six portable jobs pass: Mac Intel each4791 tests, Linux each4785, across
Python3.11/3.12/3.13; zero failures/errors/skips. Native18 deselected on each OS,
plus six Darwin-kernel cases on Linux. Reported branch coverage85.5951..85.7039%.
All four pinned version jobs and workflow lint pass.

| Native selection | Linux | Mac Intel |
| --- | --- | --- |
| Codex |1 PASS32.35s|Outer timeout1134s; no completed test count|
| Claude |3 PASS76.73s|3 PASS280.34s|
| OpenCode |4 PASS69.04s|4 PASS115.23s|
| Pi |1 PASS18.48s|1 PASS53.20s|
| Antigravity |2 PASS43.63s|2 PASS152.18s|
| One shared cycle |1 PASS55.53s|1 PASS136.42s|

Linux has all12 required reported tests PASS. Mac has11 completed reported tests
PASS and an outer Codex component timeout. No Codex test count or assertion-failure
count is fabricated. Positive counts are qualified by exact selected nodes/source
assertions; there are no per-oracle receipts. Both cycles, Claude3 and OpenCode4
on each OS are positive. This does not establish the cause of an older failure.

## New closed Codex evidence: failure before cleanup

The original [Codex report](macos-native-acceptance-all-1--macos-native-acceptance-codex.json)
has outer_runner/exit4/TimeoutExpired1134s, no completed test counts or pin/Node
receipt. Its existing incomplete controller checkpoint now retains:

- Original result before cleanup: failed, AssertionError.
- Exact f52 frames: controller.py677 `a.finish()`, then403 `finish`.
- Counts at that checkpoint: views1, commands6, known_native2, known_workers1,
  forced_cleanup0. The zero is before cleanup, not a normal-cleanup receipt.
- Recognized provider requests: main4/title1/unknown0.

Exact source403 is `assert self.state["exit"] == expected`. The caller677 is
first-view `a.finish()` with expected default0, after the first four marked-turn
completion wait and explicit sync, before cold-read/resume/new-b/imported-c work.
The close loop has an existing35s cap. Actual stored exit is unretained: it could
be None after no observed status by the close end, or a nonzero observed exit.
The complete already-cached Mac job log has no raw controller state/error tuple
or traceback from which to recover it; inspection counts are in the mapping.

Because403 raises, the subsequent owner/TUI absence assertion and timer-closing
diagnostic branch were not executed in that finish call. The main failure thus
precedes cleanup. The separate outer timeout still has last retained capsule
controller_wait/controller cleanup; no exact blocking cleanup call or normal
cleanup/root completion is proved. No `/quit`/Enter/PTY behavior, actual exit,
timeout inflation or code fix is inferred from these limited fields.

The older d7 report retained main6/title2 and no prior state. This new first-a
failure must not be retroactively assigned to that older run merely because
both have the same outer timeout/stage. All previous evidence remains preserved.

## Once-only provenance and validation

The fresh collector saved once and self-FINALIZED:
`/tmp/task016-save-main-f52-ci.py` must NEVER execute again. Old39 and d7 collectors
remain finalized. All12 ZIPs/13 raw logs have verified digests/lengths and0600
mode under `/tmp/task016-main-f52-ci-private`0700. All22 exported JSON files equal
their original sealed ZIP members, with no normalization or discarded fields.

Every closed report validates, including the actual new Codex prior. Its decoder
was compiled from exact f52 `closed_controller_details` AST with only re/builtins;
stage allowlist from exact source assignment. No producer/writer/recover/fixture/
product imports. Prior is always incomplete, never a positive test or waived gate.
Source schemas/hashes and required counts are in source-schema.json.

Native artifacts: Linux15822333781, ZIP3592 bytes, SHA256
`47c4c2e98346c26aa73e424f5eab83bb0346528696b0cd0331f8f7d52f19d831`;
Mac15824996214, ZIP3686 bytes, SHA256
`a4ba81b8969b880ec9216a9086063e4e7465bf19d5d2644bd7898032ffe0f5fb`.

Original independent exact-gate assessment is next. Manager selects a concrete
source/evidence scope for first-view close and the separate cleanup boundary
before another reviewed head. No new Native probe/retry, cancellation, push,
manual CI duplicate or Release was issued by developer. Owner LICENSE/AGENTS
remain preserved; exact current Native/release archive/owner handoff gates stay
open. The diagnostic preserved a real earlier failure; it did not fix the timeout.
