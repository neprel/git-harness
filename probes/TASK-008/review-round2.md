# TASK-008 independent review, round 2

Reviewer reviewer/1, 2026-11-27. Result: accepted.
Exact corrected product: `f817599bdb072bcf2c7820c1e14b15df065a389f`.
Reviewed isolated archive `/tmp/git-harness-review-TASK-008-round2`, with all
product checks from works/. Original mapping, source evidence and round 1 review
remain preserved. Dependencies TASK-002/003 are accepted in done/.

## Correction verified

The explicit strict-boolean initialize_source option permits deliberate first
source selection only while canonical event count is zero. I independently ran
the documented API sequence with an omitted-only A checkpoint and its loss count:

```text
ordinary unmapped B: conflict
explicit empty B: no invented events; A cursor/losses retained
B first real event: one canonical event
nonempty first-source replacement: conflict
```

Inspected the correction and seven new regression cases. Exact cursor checks,
pending-import exclusion, prior source/session mappings and omission counters
remain intact. After B adds actual content, A cannot independently extend its
older boundary. Ordinary unmapped sessions still conflict; explicit first-source
initialization cannot replace nonempty history. No serialized schema/default
or native-format behavior changed. Documentation describes the deliberate API
needed by future sync/run orchestration. R1 is resolved.

## Acceptance

All task criteria pass. Round 1 inspection and rerun establish strict neutral
serialization, stable identities without text-equality deduplication, preserved
repeated text and completed tools/images/compaction, exact cursor/projection
boundaries, retained content-free losses, 256K/override/date/oversized/numeric
rotation and rollback rejection, data-before-index durable transactions and
recovery-or-conflict without unknown-tail truncation. Shared history contains no
native format parser/writer, pruning, compression or LLM call. Pinned neutral
reference attribution/license and pre-implementation mapping were verified in
round 1. No further blocking defect found.

## Independent verification

macOS/Python 3.13.0, exact corrected snapshot:

- Locked uv sync: passed.
- Full portable suite: 562 passed, no skips, one native deselection; 92.62%
  combined coverage and 86.19% actual branch coverage (674/782).
- Ruff check and format: passed, 75 files formatted. Workflow lint: passed.
- Wheel/sdist builds and 23 clean distribution checks: passed. Independently
  compared the wheel with all 34 product Python source files: exact byte matches.
- Independent documented API reproduction passes as above, in addition to the
  full fault/recovery/cursor/rotation regressions.

Commands were the locked uv commands recorded in round 1, plus the documented
checkpoint API sequence. No shared-checkout product WIP was used for tests.

Independently reran round2/linux-verify.py with only EVIDENCE redirected to a
separate temporary review directory. Setup completed within its bounded budget;
no timeout or incomplete run was counted as a pass. Exact Git source snapshot:
`c62cad054fb631da58c06439759f22e728ac1473777fe7c209b0e530ab910330`.
Pinned image:
`ghcr.io/astral-sh/uv@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58`.
Both digests match the submitted correction evidence.

Actual Linux aarch64/Python 3.12.12 on the recorded OrbStack kernel:

- 113 focused history tests and all 562 portable tests pass, no skips,
  one native deselection; 92.53% combined and 86.06% actual branch coverage.
- Ruff passes; container has no host mounts or connected test networks.
  Locked setup alone used bridge networking. Container removal is confirmed.
- Metadata/logs retained separately, without overwriting executor evidence:
  [verification](review-round2-linux-verification.json),
  [commands](review-round2-linux-commands.json),
  [coverage](review-round2-linux-coverage.json),
  [focused](review-round2-linux-focused.log),
  [portable](review-round2-linux-portable.log),
  [Ruff](review-round2-linux-ruff.log), [sync](review-round2-linux-sync.log).

Move TASK-008 to tasks/done/developer/. Acceptance covers canonical storage APIs;
sync/run orchestration and native parsing/materialization/resume remain later
tasks. Docker evidence does not replace hosted CI, other architectures/platforms
or native gates. TASK-018 remains open. No release/publication is approved.
Root LICENSE and product code were not modified during review.
