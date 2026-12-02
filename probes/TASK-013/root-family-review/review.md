# TASK-013 root-family component review

Reviewer/1, 2026-11-28. Product
`d750b8311e55bd64a03063996b7ce8a887f3ea46`, evidence `7e454df`.
**Correction required for root-family/SEND continuity interaction.**
No new child-view policy, Core label wire field or broader scope is requested.
Original developer/reviewer retained; TASK-013 stays work/incomplete.

## Correct owner-policy implementation

Verified descendant/initial-child resolution uses actual cached parentID chain,
not root(sid)==sid fallback. The bounded walk checks IDs/cycles/missing ancestry.
Known root/descendant/background cases retain root SID/token/triggers, unrelated
verified root uses retirement/cleanup/new token, and reentry is fresh. These
choices match the explicit owner policy; there is no request for choiceB or a
blanket root-only filter. Missing metadata correctly returns unknown at that
observation rather than pretending it is root proof.

## R1 — P2: unresolved intervening view disappears from SEND proof

Concrete source flow in registration.ts:

1. Root A is current with enrolled token T; sender samples CURRENT(T).
2. Native UI switches to SID X whose ancestry is unavailable. rootView returns
   unknown and createEffect returns without retiring or recording that route.
   viewState(T) correctly returns unknown while X is selected.
3. UI returns to known A or its known child, with X still unresolved. rootView
   returns A, createEffect sees same current SID, and viewState(T) returns CURRENT
   again for the same enrollment T. No evidence resolves whether X was unrelated B.
4. A queue admission call can lie between those pre/post observations. send.py
   accepts two CURRENT samples but never learns about the intervening uncertainty.

The approved pre/post admission argument explicitly relied on monotonic native
eligibility/retirement excluding a hidden unrelated A→B→A interval. This source
now permits CURRENT→UNKNOWN→CURRENT for an unresolved intervening viewed SID
without resolving that interval. It cannot establish current eligibility at
admission from just its endpoints. This is an ordinary asynchronous route/cache
case, not an authentication/hostile-code concern or a claimed wrong native message
reproduction. Native API SID/text/receipt correctness does not resolve UI eligibility.

The submitted actual-TS eligibility fixture itself demonstrates restoration:
for each unknown/orphan/cycle/wrong-ID route it asserts unknown and no retirement,
then returns to child A and accepts bridge.repeat with the ORIGINAL receipt.
That is stronger evidence of the state path than a new exploratory native run.

Required outcome: preserve verified-family continuity while an UNRESOLVED
intervening route cannot later disappear from the sender's eligibility proof.
For example, retain its uncertainty until actual metadata establishes same family,
or use another smallest mechanism supported by the existing contract. Do not
invent root proof on return, silently accept uncertain admission, add wire labels/
a broker, or replace the owner-selected family policy. Manager has been notified
of this material interaction before any new constraint or implementation decision.
A normal deterministic regression should cover A→unresolved-X→A across the
admission observation window, alongside unchanged verified-child retention.

## Independent source/local checks and qualification

Exact archive `/tmp/git-harness-review-TASK-013-root-family`. From works/:

```
bun /ABS/REPOSITORY/probes/TASK-013/root-family/eligibility.ts
bun /ABS/REPOSITORY/probes/TASK-013/root-family/cleanup-capture.ts
```

Both unchanged actual-TS/synthetic SDK/helper fixtures pass independently under
Bun1.4.4/macOSARM. [Eligibility](eligibility.log), [cleanup](cleanup.log),
[source verification](verification.json). Passing eligibility fixture includes
the unresolved-route restoration noted above; it misses the SEND interaction.

Inspected qualified executor installed native root/child/grandchild/worker/message/
unrelated/reentry evidence and1473 portable/package reports. Fixture hydrates
metadata before route selection, so those native positives do not cover unresolved
intervening X. Their claimed observations remain valid at their exact revision;
first child-history-decoder oracle failure stays failed. No independent native,
full/build campaign needed to establish this concrete source gap.

No product/spec edit, task move, new protocol or owner approval request by review.
Native resources never acquired and remain clear. Prior SEND/root evidence and
all failures preserved; AGENTS.md/LICENSE and peer changes untouched.
