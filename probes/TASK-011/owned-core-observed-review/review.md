# Observed remaining-full preflight

Reviewer: reviewer/1. Submission652dd34 requires fixture correction R1 before
native execution. No product defect or historical startup cause is attributed.

R1: constructor still replaces original helper outcome when the liveness helper
returns False/None instead of raising NoSuchProcess. After checking ppid it uses
assert process_alive(helper) is True. Exact AST constructor fake with valid
parent/intent, process_alive False or None, and original Core5 at simulated25s
fails immediately at0.5s with an empty AssertionError, before Core exit/caught
exception. In the complete fixture this can enter forced cleanup before the
intended original refusal capture, defeating the approved truthful-helper-exit
objective. Existing added smoke covers only psutil.NoSuchProcess, missing these
ordinary non-positive liveness outcomes.

Keep positive birth/parent/liveness checks mandatory before accepting self.proof
or any native view. Treat non-positive helper observation as unverified diagnostic
state while observing the original Core/helper result within approved27/95;
do not publish it as authority or weaken native bootstrap guards. Cover False
and None as well as NoSuchProcess; then freeze the exact corrected capsule.
This is fixture-only correction, no new scenario or timeout/product change.

Original liveness-repro.json records exact652dd34 results. Reproduce from works/:
uv run --locked python ../probes/TASK-011/owned-core-observed-review/repro-liveness.py.
Only AST/Python fakes run, with no actual subprocess, Core, Docker or native
client. Original captured failure/evidence remain unchanged. Remaining whole
source/bootstrap/mock checks continue independently; no native clearance yet.

## Other exact source/bootstrap checks completed

No additional blocking finding identified. Exact652dd34 isolated snapshot at
/tmp/git-harness-review-TASK-011-observed-652dd34/works:

- static-bootstrap.json verifies all8filehashes/compilation, exact embedded
  controller/exporter/protocol/observer, exact dba archive/wheel72 runtime bytes.
  Bootstrap equals identical native prefix with full invocation block removed;
  AST0native calls. All14 recorded bootstrap artifacts match SHA and exact Git
  bytes. Real installed.pth/Python-I product72/caught5 health is separate/removed,
  provider0/copy0/containerremoved. Reviewer does not execute Docker/native.
- Independent exact callback19negative DTO+6MAIN6TITLE HTTP/SSE, semanticBUSY and
  real HistoryStore A=C/B-isolated smoke passes (protocol-smoke.json). No change
  to protocol35d68cdc/exporter8911bc9d/driver e952e95e; their earlier independent
  full preflight/failure-path checks remain applicable to unchanged bytes.
- Exact current constructor fake NoSuchProcess cases at1s/25s and inventory
  disappearance pass (controller-smoke.json). They do not cover the separately
  reproduced R1 False/None outcomes. Observer smoke independently proves capture
  after the existing finally cleanup, original caught5 unchanged and bounded
  fields/export-failure behavior (observer-smoke.json/stderr); observer80422086
  itself unchanged.

Whole source diff from reviewed2a full fixture adds only installed observer/health,
constructor/inventory disappearance handling, actual exception retention, and
manager-approved27 startup observation capped by unchanged95/103/120. Original
parent/birth/native argv/peer/root/SIDFD/receipt positive predicates, current MAIN
classification/BUSY/pending/uncertainty/completion, B isolation/A-C shared import,
late-owner/history/cleanup guards and4views/6USER/12HTTP scope remain. No product
source/config/pin change or specific historical startup cause is claimed. Real
bootstrap setup health does not substitute for actual original refusal capture.

R1 is the only preflight blocker. Developer acknowledged and is preparing the
bounded fixture-only correction; exact corrected freeze/reproduction verification
still required before the manager's ONE conditional full execution. No native
resource was used and no repeat/new scenario or wider budget is authorized.
