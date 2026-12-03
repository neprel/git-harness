# TASK-028 Codex existing-case selected timing ledger — developer/1

Source inconsistencies before a first Mac native run: CLI subprocess wrappers
allow 8s although the public operation default is 15s; probe/history/root checks
allow 2–5s; positive polling windows allow 6/10s. The 12s close window can cut
off the existing two native stop5 allowances, final sync15 and worker stop5.
The busy mock hold12 can expire while check/queue operations still use their
allowed time. Controller95/capsule103/outer120 do not compose the four sequential
owned views and existing operations. These are source allowance conflicts, not
observed Mac failures. Manager selected the fixture allowances below for the
coherent source checkpoint before original review and hosted actual execution.

Selected fixture-only values use DEFAULTS.timeout=15, stop_timeout=5. CLI20;
startup45 (existing native startup plus Core preparation/grace/local setup);
ordinary probe/history/root15; positive wait20; normal-close35 covers
two native stops5 + final sync15 + worker stop5 + fixture residual5. The actual
product defaults, helper/protocol budgets and native stops remain unchanged.

Finite aggregate ledger for the exact existing fixed path:

| Scope | Count and allowance | Seconds |
| --- | --- | ---: |
| Owned startup, post-start writer and root validation | 4 × (45 + 15 + 15) | 300 |
| CLI: four timers, check, five messages, sync | 11 × 20 | 220 |
| Four completion waits plus last history/probe/queue-root call tails | 4 × (20 + 3 × 15) | 260 |
| Busy wait and last probe tail | 20 + 15 | 35 |
| Three positive cold/import history reads | 3 × 15 | 45 |
| Cold owner activity check | 15 | 15 |
| Import native-config operation and its existing stop cleanup | 15 + 5 | 20 |
| Existing stale finalizer negative check (unchanged actual product allowances) | 15 + 5 | 20 |
| Lost-response negative send, unchanged | 4 | 4 |
| Expected absent cold B history, retain explicit negative5 | 5 | 5 |
| Four normal foreground closes, including expected failed-sync exit | 4 × 35 | 140 |
| Existing local snapshot/import bookkeeping and exports residual | 25 | 25 |
| **Controller** | Sum, no repeated windows or new operations | **1089** |

Retain capsule's existing +8 margin:1097. Outer1134 includes the separate
configuration CLI20 plus the existing +17 margin. These are finite allowances,
not a mathematical polling worst case or an expectation that the test takes
that long. The direct Intel job needs30min to include provisioning/build around
that finite bound (other jobs unchanged). Agy/OC/Pi timings stay unchanged.

Busy provider hold covers the busy-trigger CLI tail20 + busy-observation20 +
probe tail15 + queued CLI20 + unchanged lost-response send4 =79, overlapping the
controller ledger.
It is not added again to controller total. Release marker and exact-once/6MAIN/
6title/12HTTP quotas remain mandatory. The response-loss 4/2/1 windows, cleanup
TERM/KILL1+1, existing product/helper/protocol budgets, timer interval1h, all
expected exits/negative results and functional oracles remain unchanged.

Manager approved these exact fixture allowances. Original source review remains
required before any manager-coordinated hosted actual run.

During implementation, locating each wrapper
showed one additional outer composition issue: the positive public configuration
CLI20 runs before the audited controller subprocess, outside its1097 allowance.
The inherited outer +17 reserve cannot also cover that20 wrapper. Proposed
correction, now approved, is runner1134 = controller1089 + capsule8 + configuration20 + outer17;
no controller, provider hold, negative or product bound changes. This correction
was reported separately before changing the initial1114 runner value.

Reviewer8239e827 identified a further coupled hold omission: busy MAIN can enter
the provider before the preceding busy-trigger CLI has returned. No fixture
ordering proves its remaining20 window has elapsed. Proposed hold79 includes
that tail, now approved: busy-trigger CLI20 + busy wait20 + probe tail15 + queued CLI20 +
unchanged lost-response send4. All of this work is already in controller1089;
only the overlapping provider hold changes, not any aggregate or quota. The
coherent implementation and controls use this selected79 value.
