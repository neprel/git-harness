# TASK-023 independent review, round 2

Reviewer reviewer/1, 2026-11-28. Productfa02ee4b4afa121df84473245f84a5708a3c2956,
evidence656d13f. Verdict: **R1 resolved; correction required for new R2**.
Return to original developer/1, retaining original reviewer and all history.
No contract/current-spec change or new owner approval is required.

## R1 verified resolved

Private metadata now opens O_NONBLOCK/O_NOFOLLOW, fstats the opened descriptor
for regular type/size, reads at most1MiB+1 and validates/parses that descriptor.
Owners.json no longer receives an unsafe preliminary text read. Plain legacy
maps retain their supported permissions; versioned proof envelopes enforce
privacy. Public descriptor loader also refuses an opened FIFO without blocking.

Original unchanged reproduction no longer needs any child kill; intent raises
typed uncertainty and check reports unknown. [Result](original-repro.log).
Five meaningful regressions cover actual FIFO intent/owners/descriptor, path
substitution at open, unchanged files/no read-only mutation, released lock and
regular legacy behavior. Full suite exercises them on macOS and actual Linux.

## R2 — P1: lost activation entry falls through to legacy offline replacement

`activation._old_guard` treats `entry_enrollment(...)=None` as an ordinary legacy
predecessor. `_prepare_registration` then permits an unknown local owner when
adapter.probe reports logical offline. An activation-capable registration can
therefore replace an unverified prior activation instead of requiring exact
old revocation/verified death. A matching retained enrollment can still identify
the alive predecessor, but its missing current entry is silently downgraded.

[Neutral reproduction](../reproduce-missing-owner-entry.py), executed against
exactfa02ee4; [observed output](../review-missing-owner-entry.log):

1. Normally authorize/enroll/register A through the stateful neutral adapter.
2. Keep the exact same real process alive. Set old activation state UNKNOWN;
   set logical probe to OFFLINE, which is expressly not view revocation.
3. Intact-entry control correctly refuses B: old activation not positively revoked.
4. Remove ONLY A's descriptor-keyed owner entry, retaining the valid schema1
   wrapper, exact descriptor and original A enrollment in its ledger. No intent
   or native/Core state is otherwise changed.
5. Retry the same verified B invocation in the same process/responder. It now
   succeeds, publishes SID B/new label, while A's process is alive and exact
   activation remains UNKNOWN. The retained old enrollment is still present.

No hash/PID/token forgery, new inference, native client or arbitrary callback is
needed. This is a Core policy violation under a damaged/missing metadata state,
not evidence that an actual native adapter implements the optional protocol.
The ledger must not be used as current-owner or activity authority; its presence
also must not make loss of the required exact entry permission to use a weaker
legacy gate. Restore/repair is not authorized by this finding.

Required correction: for activation ownership, a pre-existing descriptor with
missing/unprovable exact predecessor binding must remain unknown/blocking; do
not substitute logical offline for positive activation revocation or verified
exact process death. Preserve behavior for adapters without this capability and
genuinely verified legacy paths. Add regressions for missing matching entry and
lost ownership metadata, with old unknown/current versus logical offline, while
preserving descriptor/intent/labels and avoiding guessed reconstruction.

Reproduce from the exact snapshot's works/:
`uv run --locked python /ABS/REPOSITORY/probes/TASK-023/reproduce-missing-owner-entry.py`.
An initial invocation lacked the snapshot's tests directory on sys.path and
failed import before running; retained corrected script adds only the current
snapshot cwd for the submitted neutral test adapter.

## Independent verification

Exportedfa02ee4 to `/tmp/git-harness-review-TASK-023-r2`. Independent macOS
CPython3.13.0 full locked suite:1383 pass, one deliberate native deselection,
8 warnings; actual branch85.60250391236306%. Ruff passes.
[Full log](full-portable.log), [coverage](coverage.json), [lint](lint.log).

Independent exact-revision LinuxARM/Python3.12.12 run with retained driver:

```
uv run --locked python ../probes/TASK-023/linux-verify.py fa02ee4b4afa121df84473245f84a5708a3c2956 /tmp/git-harness-review-TASK-023-r2-linux
```

1383 pass; actual branch85.7981220657277%; Ruff passes. Driver/image/revision/
archive/runtime/no-mounts/network-none metadata matches executor report exactly.
[Independent Linux evidence](linux/). Cap-dropALL/no-new-privileges and finite
resource bounds are in commands; container removed, zero native invocations.
This is an actual portable Docker test run, not hosted/native release acceptance.

Build/distribution rechecks remain deferred because R2 blocks acceptance. Passing
suites miss this state-loss fallback. Original failed R1 evidence remains intact;
all prior source/design/native-support limits remain. No product/common/spec
code changed during review. Owner LICENSE preserved; no native resources remain.
