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
