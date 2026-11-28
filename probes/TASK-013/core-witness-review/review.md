# TASK-013 private external witness component review

Reviewer/1, 2026-11-28. Product `3ea7dcb40a817dda0ce2aa89c2747fe91c474bc3`,
evidence `803527b`. **Correction required: R1 helper endpoint loss reports
revoked instead of unknown.** Task remains with original developer/1, original
reviewer/1. This does not reject the earlier qualified bridge observations or
claim full adapter acceptance. Smart-reference work remains separately scoped.

## R1 — P2: owned helper does not apply endpoint-loss uncertainty

Concrete source path in exact `registration.ts`:

- Lines47–49: isCurrent includes endpointCurrent().
- Lines91–98: a missing or changed owned socket makes endpointCurrent false.
- Line80: external listener requires exact AND endpointCurrent before returning
  current/revoked; otherwise it returns unknown, as required.
- Lines164–166: owned helper requires only exact, then returns current when
  isCurrent, **revoked otherwise**. No endpointCurrent gate applies here.

For an already enrolled, still-current activation with its endpoint lost while
the bridge remains running, exact is true, endpointCurrent/isCurrent are false,
and the owned helper returns revoked. The activation need not have been retired.
`registration.py` cleanup calls actual Core stop_workers with captured enrollment;
`processes.py:688–691` accepts either current or revoked for automatic callbacks.
The wrong result can therefore authorize current-owner callback cleanup during
endpoint uncertainty. The intended unchanged socket check is already available;
no new state/protocol or broader authentication work is needed.

Approved CHANGE-004 D3 expressly makes missing/rebound endpoint and lost state
unknown. The submitted findings also claim unknown on both witness and helper
paths. This finding is a source-demonstrated functional classification error,
not a claimed independent native reproduction or an expanded threat model.

Required correction: gate the owned helper's current/revoked answer on the same
positive endpoint validity as the external route, or otherwise return/refuse as
unknown on loss. Add one ordinary endpoint-loss regression for that helper/
callback path, preserving explicit user stop, old-revoked replacement and normal
native lifecycle. Keep native/public capabilities and common code unchanged.

## Why the passing evidence misses this path

The submitted native fixture closes the witness by calling bridge.dispose().
That sets disposed and rejects any newly started helper before exchange. It
correctly proves the external check/worker unknown behavior after dispose, but
not a running helper answering after endpoint loss. The current Python tests
supply synthetic unknown directly; they do not exercise this TS decision.
The first oracle-error run remains failed, and correcting WorkerSession.check's
expected unknown result is appropriate. No correction to those qualified
observations is requested; the wider helper claim needs the code correction.

## Independent verification and limits

Exported exact product to `/tmp/git-harness-review-TASK-013-witness` and ran from
works/:

```
uv run --locked pytest tests/unit/test_opencode_registration.py tests/unit/test_opencode_witness.py -q --no-cov
uv run --locked ruff check src tests scripts
```

**8 pass**, CPython3.13.0; Ruff passes. [Focused log](focused.log),
[source/script verification](verification.json). All53 recorded native-tested
Python/TS hashes match exact commit; native script/driver hashes match evidence.
Submitted external check/worker/stale callback/endpoint-dispose/provider0/
normal-exit/audit reports were inspected as executor evidence, not relabeled
independent native replay. Full/build/native repetitions deferred because the
source finding needs correction; no additional native run was necessary.

No product/spec changes, task lifecycle move, new requirements or owner approval
request. No native resources acquired; developer native resource is clear.
AGENTS.md/LICENSE and peer changes preserved. Return exact corrected component
and qualified routine regression evidence to original reviewer/1.
