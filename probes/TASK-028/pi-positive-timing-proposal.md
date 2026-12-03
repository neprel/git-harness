# Pi stable positive fixture timing: source-only proposal

Manager directs ending further diagnostic expansion and preparing a complete
fixed-path ledger before any watchdog edit. This proposal changes NO product or
fixture source and requests no Native run. Actual47052671737 stays1FAIL49.55s,
command/actual timeout unknown; previous busyUNKNOWN remains open. Neither cause
is inferred from the fixture policy below.

## Approved requirements and existing policy

FEATURE-001 R2/R6 specify DEFAULT15s per transport operation (stop5s separately).
FEATURE-001 R3 preserves exit5 for uncertainty/timeout, distinct from acceptance.
FEATURE-011 R7/R8 and approved CHANGE-011 require the same functional Linux/Mac
scenarios, fixed private mock responses, guards and finite execution. No source
requires the normal Pi positive acceptance commands to use5s or positive state
probe2s. Explicit shorter timeouts are valid CLI inputs, but are a fixture choice,
not a required performance SLA. Product defaults/transport/helper deadlines stay
unchanged.

Accepted Agy test policy uses public positive DEFAULT15 and CLI subprocess
wrapper DEFAULT+existing5 startup allowance. Its existing45s per-owned-actor
reserve is a coarse fixture setup allocation, not an observed latency guarantee.
Reuse that stable policy for Pi's positive path only. Current Pi core() supplies
--timeout5s and external budget5 with zero process-start margin; direct busy CLI
same5/5, state() positive probe2, and receiving Core run startup5. Propose positive
CLI/startup/probe DEFAULT15, subprocess wrapper20; no changed exit/result oracle.

## Complete fixed-path inventory

Authored AST [calculator](pi_positive_timing_ledger.py) reads exactc8ef83de source
and asserts [inventory/hash/counts](pi-positive-timing-ledger.json). From works/:

```sh
uv run --locked python ../probes/TASK-028/pi_positive_timing_ledger.py
```

| Work | Count | Source/accounting |
| --- | ---: | --- |
| core() CLI |11|check2, message2 (seed/new), sync6, background timer1 |
| Direct positive CLI |1|busy followup literal stdin, expectedUNCERTAIN unchanged |
| Owned views |2|A direct pinnedNode; B Core run/resume, interactive lifetime remains uncapped |
| Full native pin verification blocks |2|first also checks current installed package resource manifest |
| Native default20 wait windows |9|startupA/B2; remaining7 below |
| Probing wait windows |5|startupA, A settledidle, reloadendpoint, startupB, B settledidle |
| Nonprobe wait windows |4|provider-held, count2, reload-complete, count3 |
| Immediate busy state probe |1|same predicate/position; queriedUNKNOWN still fails |
| Native typed commands/echo |3|reload1 + normal quit2, existingecho5 each |
| Native normal exit observations |2|existing10 each; no new timeout policy |
| Wrong-owner negative delivery |1|existing5, expectedUNAVAILABLE unchanged |
| Timer positive-death observation |1|existing3; timer interval3600 unchanged |
| Local history snapshots |6|A checkpoint, B import checkpoint, settled/noop, final/noop |

All local regular-file canonical/history/copy/prefix/resource comparisons remain
unchanged and are covered by the coarse per-actor local-work reserve, not new
per-read latency gates. Polling predicates can run repeatedly INSIDE their
existing20s window. A final probe begun before its observation window ends can
use its remaining15s afterward; charge ONE15s tail per probing window, plus the
one immediate busy probe. This is not15s for every poll and adds no new clock or
retry. Five tails include the two startup windows already included in actor
setup; this avoids double counting their20s windows.

Selected infrastructure reserve formula (proposal, not a product requirement):

| Allowance | Seconds |
| --- | ---: |
| 2 owned setup/local-work reserves45, each includes startup20 |90 |
| 12 positive CLI wrappers20 |240 |
| 7 nonstartup windows20 |140 |
| 5 probing-window tails + direct busy, each15 |90 |
| 3 reload/quit echo observations5 |15 |
| 2 normal exit observations10 |20 |
| Wrong-owner negative5 |5 |
| Timer-death observation3 |3 |
| **One initial controller allowance** |**603** |

The actor45 reserve reuses accepted fixture policy for full-pin/setup/local IO;
it is not a measured sum, a new acceptance criterion, or a guarantee against OS
stalls.9wait windows remain unchanged, as do their predicates, source order,
normal exits and functional outcomes. The sum is a conservative finite allowance
for the fixed required path, not an SLA for arbitrary scheduling or repeated
queries. Do not silently reset the work deadline between stages.

Current capsule150 minus controller125 leaves25 (existing cleanup15 plus
arithmetical residual10). Preserve that existing margin: controller603,
capsule628. Residual10 is not a newly invented product startup deadline. Existing
selected Pi runner allowance capsule+DEFAULT15 becomes643. One initial communicate
and expiry handling remain unchanged. Pi non-isolation acceptance/adapter aliases
on BOTH OSes only; other clients/all-five/cycle/isolation stay as currently
selected. Existing Mac/Linux20min job bound unchanged, leaving557s outside the643
runner allowance for provisioning/other work; not guaranteed fit.

## Coupled held-response gate

The first fixed MAIN provider currently holds for15s awaiting release-main-1.
The controller must complete seed CLI, observe held marker, probe busy, then
complete busy-followup CLI before releasing it. A positive15 probe plus20 CLI
alone can outlast15. Updating positive operations while leaving that gate15
would introduce an incoherent fixture cutoff.

Propose derived hold allowance command20 + existingheld-observation20 + probe15
+ command20 =75. Seed CLI can still be finishing after the provider begins its
hold, so include its whole20 wrapper conservatively. This is the same held-path
work already counted in603 and MUST NOT be added to controller total again.
It changes only positive mock transport holding allowance, not Native timeouts,
responses, request quota (exact3MAIN0AUX), ordering or required busy result. No
negative/provider-error test is converted into positive success.

## Smallest coherent implementation after manager selection

- Extend existing pure pi_timing() with default/command/controller/provider_hold
  and derived capsule/runner values, no new framework or generic timing policy.
- Controller uses the helper for one initial work deadline, positive core()
  DEFAULT15/wrapper20, same directbusy CLI, positive state probe15, B run startup15.
  Import the existing test helper through the same known test-root mechanism
  used by Agy; product imports still resolve from the installed distribution and
  existing resource equality is mandatory.
- Capsule uses derived provider_hold75 and existing pi_timing capsule. Existing
  runner already consumes the helper; no selector/workflow expansion.
- Update only required existing timing expectations and add meaningful source/
  invocation controls proving positive values and preserved deliberate negatives,
  cleanup/reap/echo/exit/userinterval/helper4s5s/uncertainty/quotas. Whole-source
  reversal must prove all guards/predicates/calls/payloads unchanged. No more
  diagnostic fields, logger, product changes, retries or blind reruns.
- Original reviewer coherent exactsource/ledger acceptance before any separately
  manager-selected actual execution. No claim this fixes unknown historical
  command, busyUNKNOWN or SDK compatibility.

Preserve wrong-owner5, cleanup15 shared, worker-stop3, reap2, timer-death3,
userinterval3600, echo5, normal exits10, existing observation20, Native Core4s/JS
helper5s/frame2s, all validation/ownership/history guards, receipt uncertainty,
normal exit and every functional oracle. TASK028WORK/016held/oldFAILs/Agy902OC11878/
LICENSE retained. No fixture/product edit, Native/localclient/run/retry/push/dispatch.
