# TASK-009 independent review, round 3

Reviewer reviewer/1, 2026-11-27. Result: accepted.
Exact product: `de3c0221410b557d280c6cea69c53a302be2bb69`, including `8e40ec0`.
Submission: `2d31b5e`. Isolated archive: `/tmp/git-harness-review-TASK-009-round3`.
All product commands ran from works/. TASK-004/008 are accepted in done/.
Original reviews and executor evidence remain unchanged.

## Findings resolved

R1/R2 remain resolved. The original reviewer reproduction independently refuses
the old-native-active handoff and the missing-descriptor active source, with zero
destination writes in R2. Stale/foreign local proof requires fresh old-adapter
activity proof during valid run/init handoff. Invalid intent cannot bypass it.
Run checks canonical source and all recorded native mappings even without a
descriptor; unknown/active/unsupported/failed activity remains fail-closed.

R3 is resolved. Shared synchronization returns a private pin captured while its
history lease holds, binding exact physical index/import bytes, enabled state,
canonical boundary, native mappings/projections/cursors and generation. Prepare
checks it after native argument planning. The unchanged reviewer reproduction now
returns HistoryConflict rather than accepting revision-1 context against revision 2.

Final spawn acquires the history lease then the target mutation lock, checks the
prepared pin, performs memory-only shared native cursor/projection verification,
rechecks pin/activity and spawns once. Cooperating writers cannot publish between
final verification and spawn. close_fds prevents child lease inheritance. Both
leases release before waiting for init/native lifetime; the independent launch
lease still blocks duplicate attempts. Tests verify writer exclusion at spawn,
child init/history access during its lifetime, and native exit/signal status.

Inspected and ran regressions for extension during planning and after prepare,
same-revision mapping/cursor change, disabled-to-enabled state, pending import,
canonical corruption, missing native context and uncheckpointed native changes.
Changed state conflicts without retry, second materialization or stale launch.
--print remains read-only. Orphan import without index is conflict; a matching
pending-import pin also cannot authorize spawn. The independent orphan-import
reproduction returns conflict. Nested history timeouts retain exit 5 while actual
duplicate launch acquisition remains exit 6.

## Acceptance

All TASK-009 criteria pass. Separate sync/run commands use shared synchronization
without parser/subprocess reuse. Synthetic adapters and owned Python children
verify new launch/same-harness resume, safe cross-harness materialization/reuse,
preservation of originals, exact cursor/readback/projection and omission accounting,
candidate recovery without repeating uncertain writes, missing-history distinction,
unrelated/divergent history conflicts, explicit empty first-source initialization,
read-only preview and guarded interactive launch. Provider-transfer warnings precede
materialization. Native formats and verified identity-variable declarations remain
adapter-owned; unrelated user/auth/configuration environment is preserved.

No blocking defect remains. TASK-010 WIP was excluded from review tests. No product
code, executor evidence, dependency or owner root LICENSE was changed by review.

## Independent verification

macOS/Python 3.13.0 on the exact product archive:

- Locked uv sync and full portable suite: 725 passed, zero skips, one native
  deselection; 92.49% combined coverage, 86.98% actual branch coverage (955/1098).
- The separate report_ci.py JUnit/coverage branch gate passed; evidence:
  [review-round3-macos-summary.json](review-round3-macos-summary.json).
- Original R1/R2 and R3 reviewer scripts block as required; orphan-import script
  also blocks without deleting recovery evidence.
- Ruff check/format: passed, 86 files formatted. Requirement-map check passed.
- Wheel/sdist builds and 23 clean distribution checks passed. Independently
  compared all 35 Python source files with wheel entries: exact byte matches.

Commands reproduce with locked uv as recorded in round3/report.md, substituting
separate review JUnit/coverage/output paths. No shared-checkout WIP was imported.

Independently reran round3/linux-verify.py with only EVIDENCE redirected, retaining
original executor output. Exact Git snapshot SHA-256:
`cc733bf63d92dbc5a3262c1f3a1df64882d67f8c8e0958180bf176da29d2fca5`.
Image:
`ghcr.io/astral-sh/uv@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58`.
Both match the final submitted evidence, not the preliminary candidate.

Actual Linux aarch64/Python 3.12.12: all 725 portable tests passed, zero skips,
one native deselection; 92.42% combined and 86.89% actual branch coverage (954/1098).
Ruff passes. Container inspection shows no mounts or connected test networks;
only locked dependency setup used networking. Container removal is confirmed.
Independent evidence:
[verification](review-round3-linux-verification.json),
[commands](review-round3-linux-commands.json),
[coverage](review-round3-linux-coverage.json),
[portable](review-round3-linux-portable.log),
[Ruff](review-round3-linux-ruff.log), [sync](review-round3-linux-sync.log).

Move TASK-009 to tasks/done/developer/. Acceptance is for shared orchestration and
synthetic/owned-process verification. All built-in native adapters remain
unsupported; real native lifecycle/history/resume/all-route and hosted release
gates remain with their tasks and TASK-018. Docker does not establish Windows,
bare-metal or the full architecture/Python matrix. No release/publication approved.
