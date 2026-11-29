# Provider backend observation preflight

Reviewer: reviewer/1. Freeze1de8cc6 requires fixture correction R1 before native
execution. ea531bd source acceptance remains6645116; this is a verification
counter defect, not evidence that the product actually issued forbidden HTTP.

R1: write_import's no-provider-HTTP assertion uses http_count(), which sums only
provider-state MAIN/TITLE/unknown entries created by the Responses callback.
OfflineProvider.do_GET serves /models and /health without adding provider.requests
or invoking that callback. Such HTTP is invisible to the new absence assertion.
The eight fake observation cases simulate counter increments, not that real
provider blind spot, so they cannot establish zero HTTP for the metadata backend.

Independent exact provider_state/http_count/write_import AST reproduction used
the real literal loopback OfflineProvider GET /models inside a fake actual-write
body, with a fake Popen object (no actual subprocess/native/Docker). Result:
one observed GET200, both fixture/model request counters0, write_import returns
the original result and sets native_import_config_no_provider_HTTP=True.
http-counter-repro.json preserves the concrete failure. From works/ reproduce:
uv run --locked python ../probes/TASK-011/owned-core-provider-review/repro-http-counter.py.
The script reads frozen1de code through Git and never calls actual Popen. No product/native run
or claim that real Codex performs this GET is made.

Record all provider HTTP methods at the real mock request boundary (the earlier
startup-capture parse_request instrumentation provides a checked pattern), then
use that observation for the metadata operation's required zero-HTTP check.
Preserve MAIN/TITLE semantics and existing4views/6USER/12HTTP/95-103-120 bounds,
one actual-write backend and no new request/scenario. Add a real mock GET counter
regression, not only a synthetic counter delta, and freeze corrected hashes.
No product change, config/feature disable, timeout increase or owner approval
is required for this fixture observability correction. No native clearance yet.

## Corrected freeze accepted: 12e513b, reviewer/1

R1 is closed for this exact preflight. The real Handler.parse_request boundary
now records every successfully parsed method/path before dispatch and atomically
publishes the count. C write compares this count; the full fixture also enforces
the unchanged 12 HTTP ceiling against it. MAIN/TITLE classification is unchanged.
Independent exact parser/controller regression records GET /models while the old
model counter remains zero, refuses the false absence claim, and preserves the
original result in the no-HTTP control. Both paths restore Popen. Eight existing
observation cases and the unchanged protocol's 19 negative cases plus six MAIN
and six TITLE mock callbacks pass. These are Python mocks, not native runs.

Independent check-r1-freeze.py verifies all eight frozen file hashes/compilation,
embedded components, exact source archive and all 73 wheel runtime files against
ea531bd. Bootstrap is exactly the new capsule with the native block removed and
has no audited native call. All 15 bootstrap raw files match SHA and committed Git
bytes; executed driver matches frozen bootstrap. Installed 73-file/PTH health,
separate removed synthetic exception, provider HTTP empty, no mounts/network none,
copy success and container removal are verified. See static-bootstrap-r1.json.

The earlier package/source checks are also complete: installed smoke hashes match,
executor raw 2223 macOS and 2223 Linux checks (five native checks excluded each)
were inspected, and Linux branch coverage recomputes to 85.990466%. The independent
exact-artifact distribution check passes all 29 checks (distribution.txt). Full
matrix was not repeated; focused independent source acceptance remains 6645116.
Earlier static-bootstrap-gates.json describes original 1de8cc6, including R1 then
open; it is preserved. Original failed observer evidence remains unchanged.

Clearance is limited to the manager's ONE conditional fresh coherent full run:
source ea531bd, wheel 5ecc9dd6, frozen capsule a6c10b7a, controller ed83f85d,
bootstrap 8134c91a; four views, six USER/MAIN, at most six TITLE and twelve total
HTTP, 95/103/120 seconds, startup observation 27 seconds inside 95, and exactly
one bounded actual-C-write metadata backend with no TUI/thread/provider HTTP.
No automatic retry or new scenario. Return raw success/failure/cleanup evidence
for independent review. Reviewer native/Docker invocations remain zero. This
accepts preflight only: native imported-C resume/context/prefix/finalization and
full TASK-011/CHANGE-008 acceptance remain pending. No runtime capability changes.

## Native result qualified, not accepted: 0eb63d5

Independent offline review verifies all 394 raw SHA manifest entries against
committed Git bytes and reruns audit_network on the copied syscall trace. Exact
executed capsule matches cleared a6c10b7a. All three exports are complete; private
Docker had no mounts/network none, copy succeeded and container was removed.
See native-qualified.json. No reviewer native invocation or replay was made.

Actual C metadata child325 exits0 and is recorded gone, with unchanged all-method
HTTP count across write. New rollout header contains destination provider fixture.
Ordinary C resume registers fresh expected SID with direct loaded root, native
writer FD and original timer. Actual request07 contains all five prior USER and
completed ASSISTANT pairs plus current IMPORTED input. This qualifies imported
startup and context loading, not completed C turn or normal C finalization.

The actual body fails the frozen classifier. Independently changing ONLY nested
turn metadata thread_source to user makes that same body pass all remaining
classifier terms for exact C SID/current marker. Original body and imported
header omit that optional field. This supports a narrowly scoped fixture
assessment; it does not authorize adding product metadata to satisfy a mock.
Pinned omission flow still requires source assessment before accepting a revised
classifier. Manager-authorized source-only proposal may accept absence only for
the known sealed imported C root/current marker while preserving all other exact
SID/turn/model/stream/last-user/schema guards and rejecting explicit wrong sources.

Five MAIN and two TITLE bodies succeed; five parsed C bodies are rejected. The
all-method ledger records THIRTEEN POST attempts against a TWELVE ceiling. Only
twelve bodies were stored; the thirteenth is a request-limit rejection with no
stored body. This is an explicit ceiling breach, not an accepted native run.
C has one user and zero replies at bounded controller failure. Backend349/TUI369/
timer427/Core345 require forced cleanup; known remaining is empty. No claim of C
graceful flush, completed reply, final sync/prefix or full task acceptance.

Keep this failure immutable. The source-only correction should stop on the first
saved unknown request and preserve actual attempts/rejections rather than wait for
completion while native error retries continue. No budget increase, config/retry
flag change or automatic native retry is cleared. Original source acceptance
stands; new source/fakes/bootstrap/exact preflight and manager coordination are
required before another bounded native execution. Old8fa cause remains unknown.
