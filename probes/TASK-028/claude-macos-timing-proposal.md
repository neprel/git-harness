# TASK-028 Claude fixed-path timing proposal — developer/1

Manager selected this source-only timing policy before implementation. It is
not an observed Native failure or a runtime expectation. The existing import
test was initially unmapped: discovery of the actual two-node map corrected
the earlier three-mapped claim. Manager explicitly authorized adding the
existing import test to BOTH OS selections under FEATURE-011 R7. The selected
three-node path comprises ordinary, Channels and imported context. Selection
now includes the preexisting import view that earlier dispatches omitted; it
adds no new test, model shape or product function. Previous two-node results
are not relabelled as three-node passes. No retry or diagnostic run is added.

Before the selected correction ordinary/import controllers shared
active85/cleanup90 and capsule103.
Their positive CLI operation5/wrapper8 and probe5 cut off the product default15.
Startup15, completion10, close10 and provider hold9 do not compose the existing
sequential operations. Channels has controller180/capsule200, with startup45,
CLI15/wrapper18 and separate phase windows. The outer runner still uses120 for
the three sequential Claude nodes. These are source allowance conflicts only.

Proposed ordinary/import fixture values: positive operation/probe15, wrapper20,
startup45, positive polling20, normal close30. Close covers the existing native
stop5, final sync15, worker stop5 and fixture residual5. Negative CLI remains
operation5/wrapper8; the post-clear unknown probe remains5. Retain all product,
helper, protocol, callback and negative bounds, exact outcomes and quotas.

| Ordinary scope | Count and allowance | Seconds |
| --- | --- | ---: |
| Fresh/resume startup and final probe tail | 2 × (45 + 15) | 120 |
| Positive CLI: check, timer, message, sync | 4 × 20 | 80 |
| Unsent, busy and changed-SID refusal CLI | 3 × 8, unchanged | 24 |
| Empty-input waits: unsent cleared, reply, first exit, clear command | 4 × (20 + 15) | 140 |
| MAIN-seen, reply and clear-SID polling | 3 × 20 | 60 |
| Direct busy probe | 15 | 15 |
| Changed-SID unknown probe | 5, unchanged | 5 |
| Two normal closes | 2 × 30 | 60 |
| Existing timer-death check | 0.8, unchanged | 0.8 |
| Local snapshots, renderer and bookkeeping residual | 25 | 25 |
| **Active controller** | Sum529.8 rounded up | **530** |

Retain existing cleanup5 and capsule residual13: ordinary capsule548.
The provider hold must cover message wrapper tail20 + MAIN-seen20 + busy probe15
+ negative busy CLI8 =63. This overlaps controller work; do not add it again.

| Import scope | Count and allowance | Seconds |
| --- | --- | ---: |
| One startup and final probe tail | 45 + 15 | 60 |
| Admission, reuse, message, sync, post-End reuse CLI | 5 × 20 | 100 |
| Existing canonical fixture seed and checkpoints | 45 local reserve | 45 |
| Empty-input waits: reply and exit command | 2 × (20 + 15) | 70 |
| Ownerless and live-candidate activity probes | 2 × 15 | 30 |
| Reply polling | 20 | 20 |
| Normal close | 30 | 30 |
| Local snapshots, renderer and bookkeeping residual | 25 | 25 |
| **Active controller** | Sum | **380** |

Import cleanup5 plus existing capsule residual13 gives398. Its provider hold20
covers only the triggering message wrapper tail; release immediately follows.
The seed reserve covers existing sequential file codecs/checkpoints, without
adding another Native view or request.

| Channels scope | Count and allowance | Seconds |
| --- | --- | ---: |
| Existing startup | 45, unchanged | 45 |
| Existing CLI wrappers including final idle-poll tail | 8 × 18, unchanged | 144 |
| MAIN-held, reply, idle, exit echo and parent-exit windows | 20 + 25 + 15 + 5 + 15, unchanged | 80 |
| Existing local transcript/canonical/renderer work | 25 residual | 25 |
| **Active controller** | Sum | **294** |

Retain Channels capsule margin20:314. Eight CLI slots comprise timer, initial
check, uncertain delivery, busy check, busy refusal, baseline sync, last idle
check and post-End sync. Poll attempts run inside their one phase window; count
one last blocking tail, not every attempt. Existing three-second managed-hook
contract, MCP selection3 and development-consent transition8 stay unchanged.
Provider hold97 = triggering CLI tail18 + MAIN-held20 + busy check18 + refusal18
+ baseline sync18 + local transcript/checkpoint5. It overlaps controller work.

Proposed outer1375 = ordinary548 + import398 + Channels314 + TLS45 (three
existing OpenSSL commands15 each, outside controller) + three fixture teardown
reserves10 (provider join5, proxy join3, shutdown residual2) + outer local25
(manifest/hash/configuration/report work) + pytest startup15. This remains a
finite fixture allowance, not a mathematical polling worst case or expected
runtime. A direct hosted job30min includes provisioning/build around it. No
other client's budget or the shared-cycle budget changes.

Implementation must retain the exact existing controller paths, original owner
and SID/receipt checks, history prefixes, refusal results, known-process normal
cleanup, one timer, HTTP classes/quotas and no forced-cleanup success. A timing
helper must bootstrap only test support after installed product imports under
Python `-I`, with an ordinary-process regression before source review.

Separate Mac Channels prerequisites are not solved by timing: private canonical
host mappings/port443 and equivalent positive lifecycle observation. Manager
approved disposable GitHub-runner-only host aliases and a wildcard443 fixture
bind ONLY under the unchanged, verified loopback-only inbound sandbox. Actual
ordinary Python controls verify denied external sockets and canonical-name TLS
with no HTTP/provider requests; no root, sysctl or owner host edit is used.
The existing Linux syscall proof stays unchanged. kqueue exit status cannot
prove a signal sender or chronological batch order. Manager authorized explicit
OS-specific functional evidence; unknown sender/order must remain unknown.
The selected implementation follows this ledger. The reused Linux serial job
watchdog changes only20 to90 minutes. Follow-up source inventory corrected the
earlier4450 outer-based example: this Docker job passes --inside, so its actual
case capsule allowances are1097+1260+400+628+748+420=4553s (76 minutes rounded
up), leaving847s for provisioning/report work. The chosen90-minute field needs
no further change. The direct
Mac job retains30min. These are watchdog maxima, not expected runtimes.
