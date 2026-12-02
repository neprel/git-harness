# Report capacity and same-invocation checkpoint validation

Source decision proposal after46914412830/attempt2 (e56f0e9f). No product/helper
edit or Native/new run. The actual Core2/pendingTrue gap and delivery export
failure remain failed; prior scoped passes remain historical proof.

## Report bound: requirement versus implementation

FEATURE-011 R8 requires concise sanitized reports, no histories/credentials/session
state and finite jobs. Neither current specs nor approved CHANGE-011 specifies
2048bytes. Producer record_failure and consumer run_native limit originate
56264166; later task reviews preserve that implementation choice, not a new owner
latency/privacy requirement. Its actual failure now masks functional evidence.

Source sizing script size_agy_failure_schema.py conservatively unions194 eligible
scalar keys across controller/oracle, including mutually exclusive/report-only
keys and dynamic closed prefix names. With every scalar as a20-character signed64
integer,4frames with80-character file/function names, longest permitted fixed
headers/worker fields and newline, the modeled record is9001B. This deliberately
overapproximates the current actual observation branches. Integer20digits is a
sizing assumption, NOT a new runtime integer-validation rule. With unrestricted
Python ints or arbitrary observation dictionaries there is no finite mathematical
worst case; do not claim this calculation proves one. Source/model result:
agy-failure-schema-sizing.json. No private controller or raw buffer was used.

Propose one existing test-only FAILURE_REPORT_LIMIT=16*1024 for failure files,
shared between native_isolation.record_failure and run_native consumption.
Count the newline consistently (current producer2048payload plus newline can
exceed consumer2048file, a real boundary mismatch). Preserve all scalar/key/
controlled-command/source-location privacy filtering,11files,4frames, bounded
trace input and existing report shape/values. Keep separate JUnit-location2048
and successful-observation2048 limits unchanged. No extra artifact family,
key-relabeling/compaction round, raw dump or value dropping.16KiB exceeds the
conservative9001B model without fitting an unretained actual failure by guess.
At11files the aggregate cap remains176KiB, far below existing bounded test output.
Unit tests should prove original secret strings excluded, modeled full shape
retained, boundary newline consistency and oversized-file reader rejection.

## Complete ordinary mandatory checkpoint path

Status registration.main shares one3s Budget inside Native's5s command lifetime:

1. runtime.observe -> parent -> native_parent: ancestry, pinned full executable
   SHA, cwd/UID/HOME/environment; publish same-generation current view. SHA#1.
2. register same process/SID/owner: legacy metadata/lock validation and publish;
   no fresh native probe in the ordinary same-owner branch. Checkpoint.capture
   binds the returned original registration, with generation/lock/CAS metadata.
3. after_status reads same-generation pending Stop, requires a newer idle view
   and matching SID, then re-enters on_stop(expected_pending).
4. on_stop AGAIN discovers native_parent/full SHA#2, rebinds original captured
   owner/source/profile/workspace, current callback ordering and exact pending
   receipt/newer view, refuses live workers/disabled history.
5. runtime.current performs fresh PID/birth/UID/cwd/full executable SHA#3, view
   generation/native ID/profile/status-integration checks, then remaining at340
   and unchanged-view/process recheck. Attempt2 expires at candidate340 here.
6. synchronize uses expected original owner/source and enableFalse, Core lease/
   prefix/source guards and read-only Native SQLite backup, then guarded pending
   compare-clear. Its ordinary checkpoint read does not introduce a fourth full
   executable hash; its import-only activity probe is a different branch.

Direct managed Stop has its own configured3s outer hook and internal3s budget.
It verifies native_parent once, records the pending receipt, then immediately
tries after_status and can recursively re-enter on_stop in that SAME callback,
repeating the native_parent discovery/hash before current's full hash. A later
status callback also starts from its own fresh observe. These are distinct
Native command envelopes; public15s transport default cannot override Native5/3.
Three full validations in one inherited short callback are source facts; summed
hash duration is unmeasured. Actual1544/1336/1054ms describes earlier aggregate
parent paths, not every current hash or a measured3-hash total.

FEATURE-006 R3/FEATURE-012 require original authority, safe current identity,
pending/newer-idle rules, best-effort checkpoints and respect for Native timeout.
They do not mandate rediscovering/re-hashing the same callback ancestor twice.
They also do not guarantee every turn survives; numeric3 is not a new SLA.
No blanket default15 callback budget, Native timeout change, cache or guard
relaxation is justified by this source analysis.

## Concrete minimum origin-reuse delta for consultation

Introduce one private immutable CallbackOrigin value containing the actual
native process/identity, captured cwd/HOME/environment and CURRENT callback
PID/birth. All values already exist at the full verified-parent/own-callback
checks; do not manufacture origin from pending/view JSON. Keep this value only
on the current Python call stack, never persist/cache/send it to another callback.

- runtime.observe returns a private observation carrying the existing public
  DiscoverResult(session,evidence) plus that origin. Its existing version/parent/
  hash/view logic and own-callback query remain. Adapter.discover unwraps only
  the original DiscoverResult fields, preserving the common public interface.
- registration.main passes observation.origin explicitly to
  after_status(observed,timeout,*,origin=None).
- after_status propagates origin to
  on_stop(payload,timeout,*,expected_pending=None,origin=None).
- Raw on_stop with originNone keeps native_parent FULLSHA unchanged and constructs
  its local origin using its EXISTING callback-stamp query. Its immediate
  after_status call passes the same origin, rather than rediscovering it.
- Reused on_stop origin requires the same callback PID/birth (checked at the
  existing own-callback query before mutation). Fresh process objects recheck
  original Native PID/birth/UID/cwd/HOME/environment/selected target and original
  ancestry; do not trust a cached Process.exe/create_time. These are the checks
  already in the removed repeated parent walk, minus its redundant full hash.
  The actual native environment is retained/read from that process, never
  reconstructed from pending or current view. A replay in another callback or
  changed binding refuses; default external calls still discover their parent.

All captured owner/agent ID/source/generation/workspace/profile/callback-order/
exact pending/worker/history guards remain in on_stop. runtime.current still
performs its FULL fresh SHA/status/unchanged-view check immediately before the
existing guarded synchronization and compare-clear. No native/model/request,
service/helper process, global cache or deadline reset. This reduces the normal
path3SHA->2SHA by passing already verified same-invocation evidence explicitly;
it does not remove the final fresh hash or change Native5/Stop3/internal3.

Guard equivalence controls must reject foreign callback/native PID/birth/UID/cwd/
HOME/target/ancestry, stale pending/generation/owner/SID/flags, workers/disabled
history; show1parent discovery per invocation,2full hashes in the complete path,
no cross-invocation reuse and unchanged original exception/timeout behavior.
Exercise direct Stop's pending/newer-idle race and status completion, real private
Core prefix append and pending compare-clear, with every original guard test.

This is not a claim that2hashes and SQLite always fit3s: remaining physical work
can still exceed that budget. No budget-only sufficient correction is proved.
The redundant same-invocation rediscovery is a source-supported unnecessary cost;
removing it is the smallest guard-preserving correction available without an
unapproved Native/public interface change. Actual acceptance would still require
the existing functional cases; if remaining mandatory work cannot fit the Native
envelopes, report that concrete gap instead of another arbitrary numeric increase
or a weaker checkpoint oracle. Manager/reviewer select scope before product edit.

## Selected authorized KISS implementation (supersedes wrapper proposal)

Manager approved the shared16KiB failure-file limit and selected the reviewer's
smaller private helper boundary. No Observation/public-result wrapper or Adapter
change was implemented. Public observe(payload,timeout) returns the existing
DiscoverResult/None; private _observe returns(result,origin) only to registration.

One small frozen _CallbackOrigin holds existing immutable Native ProcessIdentity,
CURRENT callback ProcessIdentity, cwd/HOME and selected target. It holds no
mutable Process object or environment dictionary and is never persisted/cached.
The environment is freshly read from the verified actual Native process, not
rebuilt from view/pending. _parent_from_origin rechecks bounded ancestry, a fresh
Native process PID/birth/UID/cwd/executable-size/HOME. on_stop rechecks the current
selected target and same callback PID/birth at its existing callback-stamp query
before mutation. Raw Stop keeps its original full native_parent and captures
that context there; recursion passes it directly. Final runtime.current FULLSHA,
status/view and all original receipt/owner/source/history/worker/CAS guards remain.
Main/native hooks/positive CLI/fixture budgets are unchanged. Test source summary
maps private _observe site/caller to existing observe codes1/2; no new diagnostic
fields/codes. Original private source names/lines remain truthful in raw callback
records. No cross-callback cache, additional Native API or public interface.

605 focused PASS12.21s; Ruff/format12files PASS. Both ordinary status completion
and immediate Stop/newer-idle race use ONE full native_parent discovery and TWO
full hashes (including final current); fresh ancestry/binding checks are still
performed. Actual private SQLite/Core append, original prefix and pending
compare-clear pass. Deterministic .8s-per-hash tests preserve one3s decreasing
budget;1.6s-per-hash tests correctly expire at3.2s with unchanged Core and pending
receipt, proving no deadline reset or assumed universal3s completion.
Fresh-binding tests reject callback PID/birth, Native PID/birth/UID/cwd/HOME/
target/ancestry/size/finalSHA or wrong context type before synchronization. Reused
origin tests also preserve original owner/generation/pending SID/worker/disabled
history refusals. All earlier default raw-hook, original-source, stale-callback,
no-worker, pending-race and timeout guards still pass.

Failure producer keeps >2048B scalar reports and all measured False/0/None with
secret strings excluded. Exact16384B INCLUDING newline is written/read;16385B
producer refuses without replacing the previous file, and runner returns its
existing unsupported/failure code4 without a report, cleaning its temporary tree.
Other successful-observation/JUnit2048 limits remain unchanged. No lost delivery
facts from attempt2 were reconstructed or reclassified.

Source controls reverse ONLY the selected changes: whole runtime, registration,
checkpoint, diagnostic-controller, failure producer and runner ASTs match
baselinee56f0e9f after reversal. Public Adapter/base types, Native parent/current
validation, native pin/model/delivery, hooks, protocol/quotas/oracle, actual test
nodes, all budgets/defaults/timing and workflows remain unchanged. No Native/run.

Initial local checks caught a shadowed origin name and mocks still targeting the
public rather than new private helper; corrected before final controls. Oversize
reader control was corrected to assert its EXISTING code4 handling rather than
expecting the internally caught ValueError to escape. Ruff and source-control
transform findings were corrected; these were local verification failures, not
new actual Native results. Old actual FAILs and qualified PASSes remain intact.

Reproduction from works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_agy_origin_report_controls.py
uv run --locked python ../probes/TASK-028/size_agy_failure_schema.py
```

Log/source results: agy-origin-and-report-controls.log,
agy-origin-and-report-source-controls.json,agy-failure-schema-sizing.json.
Original reviewer assesses coherent source before manager's next actual
functional validation. No sufficient3s Native/delivery/timer success is claimed.
TASK028WORK/all-five+cycle pending/TASK016held/LICENSEfac6 preserved.
