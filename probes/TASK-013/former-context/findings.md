# Former native context reuse

Product `3ebeac7bf07dac4f6413d0bbf888ec364edd06b5` implements the manager/reviewer
source-scoped CHANGE-004D4 follow-through. No new public/internal request fields,
persisted schema, native responder parser or authority-recovery path.

`session.retained_native_sessions` filters existing typed retained enrollments by
exact canonical target, harness and SID, preserving captured launch directory and
enrollment. Owner/invocation stay absent: these are former-source read/probe
locators, not selected/current ownership evidence.

History keeps its selected-source native_session/binding path first and unchanged.
Only former sources use retained references. A unique locator is used directly;
multiple references are equivalent only when target/harness/SID/launch/boot/
namespace/native PID+birth and full ResponderIdentity (including opaque identity)
all match. View token/Core label/runtime/transaction differences do not change
that read locator. A lexical transaction tie-break gives an order-independent
representative, never latest/current authority. Different or unprovable contexts
return explicit uncertainty before native I/O. This records incomplete support
for unresolved origin ambiguity, not a new permanent policy. Actual adapter result,
native identity/captured cwd, events/provenance and cursor remain freshly validated
by the existing read path. New-write/materialization contexts are unchanged.

Launch guard probes selected context and every distinct retained enrollment,
including repeated SID with different activation references. Only exact duplicate
references are skipped. Bare legacy lookup is retained only for otherwise
unreferenced identities. Any available/unknown result refuses launch. Every
successful reference must be checked within the original one shared deadline;
the final registration/history checks are retained. Current selected proof is
still checked before retained references; missing proof is not repaired.

## Verification

183 focused activation/launch/synchronization tests pass, including ten new cases
using real Core enrollment/publication and private-file round trips:

- Former read carries captured cwd/enrollment across a caller context alias and
  rejects a wrong-context native result; no ledger/history mutation.
- Reentered views with identical native context select the same locator after
  reversing ledger order. Unreferenced legacy source behavior is preserved.
- Distinct actual OS process identities and distinct opaque responders are not
  silently equated or tried until one succeeds.
- Missing selected descriptor-keyed proof remains unknown despite retained data.
- A live/unknown second reference for the same SID still blocks launch.
- All distinct references are checked once; modeled elapsed time consumes one
  decreasing budget, including overrun refusal and a bare legacy source.

The preceding immutable1fdb5d8 archive, with its src origin asserted and only the
new test file overlaid, gives8 expected failures/2 preservation passes. See
original-control.py/.json/.log; this demonstrates the actual earlier context loss
and SID-only writer-check deduplication. No installed current-code substitution.
An initial new probe stub omitted the required ProbeResult.reason, causing four
fixture failures; correcting that stub changed no product code. Final focused
183-pass result and full results below are the verified outcomes.

1506 portable tests pass on macOS3.12.13 and isolated Linux ARM3.12.12, no skips,
one deliberate native deselection. Actual branch coverage85.3814%/85.5932%.
Ruff/format/workflow lint, wheel/sdist build and29 distribution checks pass.
All56 package Python/TS files match exact Git revision, wheel and sdist.
See verification.json, mac-full.log/mac-coverage.json, linux/, distribution.log.
Portable container removed; all executor checks ended. No native campaign or
new native capability acceptance; prior native evidence retains its exact revision.

Reproduce from works/: `uv run --locked pytest tests/unit/test_activation.py
tests/unit/test_launch.py tests/integration/test_synchronization.py --no-cov -q`.
`uv run --locked python ../probes/TASK-013/former-context/original-control.py`
checks the preceding source in an isolated temporary works/ snapshot. Full commands
are the existing locked pytest/Ruff/build/distribution workflow and the unchanged
TASK-023 portable Linux driver with exact revision and unused output directory.

## Remaining task scope

This fixes common context propagation only. OpenCode read/write history adapters,
saved-session resume, native backend restart/profile lifetime semantics and the
remaining native/history/macOS/all-route gates are still incomplete. Different
native contexts may require an owning-adapter origin proof before equivalence;
no first/latest/first-success fallback is authorized. No profile is guessed from
the calling shell. Selected-binding, current worker/message, hook owner and new
launch/write rules remain unchanged. Original reviewer assessment required;
TASK-013 stays work/incomplete. Root AGENTS.md/LICENSE preserved.
