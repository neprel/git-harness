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

## Imported-source fixture preflight accepted: f6850d1

Independent source inspection confirms optional analytics ThreadSource flows by
clone through turn metadata into response metadata whose serde skipNone omits
None. All three new pinned source files match SHA256, Git blob identity and frozen
Git bytes; MIT matches preserved upstream license. This explains the actual absent
annotation without changing product requirements or ownership proof.

The exact protocol diff adds absence only for sealed_import_sid equal to selected
SID and current LAST user IMPORTED. Explicit null/wrong/subagent/title sources
still fail. Controller publishes that fixture label only after existing native
root/direct/parent/ephemeral/owner/writer-FD checks, exact expected fresh C identity,
and current prefix length/hash matching public import cursor. Existing completion,
context, prefix and normal finalization assertions are retained. Wait checks saved
unknown before completion predicate; this is early abort, not physical native
retry prevention. Actual HTTP accounting and ceiling remain unchanged.

Independent runs pass old19 negatives/6 MAIN+6 TITLE callbacks, actual C absent
source and title DTO,16 new refusals,3 exact wait cases,6 prefix-label cases and
6 constructor liveness cases. Eleven top-level helpers and actual all-method
parser/response callback have identical ASTs to accepted12e fixture. Observer,
exporter, driver, product/source/wheel unchanged. No product edits or native calls.

check-imported-freeze.py verifies eight hashes/compilation, embedded components,
archive/exact73 runtime wheel files against ea531bd, bootstrap exact native-block
removal and zero native calls,15 raw SHA/Git files, installed PTH/health separation,
empty HTTP, no mounts/network none/copy0/container removal. Independent outputs
check-owned-core-imported*.json and static-bootstrap-imported.json are preserved.

No further preflight defects found. Clearance is ONLY manager's single conditional
coherent full run of f6850d1: capsule9a9de3c1/controller7b98e6f2/protocolc4180b55/
bootstrapa0281db5, sourceea531bd/wheel5ecc9dd6, unchanged4views/6USER/12actualHTTP/
95-103-120/27inside95 plus one actual-C-write metadata backend0TUI/thread/HTTP.
Purpose: completed C reply/context, preserved prefix and normal finalization.
Return any outcome with all actual attempts/raw/cleanup; no automatic retry,
cap increase or new scenario. Prior13>12 failure remains immutable. Native/task/
CHANGE008 acceptance still pending. Reviewer native/Docker0.

## Whole finite native composition accepted as evidence: 8f1c09e

Independent offline check-native-pass.py verifies all367 raw SHA manifest entries
against committed Git bytes, exact executed cleared capsule9a9de3c1/wheel5ecc,
and reruns the copied syscall trace audit. Three complete exports, isolated
network-none/no-mount driver, exit0/copy0/container removal are verified. No
native replay. The checker initially lacked the tests import path; fixed its
explicit works path before evidence processing, then passed twice (second pass
adds exact canonical marker counts). No native product/fixture edits occurred.

The exact four-view composition finishes expected Core exits0/5/0/0 with loaded
root/native writer FD and original worker stopped for each. A idle wake, real
BUSY queue plus independent lost-response UNCERTAIN one attempt/two actual pending
items, completion/checkpoint and cold captured home qualify. B isolated failed
sync exits5 with original worker cleanup/A unchanged; zero-turn absence is retained,
not claimed persisted cold history. Resume A retains SID with distinct owner,
refuses late old receipt while preserving successor, and actual receiving model
body contains prior four completed USER/reply pairs.

C actual metadata child328 exits0/knownGone/no providerHTTP. New native header
provider fixture and public imported cursor seal match actual prefix. C starts as
fresh ordinary native resume with verified root/SID FD/timer; actual model body
loads five previous completed USER/reply pairs. New IMPORTED user and assistant
occur exactly once, probe returns IDLE and queue empty. Normal Core0/original
worker/native endpoint cleanup and final checkpoint occur. Independent raw native
prefix length/hash verification proves unchanged sealed prefix plus later append.
Final canonical contains exactly six USER/six expected ASSISTANT messages, each
marker once. Frozen assertions also preserve original A native bytes/descriptor.

Six MAIN plus two strict TITLE bodies produce eight actual HTTP attempts, no
unknown/rejection, within twelve. Forced cleanup[], known remaining[], private
exceptions[]. Known process observations are not a global process census; exports
are qualified non-atomic snapshots. Local literal mocks establish finite pinned
Linux ARM behavior, not real model quality or another OS/client version.

The previously failing imported-C native resume/context/completion/prefix/normal
finalizer scenario is now verified for this exact candidate. This accepts the
whole authorized composition as evidence, not full TASK-011 completion, advertised
capabilities, reusable native gate/hosted coverage, other migration routes or
CHANGE-008 synchronization/archive. Manager may prepare remaining source-only
closure work; no more native loops needed or authorized here. Original13>12
failure and missing original8fa cause remain preserved. Reviewer native/Docker0.
