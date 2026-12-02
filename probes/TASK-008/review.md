# TASK-008 independent review, round 1

Reviewer reviewer/1, 2026-11-27. Result: rejected for correction.
Exact product: `c10da1ce215dca8f0f5e2397211ae85e2aaa0e2d`.
Submission: `f26702e`. Reviewed isolated archive `/tmp/git-harness-review-TASK-008`.
All product checks ran from its works/. Dependencies TASK-002/003 are accepted.

## R1 — opted-in empty histories cannot initialize a new first source (P2)

After checkpointing empty native session A, canonical history remains empty but
has an authoritative source entry. `checkpoint` rejects any unmapped session B
because source is non-null; `begin_import` also rejects B because there are no
canonical events. There is no explicit API to deliberately initialize B as the
first content source. A later run can start B without materialization, but its
first real message cannot then be stored. Empty or completely omitted A content
must not strand enabled history on A.

FEATURE-005 R5 permits deliberate first-source initialization and requires no
invented content when there is no history. R4 requires exact session mappings.
Provide a deliberate, explicit empty-canonical-source initialization path, retaining
A's cursor/loss mapping and no synthetic events. Ordinary unmapped histories and
nonempty divergence/replacement must continue to conflict. Document the API and
cover empty A -> deliberate empty B -> B's first real event, preserved old losses/
cursors, normal rejection without the explicit request, pending-import exclusion
and unchanged nonempty-history guards. This is an internal storage correction
within approved requirements; no public requirement change is requested.

Independent reproduction, from exact-revision works/:

```sh
uv run --locked python /PATH/TO/REPOSITORY/probes/TASK-008/review-repro.py
```

Observed:

```text
canonical events after A: 0
B first event HistoryConflict unmapped native history is not the authoritative source
B materialization HistoryConflict no canonical history to materialize
```

Developer independently confirmed the gap. TASK-006 is still investigation only;
manager confirmed the correction boundary and prioritization before implementation.
Return to original developer/1, then resubmit to original reviewer/1.

## Verification and review scope

- Independently ran 555 portable tests on macOS/Python 3.13.0: all passed,
  no skips, one native deselection; combined coverage 92.51% and actual branch
  coverage 85.86% (668/778 branches).
- Ruff check/format (75 files), workflow lint, wheel/sdist builds and 23 clean
  distribution checks pass independently.
- Inspected strict codec, stable event/payload identities, tool linkage, cursor
  provenance, projection/omission mapping, losses, size/UTC/rollback rotation,
  authoritative source policy, transaction staging/data-before-index publication,
  recovery boundary validation, aliases and read-only inspection.
- Pre-code mapping db5d8e8 is an ancestor of initial implementation 3675311.
  All four neutral reference files match pinned reference.json SHA-256 values;
  product attribution and full upstream MIT notice are present. Shared code
  contains no native transcript parser/writer or inference.
- Submitted Linux evidence pins exact revision and immutable image, with 555
  portable/106 focused passes, empty mounts/disconnected test networks and
  container cleanup. Its prior setup timeout is explicitly incomplete, preserved
  separately and not counted as success. Independent pinned Docker rerun is
  underway with separate temporary evidence; its result will be recorded separately.

No product code, root LICENSE or executor evidence was modified by this review.
No native integration/hosted/release claim is accepted. TASK-018 remains open.

## Completed independent Linux rerun

The separate Docker run completed successfully after the formal return. Exact
c10da1c snapshot/image digests match the submitted evidence; no mounts or connected
test networks; container removed. Actual Linux aarch64/Python 3.12.12: 106 focused
and all 555 portable tests pass, no skips/one native deselection, 92.42% combined
and 85.73% actual branch coverage; Ruff passes. This does not resolve R1.

Independent metadata and logs are retained as review-round1-linux-* files:
[verification](review-round1-linux-verification.json),
[commands](review-round1-linux-commands.json),
[coverage](review-round1-linux-coverage.json),
[focused](review-round1-linux-focused.log),
[portable](review-round1-linux-portable.log),
[Ruff](review-round1-linux-ruff.log), [sync](review-round1-linux-sync.log).
The submitted linux-verify.py was executed with only EVIDENCE redirected to a
separate temporary output directory. Executor evidence remains unchanged. Linux
Docker is core-runtime evidence, not native adapter or hosted-gate acceptance.
