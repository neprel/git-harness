# TASK-009 independent review, round 1

Reviewer reviewer/1, 2026-11-27. Result: rejected for correction.
Exact product: `8bd0f11958464f95a91f00b4080e8e15f379eedf`; submission `f2d33b9`.
Reviewed isolated archive `/tmp/git-harness-review-TASK-009`; product checks run
from its works/. Dependencies TASK-004/008 are accepted in done/.

## Required corrections

1. **R1, stale local proof bypasses fresh native handoff verification (P1).**
   `session.register` enters its old-adapter probe only for local `alive is None`.
   If a valid old process proof is dead/stale (`alive is False`), a cross-harness
   run/init handoff publishes the new registration without probing the old native
   session. The old native server can become reachable after run's preflight.
   `launch.guard` itself correctly documents that a dead local process does not
   exclude a reachable native server/writer. Init must apply that rule too.
   Reproduction uses a real dead owner, successful offline preflight, a real new
   child and valid launch intent; the old adapter then reports active, but init
   replaces alpha with beta with zero fresh old-adapter calls. FEATURE-002 R3/R4
   and the coordinated handoff contract require refusing live/unknown ownership.
   Freshly probe through the old harness's own adapter under the target mutation
   lock for valid run handoffs even with stale/dead local proof. Retain intent
   lifetime/descriptor/process rechecks and fail closed on unknown/error/unsupported.
   Cover inactive success and became-active/unknown after preflight; preserve the
   old descriptor on refusal. Developer independently confirmed this gap.
2. **R2, missing registration bypasses the recorded source's activity guard (P1).**
   After canonical alpha/A history is enabled, remove agent.json and make alpha/A
   active. `launch.prepare(..., harness='beta', preview=False)` materializes a new
   beta session and returns its launch plan despite the active authoritative source.
   Guard examines only the descriptor and destination, so absent descriptor means
   the canonical source is never activity-probed. FEATURE-005 R5 forbids switching
   while another writer is active. Include the recorded authoritative history source
   in run's ownership/activity preflight even without a registration; refuse active,
   unknown, unsupported or failed proof before destination writes or launch. Preserve
   read-only --print behavior and allow verified inactive restoration. Add absent-
   descriptor/source-active and source-unknown regressions, plus inactive success.

Independent reproduction uses only synthetic adapters and disposable Python
children, no native harness/provider/inference:

```sh
# From exact product works/:
uv run --locked python /PATH/TO/REPOSITORY/probes/TASK-009/review-repro.py
```

Observed:

```text
R1 replacement: beta fresh old probes: 0
R2 prepared: beta writes: 1 old active: True
```

Return to original developer/1; manager coordinates the safe TASK-010 boundary.
Keep the original requirements, task IDs/dependencies and review history. Return
corrected work to original reviewer/1. No new specification scope is requested.

## Independent verification

macOS/Python 3.13.0: all 680 portable tests passed, no skips/one native deselection.
Actual branch coverage 86.96%; separate report_ci.py JUnit/coverage gate passed.
Ruff check/format (86 files), requirement-map check, workflow lint, wheel/sdist
builds and all 23 clean distribution checks pass. No current TASK-010 WIP was used.
Inspected shared synchronization/preview, candidate readback/recovery, exact
cursor/projection and loss handling, missing-history policy, command boundaries,
launch serialization/lifetime/env and existing handoff proof tests. Shared code
contains no native parser or guessed native variable names. Native support remains
explicitly unsupported. Root LICENSE and product files were not changed by review.

The submitted Docker evidence pins exact product/image and has no mounts or test
networks, with 680 passes and container removal. A separate independent exact-
snapshot Docker rerun is in progress; results will be retained separately and do
not resolve either reproduced guard defect. TASK-018/native gates remain open.

## Completed independent Linux rerun

The isolated pinned-image rerun completed successfully: 680 portable tests on
Linux aarch64/Python 3.12.12, zero skips/one native deselection; actual branch
coverage 86.86%, combined coverage 92.47%; Ruff passes. Exact image and Git snapshot
digests match executor evidence. No mounts or connected test networks; container
removal is confirmed. This leaves R1/R2 unchanged.

Retained separately as review-round1-linux-*:
[verification](review-round1-linux-verification.json),
[commands](review-round1-linux-commands.json),
[coverage](review-round1-linux-coverage.json),
[portable](review-round1-linux-portable.log),
[Ruff](review-round1-linux-ruff.log), [sync](review-round1-linux-sync.log).
Only EVIDENCE was redirected when rerunning the submitted Docker driver; no
executor evidence or product code was changed. The saved independent reproduction
script resolves the repository-only test helper from the documented works/ cwd;
both findings reproduce through that script after correcting its import path.
