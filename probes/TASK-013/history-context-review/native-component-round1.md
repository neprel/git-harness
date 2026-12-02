# Native origin/context source review: correction required

Reviewer: reviewer/1. Exact source
`730b5a10c2ca7ad056d883f4d4c689d19c5f3c88`.
TASK-013 remains assigned to original developer/1. No component/native/CHANGE-006
acceptance; correction requested before the planned native oracle.

## R1: enrolled read ignores provided in-memory instance identity

In opencode/read.py, a provided history_context is parsed, including its exact
memory backend PID/birth/boot/namespace. On the enrolled branch, the reader checks
context cwd and origin equality, then obtains the enrollment's backend using
enrolled_client. It never compares `context.instance` to that actual backend.
For memory origins the coarse origin object is only service-file + `:memory:`;
it cannot distinguish two lifetimes. origin.recheck validates that coarse origin
and the actual backend, not the context's saved instance. Thus a provided context
for a different in-memory lifetime is silently accepted and returned unchanged
alongside events read from the enrollment's current instance.

[Reproducer](memory-instance-repro.py) / [output](memory-instance-repro.log).
At exact isolated730b source, a real local API export/codec succeeds with an
enrolled v2 memory origin while the provided context has a different backend
birth. Only connection acquisition is modeled, as in the existing reader unit
boundary; actual origin capture/recheck uses the modeled verified process/native
service file, and export uses the existing real loopback HTTP fixture. The
reproducer prints the accepted wrong-instance outcome. No native client/model
or native database access is involved.

Expected: wrong provided exact memory instance is uncertain and cannot be
attached to events/projection from another backend. This follows approved
CHANGE-006's live-instance-only memory rule and exact context continuity, not a
new security policy. A valid memory context must agree with the actual backend
selected on every read path, including enrolled reads; context equality alone
is not validation. Keep boot/namespace, wrong origin/cwd, prefix, selected-proof
precedence and SEND-instance guards unchanged. Add focused same/mismatched
instance enrolled-read regression; preserve unbound memory-context and persistent
replacement cases. No new persistence/interface or broad redesign is needed.

The plausible normal path is a saved memory context from one lifetime meeting a
fresh same-SID enrollment after replacement/import. Reject the mismatch; never
relabel the saved context as the new lifetime or silently consume another copy.

## Other verification performed

368 independent macOS Python3.13 focused origin/API/witness/registration/activation/
launch/synchronization checks pass in9.56s at an isolated git archive; they miss
this enrolled-context combination. Source review also inspected opaque parser,
privatev2 capture/TS matching, v1deadunknown branch, original-prefix export check,
SEND separation and additional launch checkpoint-context reference. No further
finding recorded. Executor native/actual restart/import proof is not yet present;
its ongoing Linux/build/distribution evidence is not treated as acceptance.
No full/native/build reviewer campaign, no product/spec edits. All reviewer
checks ended/nativeclear. Owner AGENTS.md/LICENSE and peer evidence preserved.

Reproduce from exact snapshot works/ with dependencies installed:

```
PYTHONPATH=EXACT_SNAPSHOT/works/src:EXACT_SNAPSHOT/works .venv/bin/python -m pytest REPO/probes/TASK-013/history-context-review/memory-instance-repro.py --no-cov -q -s
```

This reproducer asserts/prints the observed defect, not corrected behavior.
