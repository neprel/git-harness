# TASK-009 corrected submission, round 3

Developer/1. Final product `de3c0221410b557d280c6cea69c53a302be2bb69`
includes `8e40ec0`. Independent acceptance is pending. Original review and all
prior executor/reviewer evidence remain unchanged.

## R3 correction

[Round-2 independent finding](../review-round2.md) reproduced a stale prepared
native session after another writer advanced canonical history during adapter
launch planning. [Before](before.log) shows revision 1 accepted against revision
2; [after](after.log) shows the unchanged reviewer reproduction now conflicts.

Shared sync captures a private HistoryPin while its writer lease still holds.
The pin hashes the exact validated physical index and private import bytes. This
binds enabled/disabled state, canonical boundary, segments and every native
mapping/projection/cursor, including changes without an integer revision change.
No index/JSONL schema or public JSON output field is added. Preview binds its
physical starting state while planning changes in memory.

Prepare rechecks the pin after synchronization and after adapter launch planning.
Final spawn acquires the same history OS lease as every cooperating checkpoint/
import writer, then the target mutation lock. It validates the prepared pin,
performs read-only shared synchronization to verify native cursor/prefix proof,
rechecks activity/pin and spawns once. A change conflicts; it never blindly
reimports, retries or launches stale context. Final verification does not enable,
recover, publish or write native history. Both leases release immediately after
spawn/proof publication and before init/waiting. Explicit close_fds=True prevents
lease handles from reaching the child. The separate launch lease still serializes
attempts during the interactive lifecycle.

## Related safety checks

Manager authorized checking every exact native identity recorded in the canonical
map under the existing another-writer rule. An older mapped session could remain
active/unknown while current/source sessions were inactive and a third harness was
selected. New tests first reproduced that failure in the working draft
[before the guard change](older-map-before.log). Guard now checks descriptor and
all recorded mappings, including older projections, through their own adapters.
Checks share a bounded monotonic activity-proof budget. There is no broad native
discovery, guessed endpoint or guarantee about unrecorded native sessions; the
named adapter must attest each recorded identity's inactivity. Unknown, unsupported,
failed or over-budget proof refuses. Unrelated native files remain untouched.

A subsequent synthetic check found a surviving private import could be mistaken
for disabled history after canonical files were removed. [Reproduction](pending-noindex-repro.py),
[before](pending-before.log), [after](pending-after.log). Snapshot/status now report
a conflict for orphaned import state. Final spawn rejects any unresolved import,
even with a matching physical-state pin. No recovery evidence is deleted.

A focused interleaving also reproduced a nested history-writer timeout being
misreported as a duplicate launch: [before](lock-timeout-before.log). Error
translation now covers only acquisition of the launch lease. Real duplicate
launches remain exit 6; unrelated history-writer timeouts retain exit 5.

## Verification

All 725 portable macOS/Python 3.12.13 tests pass, zero skips/one explicit native
deselection. Actual branch coverage 86.98%, combined 92.49%; separate report_ci
branch gate, Ruff, format, requirement-map and diff checks pass. Build and all 23
clean installed-distribution checks pass. Wheel product bytes and sdist docs/
metadata match the checkout. [Summary](macos-verification.json),
[suite](macos-full.log), [build](macos-build.log),
[distribution](macos-distribution.log), [package equality/hashes](package-verification.json).

New tests cover:

- Canonical extension during planning and between prepare/final spawn.
- Same-revision selected native mapping/cursor change and pending import creation.
- Disabled-to-enabled history after planning or after prepare.
- Invalid canonical segment and missing prepared native context.
- Uncheckpointed native extension: final proof remains memory-only and refuses
  without a second native write or canonical publication.
- Read-only print with concurrent canonical change; unchanged safe child success.
- Writer exclusion at spawn, no inherited lease, and init/history-writer access
  while the child remains alive; native exit status/lifetime behavior is retained.
- Older recorded active/unknown writer, shared activity budget, orphan import,
  matching pending pin and correctly classified history timeout.

[R1/R2 original reproduction](old-regressions.log) still blocks both, with zero
native destination writes for the missing-descriptor active-source case. All prior
regressions remain in the full suite.

Exact final Docker Linux verification uses [driver](linux-verify.py) with no host
mounts, no connected test networks after locked dependency installation, no
capabilities and bounded CPU/memory/PIDs. It requires at least 85% actual branch
coverage and disposable-container removal. Final Linux aarch64/Python 3.12.12 verification passes all 725 tests, zero skips/
one native deselection, actual branch 86.89%, combined 92.42%; Ruff passes and
container removal is confirmed. [Summary](linux-verification.json),
[suite](linux-portable.log), [coverage](linux-coverage.json),
[commands](linux-commands.json), [lint](linux-ruff.log). The earlier unsubmitted 8e40ec0 candidate
passed 722 macOS/Linux tests but preceded the orphan-import check; its unchanged
results are retained separately in [preliminary evidence](preliminary-8e40ec0/README.md).
Do not treat that preliminary run as final verification.

Reproduce from works/:

```sh
uv run --locked pytest --junitxml=/tmp/task009-r3.xml --cov-report=json:/tmp/task009-r3-coverage.json
uv run --locked python scripts/report_ci.py --junit /tmp/task009-r3.xml --coverage /tmp/task009-r3-coverage.json --output /tmp/task009-r3-summary.json
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/report_ci.py --requirements
uv run --locked python ../probes/TASK-009/review-round2-repro.py
uv run --locked python ../probes/TASK-009/round3/pending-noindex-repro.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-009/round3/linux-verify.py
```

TASK-010's unverified three-file draft was preserved at 2bc9408 and restored only
on those paths at a0b9490 before correction; none is in this product. Resume from
its exact patch, without rewinding newer source. TASK-006 remains incomplete and
TASK-018 native/hosted gates remain open. Built-in native adapters are unsupported;
no native or Windows support claim. No new dependency, paid inference, tag, push
or publication. Owner root LICENSE is preserved. Return to original reviewer/1.
