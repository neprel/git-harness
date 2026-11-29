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

## R1 correction closed / exact preflight passes

Exact b5f4d6a closes R1. Helper False/None is recorded as unverified observation,
not asserted into a secondary failure. Only positive True before AND after the
parent check accepts helper proof; accepting a registered view additionally
requires current positive helper liveness. Parent/birth/native argv/peer/root/
SIDFD/receipt predicates are unchanged. No unknown/dead helper gains authority.

Independent original repro now observes original Core5 at25s in both False and
None cases, with no early secondary assertion (r1-original-repro-corrected.json).
Exact updated constructor/pump six-case smoke covers gone/False/None at1s and25s;
all preserve original Core5 and accept no positive proof (r1-controller-smoke.json).
No actual subprocess/Core/Docker/native executes in these regressions.

r1-static-bootstrap.json confirms all8hashes/compilation. New native capsule
2b461886/controller6beefb40/bootstrap337440a1 are exact metadata. Source archive,
wheel72bytes, observer80422086/protocol35d68cdc/exporter8911bc9d/driver e952e95e/
generator84098485 remain unchanged. Independent AST comparison proves native and
bootstrap bodies differ from reviewed652 ONLY in embedded controller literal;
all callback/isolation/config/health/exports/budget code is identical. Bootstrap
still equals exact new prefix minus the entire native block.

New recorded bootstrap-r1 independently verifies14artifactSHA/exactGitbytes,
real installed .pth/Python-I health/caught5/product72byte equality/separate-and-
removed health record, provider0/copy0/containerremoved/no mounts/networknone.
Reviewer does not rerun Docker/native. Previously independently passed unchanged
protocol/history/observer-after-finally/export/driver checks remain qualified as
recorded above; no redundant native/bootstrap replay is needed for review.

Verdict: exact b5f4d6a observed-full fixture preflight passes; no blocker remains.
Manager's ONE conditional full execution may proceed at unchanged4views/6USER/
HTTP<=12(6MAIN+<=6strictTITLE),95controller/103audit/120exec, startup observation27
inside95, exact pins/private unmounted Linux Docker/audit/finallyexports/R1driver.
Product15/5 deadlines unchanged. Return any result with complete original cause,
raw artifact/proof files and cleanup evidence. No automatic repeat/new scenario/
expanded budget or further startup-only loop. Original8fa reason remains unknown;
this corrects a fixture liveness observation, not that product/native failure.
No product/runtime/capability/TASK-011 or CHANGE-008 completion acceptance.
