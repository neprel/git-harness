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
