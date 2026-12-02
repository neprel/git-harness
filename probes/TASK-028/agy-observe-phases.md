# Status observe failure: source map and minimum passive facts

Latest actual46892565887 is FAILED2/2. It proves status bridge callback error at
stageobserve, GitHarnessError/expired flag, innermost Budget.remaining120. It does
not prove hash cost, model mismatch or lock contention. Raw private job log has
zero status callback JSON/phase records; there is no finer retained timing.
Setup37s and active durations describe the whole test, not callback operations.

## Mandatory path and boundaries

Status registration.main creates min(DEFAULTS.timeout15,1s), labels stageobserve,
then evaluates its budget.remaining before entering runtime.observe. Observe
creates a Budget from that remaining value and performs:

1. Version validation, then parent(payload)/native_parent: bounded ancestry up to8,
   executable path/size, exact full239817072-byte Mac SHA256 for the matched
   Native ancestor, cwd/UID/HOME/environment. Valid parent path performs one full
   executable hash. Earlier actual-data/model controls already record this count;
   they record no hosted timing. Extra same-size mismatched ancestors can require
   more hash checks, but these have not been demonstrated in the hosted case.
2. ID aliases/UUID, PID/birth and callback stamp, selected target/runtime ownership,
   parent-directory creation, private_runtime metadata checks and view locator.
   The locator's small PID/birth-string SHA is distinct from the executable hash.
3. budget.remaining as the argument BEFORE mutation_lock; lock/read-old-view/
   stale-callback/generation handling and original atomic publication.
4. Captured session/context construction, and optional pane discovery with another
   budget.remaining only if Native environment has TMUX_PANE. The controlled
   fixture explicitly supplies no TMUX variables; this branch is not expected.

mutation_lock uses its OWN monotonic/flock loop and raises lock_timeout at its
session.py source site. It does NOT call Budget.remaining. The current exported
remaining site therefore does not establish failure while acquiring the lock.
Caller above it distinguishes registration.main pre-entry from runtime.observe
pre-lock or optional-pane sites. Exact caller/phase timing was not retained yet.

The failed observe stage precedes Core registration/capture/after_status. Later
runtime.current reads also verify a full executable hash, and Stop observers and
on_stop have independent checks, but they must not be blamed for an earlier
unmeasured observe expiry. No repeated full executable hash exists inside the
normal successful observe path itself. Dropping/caching hash, changing ownership,
or raising callback deadlines is not justified by these facts.

This is the statusLine bridge's1s allocation, NOT the generated Stop
--completed-turn/test SessionStart/Stop observer3s envelope. Product completed_turn
has a separate1s on_stop call. All these existing values are preserved.

## Authorized passive source

Runtime observe keeps its signature/return/guards/Budget and original work. On
an existing exception only, it attaches a private fixed-scalar diagnostic record
and re-raises the SAME exception. No success output/state, new hash/stat/process
query, native request/cache/framework or timeout change. Timing-clock failure is
suppressed solely for diagnostics and cannot replace the original failure.

Registration's existing error JSON adds its existing traceback's caller and this
private observe record. Controller accepts that closed record and exports only:

- callback_caller:1 main,2 observe,3 mutation_lock,4 native_parent,5 parent,
 6 private_runtime,0 unknown; caller_line is the existing source line or null.
- observe_phase:0 before parent,1 parent,2 preparation,3 lock expression/acquisition/
  locked publication,4 post-lock construction/optional pane. Current failure phase
  is partial; other recorded phases completed. No tail duration is invented.
- parent_ms, prepare_ms, lock_ms: elapsed monotonic milliseconds of original work,
  partial for the failing phase, null for unstarted phases. Parent includes all
  parent validation, not an isolated hash benchmark. Lock includes its pre-call
  remaining check plus acquisition/body; lock_entered becomes true only after
  acquiring/entering the original context. A false value alone does not prove
  whether the check or acquisition failed; caller and elapsed facts disambiguate.

Missing record is not a fresh callback or performance proof. Unknown names become
fixed0, malformed phase data is dropped, and raw paths/PIDs/model/credential/
exception messages/transcripts are not added to the public scalar summary.

## Verification

From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_agy_observe_controls.py
```

549PASS11.62s/five-file Ruff+format PASS (agy-observe-phase-controls.log). Existing
outer-expiry control confirms main caller/no observe entry; new inner-expiry
control confirms observe caller/pre-lock/no acquisition and exact user delegation.
Modeled failures exercise parent, preparation, pre-lock budget, acquisition and
locked publication; original exception identity and fixed125/250/125ms facts are
preserved. Diagnostic-clock failure re-raises the original exception. Export
controls reject private/malformed fields and preserve only closed scalar codes.

Whole runtime/registration/controller AST after reversing ONLY these passive
additions matches dc78182e. Native transport, configured hook and all composed
fixture bounds/workflows are byte-unchanged; no added native/owner/hash operation.
Source controls/reproduction: check_agy_observe_controls.py and
agy-observe-source-controls.json. Augmenting all retained actual failure records
with candidate closed fields yields maximum2009<2048, unchanged report cap
(agy-observe-export-controls.json).

No local harness, new hosted run/push/dispatch/retry or paid inference. Original
reviewer checks exact coherent source, then manager coordinates actual validation
if needed. All prior FAILs/cause uncertainty remain; TASK028WORK/all-five+cycle
pending/TASK016HELD. These diagnostics supply no new delivery authority.
