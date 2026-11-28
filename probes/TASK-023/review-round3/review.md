# TASK-023 independent review, round 3

Reviewer: reviewer/1, restarted thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Product `c9fedd342973fe65fc2dd915c53df9fe45643b79`, evidence `44a7ba3`.
Verdict: **R1 remains resolved; R2 registration/launch correction verified;
correction required for R3 action downgrade**. Return to original developer/1
and original reviewer/1. No requirement change or owner approval is needed.

## R2 correction verified

The unchanged original reproduction now refuses replacement with missing
selected entry and preserves the descriptor: [result](original-repro.log).
Source and added tests cover absent entry/file, empty map, stripped activation,
legacy-shaped metadata, pending intent and legacy migration controls. The ledger
is negative evidence only; exact pending successor restaging is distinct from
reconstructing a missing current owner. New labels exclude retained labels.

## R3 — P1: missing activation binding permits worker creation and delivery

`activation.require_current` (activation.py:452) returns None when binding is
missing, including for an adapter that declares activation ownership. Worker
creation compares that None with a newly captured None enrollment and proceeds
(processes.py:488). Delivery similarly accepts equal missing bindings
(delivery.py:106), uses a logical probe, and calls send. The read-only check
correctly reports unknown for this same optional adapter without enrollment.

[Reproduction](reproduce-action-downgrade.py) normally enrolls A through the
submitted neutral adapter in a real disposable process, then sets its activation
to UNKNOWN. It retains the descriptor and exact local process ownership, but
loses activation metadata/ledger by retaining only the legacy-shaped boot/owner
entry. This is the same accepted legacy-shaped loss category covered by the
new registration regression. The adapter remains activation-capable throughout.

[Observed result](action-downgrade.log): old process alive; check available:null;
binding missing; worker published/running; delivery accepted; one synthetic
message recorded; **zero activation verification calls after loss**. Descriptor
and owners.json bytes remain unchanged. Worker context closes/removes its record;
disposable child is terminated/reaped. This is a neutral Core functional
counterexample, not actual native support or an inference run.

Approved CHANGE-004 requires a fresh current binding before trigger publication
and fresh exact expected-owner checking for later actions; unknown state must
refuse. Registration now blocks this loss but actionable consumers do not.

Required correction: an activation-capable action must refuse missing/unproved
enrollment rather than treating None==None as current authority. Cover worker
creation and delivery with meaningful missing/stripped-binding regressions;
retain existing supported legacy behavior for adapters without the optional
capability, explicit user stop and all earlier findings. No new authentication
infrastructure, broader threat model or native probe is requested.

Reproduce from the exact exported revision's works/:

```
uv run --locked python /ABS/REPOSITORY/probes/TASK-023/review-round3/reproduce-action-downgrade.py
```

An initial reproduction invocation reversed the public deliver arguments and
failed after worker publication; [initial error](action-downgrade-initial.log)
is retained. The corrected script uses the actual signature and completes all
observations and cleanup. Original upstream/prior-review evidence is unchanged.

## Independent checks

Exact source exported with git archive to `/tmp/git-harness-review-TASK-023-r3`.
macOS full locked suite: **1405 passed**, one intentional native deselection,
8 warnings; [full log](full-portable.log), [coverage](coverage.json).
Ruff check and format check pass (119 files formatted). Source/lock hashes and
actual branch figure: [verification](verification.json).

Independent exact-revision Docker Linux ARM/Python3.12.12: **1405 passed**,
actual branch85.9907120743034%; Ruff passes. [Linux evidence](linux/report.json)
and [commands](linux/commands.json). Retained exact driver, image/archive match
executor evidence; network none, no mounts, cap-drop ALL/no-new-privileges,
finite resources, container removed. No native client launched.

Build/distribution rechecks remain deferred because R3 blocks acceptance.
No product edits, native support acceptance, specification changes or new
exploratory/native probes. Prior review history and owner LICENSE preserved.
