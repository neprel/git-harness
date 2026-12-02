# TASK-022 proposal re-review, round 3

Reviewer reviewer/1, 2026-11-28. Reviewed0c9242fe5111865fef46e56c1f13e308138e8dd2
plus final clarificationscfdc94a. Verdict: **ready for owner decision on the
narrow policy and conditional neutral contract**. No remaining design blocker
was found within the expressly stated initial scope. This is design readiness,
not owner approval, permission to implement, proof of any native adapter, or
TASK-011–014/018 acceptance. Original negative assessments remain valid history.

Source-only review of proposal revisions, current Core read/register/stop paths
and prior independently verified evidence. No native client/container/model,
product/common/current-spec edit or product test run. The proposal itself is
not executed code and no native support is newly inferred.

## Resolution of prior findings

| Finding | Revised rule | Assessment |
|---|---|---|
| D1 actual Core owner binding | Core generates final label under target lock, durable exact intent precedes enrollment, native integration freezes exact BoundOwner, replies bind fresh challenge/transaction/tuple | Coherent abstract contract; adapter invocation/responder provenance remains a mandatory proof gate |
| D2 mutation/observation ordering | Old exact revocation, no live/uncertain old triggers, exact enrollment/current observation, proof staging then descriptor publication, fresh later consumers | Registration snapshot is explicit; no future action grant or implied native lock |
| D3 monotonic proof lifetime | Never-reused activation, irreversible retirement, loss/reload/rebound/forgotten evidence unknown, exhaustion refuses | No lost-state or inode-reuse shortcut; unsupported cases stay closed |
| D4 live-backend semantics | Explicit same-process R3 exception versus retaining current conservative rule; different process/concurrent current view/reload excluded | Concrete owner policy choice, with backend/history safety independently retained |
| R2.1 user stop | Explicit user target/selector cleanup uses verified worker proof even if native unknown; callbacks separately require captured exact binding | Existing user stop contract preserved; manual cleanup cannot prove revocation |
| R2.2 intent lifecycle | Exact predecessor/successor compare, repeated-init fast path, retained uncertainty, committed completion and exact abort sequence | Retry/recovery no longer chooses a new label or silently overwrites another state |
| R2.3 read-only consistency | At most two descriptor+matching-proof reads/verification attempts in one budget; no mutation lock/file creation/repair; unstable results discard native proof | Coherent bounded diagnostics rather than fictional lock serialization |

The final two clarifications were requested through native coordination and are
now in immutablecfdc94a, not assumptions made by the reviewer:

- Proof digests cover the canonical validated descriptor-keyed ENTRY, including
  boot/enrollment; enclosing proof-file schema/version is separately validated.
  Staging a successor beside the predecessor does not change the predecessor
  entry digest. Descriptor digests cover complete canonical content.
- If no complete valid descriptor exists in the captured attempts, check returns
  uncertain_snapshot/exit5 with stderr diagnostic and no stdout report, including
  JSON mode. It invents no owner label. Stable malformed-descriptor behavior is
  unchanged. A captured stable/last-valid descriptor may report native unknown
  without mixing proof from another descriptor.

## Ordering and recovery assessment

The target lock serializes Core mutations, not native transitions. A current
verification has an observation point within registration; native may retire
the activation before descriptor replace. That stale descriptor is acceptable
ONLY as the documented snapshot: it cannot authorize subsequent native action.
Fresh exact-binding consumers refuse revoked/unknown. A competing new activation
must wait for Core and positively prove the published predecessor retired; a
later old callback cannot substitute the new tuple.

The old-trigger barrier prevents publishing a replacement before its predecessor's
live/uncertain recorded triggers are resolved. No init-side killing is added.
Explicit user stop remains a safe local recovery tool for positively verified
workers without granting view revocation, backend inactivity or endpoint deletion.
Automatic stop is limited to its captured binding and exact verified workers;
post-replacement comparison fails. Trigger creation has its own observation point
and every later delivery requires fresh expected-owner proof. Delivery/admission
itself remains outside this contract's authority extension.

The intent state table is consistent when matching ENTRY digests are used:
predecessor with/without staged successor resumes only the same tuple; exact
successor recognizes commit without a helper reply; other states conflict.
Descriptor replacement, not native acknowledgement or a phase flag alone, is
the publication point. Committed retirement keeps verification identity in the
owner proof. Abort requires exact predecessor plus positive retirement/verified
OS death, preserves the predecessor proof and never recycles the pending token/
label. Unknown retains the intent and may deliberately block progress. Partial,
foreign or malformed state is not repaired by a guessed new enrollment.

These are normative design rules. Future code must prove them at each crash,
cancellation, duplicate and concurrency boundary; this source assessment does
not claim that durability, authentication or resource limits are implemented.

## Exact owner decision and implementation boundary

The owner can choose either:

1. Retain the current prohibition and keep same-process switching unsupported.
2. Approve the proposed same-process registered-activation supersession policy
   and conditional enrollment/intent/snapshot contract for subsequently scoped
   implementation/proof tasks.

The second choice intentionally permits changing the registered interactive
activation/native SID while its predecessor's logical backend can remain live.
It does not permit competing current views to select themselves by recency,
distinct-process live supersession, reload/state-loss inference, duplicate run,
active history mutation or removal of known logical-writer exclusions. The
selected policy must be explicit in owner approval; no approval is recorded here.

Implementation authorization and native capability acceptance remain distinct.
There is still no adapter implementing authenticated actual Core enrollment.
Any mechanism unable to meet invocation/responder provenance, monotonic retained
state, exact helper binding, bounded total deadlines/connections/framing/state
or crash-safe cleanup stays unsupported. Actual code must preserve existing
behavior for adapters without the optional capability and prove all stated
native/portable gates before advertising support. A fake adapter/test pass or
this review cannot waive those gates.

TASK-021's Codex inode rejection, Pi reload counterexample and all qualified
OpenCode/Pi mechanics remain unchanged. Only the proposed CHANGE-004 review
history and TASK-022 assessment history are updated; current specifications and
shared guards remain authoritative pending explicit owner decision. LICENSE and
peer work preserved.
