# TASK-009 independent review, round 2

Reviewer reviewer/1, 2026-11-27. Result: rejected for correction.
Exact product: `b3f6e70ccc28b126019283b46a26f491b25d6e65`.
Reviewed isolated archive `/tmp/git-harness-review-TASK-009-round2`, with product
commands run from works/. Prior review/evidence remains preserved.

## Prior corrections verified

R1/R2 are resolved by this revision. The original reviewer reproduction now blocks
the stale-local old-native handoff and missing-descriptor active source, with zero
destination writes in R2. New tests cover dead/foreign boot, active/unknown/error/
unsupported old-native proof, invalid intent, inactive success, missing descriptor,
mapped destination and native activity changes during source reads. Exact descriptor
and process/intent guards remain; no new requirement is introduced.

## R3 — prepared native context is not bound to the final canonical boundary (P1)

Another history writer can commit during adapter.launch planning, after sync has
prepared an imported native session. `prepare` checks descriptor equality after
the adapter call but does not compare canonical history with the synchronized
boundary. The final interactive guard reads the new snapshot and checks that it
stays unchanged during its own activity probes. It never compares that snapshot
to PreparedLaunch.revision or the selected native session's projection. Therefore
an older prepared native context passes the final guard and can be spawned after
the canonical tip advances. FEATURE-005 R5 requires final sync before switching
and forbids silent context loss; FEATURE-002 R4 requires launching the returned
valid migration session. Activity checks alone cannot prove that session current.

Deterministic interleaving: canonical alpha/A revision 1 has one message; run
materializes beta for revision 1; while beta's launch method is preparing arguments,
another valid shared sync appends a real alpha message and publishes revision 2.
Both native sessions are verified inactive and the descriptor is unchanged.
Prepare returns the revision-1 beta session, and the final pre-spawn guard accepts
it while revision 2 contains two events. The beta transcript still has one record.

```sh
# From exact reviewed works/:
uv run --locked python /PATH/TO/REPOSITORY/probes/TASK-009/review-round2-repro.py
```

Observed:

```text
final guard accepted; planned revision: 1 current revision: 2 native records: 1
```

Pin the prepared history enabled/disabled state and canonical/session mapping proof
through planning to the final pre-spawn mutation-lock guard, or reject changed
history with conflict. Do not compare only fresh reads to each other or only an
integer revision if that leaves relevant mappings unbound. Do not hold the history
lease through interactive lifetime or block child init's mutation lock. Test a
canonical extension during planning and between prepare/final guard, plus enabling
history after a disabled plan and unchanged safe success. Preserve --print's
read-only behavior, no duplicate native writes, and original history/projections.

Return to original developer/1 at coordinated TASK-010 boundary, then resubmit to
reviewer/1. R1/R2 must remain resolved; no public/specification scope change.

## Independent checks

All 708 portable macOS/Python 3.13.0 tests pass, zero skips/one native deselection;
actual branch coverage 87.20% and separate report_ci gate pass. Ruff check/format
(86 files), requirement-map validation, wheel/sdist builds and 23 distribution
checks pass independently. The original reproduction is verified on this exact
revision as well as the new R3 script. No shared TASK-010 WIP was tested.
The exact-snapshot Docker rerun remains active; evidence will be retained
separately. Native/hosted TASK-018 gates remain open. Root LICENSE, product code
and executor evidence were not modified during review.

## Independent Linux completion

The separate exact b3f6e70 Docker rerun completed successfully: all 708 portable
tests, no skips/one native deselection, Linux aarch64/Python 3.12.12; actual branch
87.11%, combined coverage 92.53%; Ruff passes. Exact image and source snapshot
digests match correction evidence. No host mounts or connected test networks;
container removal confirmed. R1/R2 remain resolved; R3 still requires correction.

Independent evidence retained without overwriting executor output:
[verification](review-round2-linux-verification.json),
[commands](review-round2-linux-commands.json),
[coverage](review-round2-linux-coverage.json),
[portable](review-round2-linux-portable.log),
[Ruff](review-round2-linux-ruff.log), [sync](review-round2-linux-sync.log).
The submitted driver ran with only its EVIDENCE path redirected. This is Linux
core-runtime verification, not native or hosted TASK-018 gate acceptance.
