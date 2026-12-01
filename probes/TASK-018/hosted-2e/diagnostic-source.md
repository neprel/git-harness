# TASK-018 seven-failure diagnostic source preflight

Original reviewer/1. No corrected Native execution or hosted push yet.
Preserve actual2e seven failures and four passes, especially the one globalcycle.

## Minimal changes

Existing native_isolation support gains a small data-only failure summary function:
case, exception type, source file/line/frame (last4), static stage, controller exit,
and optional original-worker PID/birth-match/alive/status. Max2KiB. No exception
message/body, full path, argv, provider request, transcript, profile or credentials.
Each failed capsule writes one fixed facts file in its existing pytest case root.
Claude/Pi read already-written controller failure JSON before asserting exit;
Claude/Agy preserve original exception source coordinates. Codex samples timer
alive once at the original assertion point, then records PID/birth/status only on
failure; it still asserts that same observed value isFalse, no wait or relaxation.
OpenCode replaces raw stdout/stderr failure output with bounded facts.

Existing runner owns a fresh pytest basetemp and shallowly collects at most11
facts files of at most2KiB into its existing count/hash report before directory/
container removal, including pytestfailure. No new broker, registry, diagnostics
framework, product runtime interface, Native client mode, model, quota or budget.
Three meaningful portable controls cover content exclusion, export-before-removal,
and actual fixture truncate/publication interleaving.88targeted controls PASS8.14s;
Ruff/format299 and actionlint PASS;18Native nodes collect only. Full portable check
is pending separately. Runtime111sourcefiles/wheel237d are unchanged.

Concrete OpenCodefamily fixture correction: command file is written to its own
pending sibling and atomically replaced. Maintained Node fixture pollreads only
the published name. Real-I/O interleaving regression fails old2e route with
JSONDecodeError and passes current route; no Native/Node/model execution needed.
Initial probe failed to import tests because scriptpath omitted works/; corrected
explicit sourcepath and retained both logs. No readiness/availability or lifecycle
assertion is relaxed; OpenCodecustomtargetunknown remains a failed observation.

## Exact diagnostic execution proposal

failed-nodes.json fixes7nodes across5fresh private LinuxARM Docker containers:
Codex1, Claude2, OpenCode2, Pi1, Agy5Maindelivery1. Exclude OCsend/cold,
Agy4Maincheckpoint and the passing globalcycle. Existing controller/provider/
ownership/history/normal-exit/assertion/audit budgets stay unchanged. Direct
pytest explicit client/manifest/nodes, no acceptance-map mutation or partial
required-gate PASS claim. Driver bounds120/360/240/180/90s for those five groups,
no retry. Export existing JUnit counts and bounded facts in failurefinally before
removal; verify exact inner exit/no mounts/networknone and actual containerabsence.
Raw console uses an unnamed temporary file and is never exported.

Data-only prepare_diagnostic.py verifies retained base456eb1... (old prepared50
image deletion remains historical), copies current source/test tree and exact
universalwheel237d, reinstalls it, verifies all111installed runtime bytes against
source, and provisions the unchanged combined pins in a new private path.
Existing base has Python3.12.12/tmux/OpenSSL/strace and uv0.9.30, all observed without
Native execution. Local diagnostic uses that existing tool, explicitly not CI's
pinned0.13.0 or hosted-completeness proof. No new dependency/pin/installer or image
publication; no user files mounted/configuration changed. New data image may be
prepared separately; no Native before original exact source preflight and image/
111byte provenance success. Reuse sourceassessed networknone/loopbackDNS/2CPU/2GiB/
256PID/capdrop+SYS_PTRACE+NET_BIND_SERVICE/privateClaudehosts/audit constraints.

Final genuine hosted required gates still need actualPASS. Diagnostics do not
skip/green a requirement or reopen/replay the accepted globalcycle. Whole018OPEN,
no tag/upload/account change or rootLICENSE edit. Observed causes only; no guessed
runtime/budget fix, broad update-request investigation or new queue/nested variant.

## Independent source review — reviewer/1: correction required

Exact `5626416622edd3a932e42ca8211cf4b37c304baa`; hold targeted Native execution
until D1 below is closed and exact image/current-wheel provenance is verified.
Task remains with original developer/1; previous seven failures/four positives
remain unchanged. No failed-node actual execution was performed by reviewer.

### D1 — report parse failure bypasses container removal

In `run_failed_diagnostics.py` finally, successful docker cp is followed by
unguarded json.loads/read/write before docker rm and absence verification.
A malformed exported report raises JSONDecodeError and leaves the stopped private
container in place; report I/O failure has the same control flow. Required failure
cleanup must still remove the owned container when diagnostic export fails.

Independent actual Python-only control executes the exact submitted AST finally
body against one no-network container whose Python child writes `{` as its report.
Observed JSONDecodeError and container still present, before reviewer removed the
exact owned container; original inventory restored ([result](review-diagnostic-cleanup.log),
[reproducer](review_diagnostic_cleanup.py)). Native/model invocations0. This is a
concrete failure-cleanup defect, not a new diagnostic framework requirement.
Minimal correction: capture/report export/parse/write failure, unconditionally
attempt owned removal and absence verification, and preserve failed diagnostic
status. Regress the malformed-report path with Python only; do not replay Native
merely to verify this fix. Keep processing independent selected cases when export
fails, consistent with the submitted finite failure-finally intent.

Other inspected source is qualified PASS: static bounded failure facts, controller
JSON before exit assertions, strict original sampled timer-alive assertion and
unchanged Native/provider budgets. Exact selected7 nodes across5containers exclude
all4passing nodes, including global cycle; selection is diagnostic only, not a
partial required-gate pass. Local retainedbase/uv0.9.30 qualification is explicit;
CI pin remains0.13.0 and current111runtime/wheel provenance remains a separate gate.
No blanket replay, assertion relaxation or product runtime change.

Independent83controls3.05s plus5Claude controls PASS (88 total), Ruff/format299
and pinned actionlint1.7.12 PASS;18 Native nodes collect only. Existing exact
snapshot `/tmp/task018-review-diag-56264166/works`. Source control logs:
[83 controls](review-source-controls.log), [Claude](review-source-claude.log),
[actionlint](review-source-actionlint.log). Atomic route real-I/O interleaving
independently reproduces old EOF and corrected PASS ([result](review-atomic-route.log));
no Node/Native/model execution. Full suite not repeated by reviewer before this
blocking driver finding; targeted controls do not cover D1. No source/product/
owner/peer edits, push/tag/publication/account action. WholeTASK018 remains open.

## D1 correction and concrete preparation result

Original reviewer1be6516e reproduced malformedreport parsing bypassing container
removal in the diagnostic probe56264166; own Python-only retainedcontainer was
removed by reviewer, original inventory restored. No Native execution occurred.
Corrected export parsing/writing is inside try/except with unconditional nested
finally removal and absence inspection, explicit failedstatus and independentcase
continuation. Driver exit is nonzero for any failed Native/driver/export/cleanup
record; no partial required-gate PASS claim. Actual Python-only exactASTfinally
controls: malformed JSON, missingreport, unwritableexport, validreport all remove
containers/verifyabsence and preserve failure0/1 status correctly; inventory restored.
First correctedcontrol found DockerCLI lowercase `no such object` vs old uppercase
check; comparison now uses lowercase, both logs retained. Four controls Native0.

Data image first failed only because /opt/task018 parent was absent, after111
byteparity succeeded; retained diagnostic-build-initial.log. Recipe now creates
that new private parent explicitly. Actual data image e7a8b1f7a4738f2647b74045f5a427a5
241bdef25276378f7143ac85d3dcd4cb built with all unchanged pins; no Native executed.
Full image/base/wheel237d/111parity/tool qualification in diagnostic-image.json.

Final portable source3390PASS101.42s/18Native deselected/0skip/51oldwarnings,
85.09723261032161truebranch/report0 (portable-source.json/full log), Ruffformat299
PASS. Product111runtimefiles and wheel remain unchanged. Native/diagnostic actual
execution remains gated on original corrected D1 source preflight.

Hosted2e workflows completedFAIL. CI Linux3all/mac3.11+3.12portablePASS; Mac3.13
cancelled with explicit hostedrunner acquisition/capacity annotation. Release
Linux3all/mac3.11PASS; Mac3.12/3.13cancelled with same recorded capacity notices.
No inferredPASS, billingcause or runtimebudgetfix. ci-status/release-status retain
exact public annotation text. Genuine final hosted gates remain required.

## Independent D1 closure and finite image preflight — reviewer/1

Qualified exact `7405bf9eeba0853412da88516ebdaa38a2f3e5e1` SOURCE/PREFLIGHT PASS.
D1 CLOSED; prior finding/reproduction remains intact. Export/parse/write failures
are captured, removal runs unconditionally, absence inspection runs even after
removal failure, diagnostic status/aggregate exit remain failed and independent
cases can continue. Independent exact submitted Python-only controls verify four
actual containers: malformed JSON/missing report/unwritable per-case export/valid
report all removed with absence verified, original inventory restored; first3
failed status and valid false ([results](review-corrected-cleanup.json)).
No Native client or model was executed by reviewer.

Independent offline Python-only inspection of exact image
`sha256:e7a8b1f7a4738f2647b74045f5a427a5241bdef25276378f7143ac85d3dcd4cb`
verified all391 tracked works files against7405bf9e, all111 installed runtime files
against source, exact wheel237d698b full SHA, all five client versions/executable
hashes/lock or Agy pin hashes, Node22.19.0 executable hash and exact Pi addon hash.
ARM64 architecture and retained456eb1 base RootFS layer prefix independently match.
The image diagnostic driver is not invoked; the corrected probe driver stays on
host. Runtime tool reports uv0.9.30, explicitly qualified local diagnostic only;
CI remains0.13.0. Image-control container removed and inventory restored.
[Full provenance](review-diagnostic-image.json), [reproducer](review_diagnostic_image.py).
No new image built/tagged, Native invoked or network enabled by this inspection.

Independent exact archived snapshot `/tmp/task018-review-diag-7405bf9e/works`:
88targeted controls PASS8.63s ([controls](review-corrected-controls.log)); full
3390PASS105.67s/18Native deselected/51existing warnings/zero failures/errors/skips
([full](review-corrected-full.log)). Unchanged report_ci exits0
([report](review-corrected-report.json)); truebranches4551/5348=85.09723261032161%,
combined90.52 separate. Per-file branch sums/denominator/excluded47 checked
([totals](review-corrected-coverage-totals.json)). Ruff check/format299 and pinned
actionlint1.7.12 PASS ([log](review-corrected-actionlint.log));18Native nodes collect
only. No runtime/package delta from independently accepted237d current wheel.

Finite source/image preflight has no remaining blocker for exactly seven failed
nodes in five new private LinuxARM containers, existing120/360/240/180/90s driver
bounds and unchanged provider/model/controller/audit limits. It excludes all four
passing nodes, including the actual passing global cycle. Preserve strict failure
assertions and bounded facts/export/removal guards. This is a diagnostic selection,
not a partial required-gate pass, blanket retry or authorization to replay passing
proofs. Execution coordination remains with manager; genuine final hosted/native
gates and wholeTASK018 acceptance remain open. Reviewer Native/model/push/tag/
publication/account0. Owner AGENTS/LICENSE and peer evidence unchanged.

## Independent actual diagnostic evidence assessment — reviewer/1

Qualified evidence assessment: seven selected nodes/two local OpenCode PASS/five
FAIL/zero errors or skips, across five private containers. Whole diagnostic FAIL
is preserved; no requirement/task or full hosted closure. Reviewed exact selected
nodes, prepared e7 image provenance, per-client JSON, aggregate and driver log.
All per-client exports match aggregate, inner/start/pytest exits agree, report
exports/removals0 and recorded absence true. Independent Docker inventory finds
no remaining container from exact e7 image. Source/records show initial four
passing nodes/global cycle excluded, no automatic retry. Duplicate identical
facts match pytest current-directory symlinks; unique fact counts agree with
failed testcase counts. Counts and input hashes bound in
[review record](review-diagnostic-actual.json). No native replay by reviewer.

Failure locations verified against the exact7405/e7 source:
- Codex660->398 is resumed.finish; sampled original timer aliveTrue/birthTrue/
  running after required Coreexit and Native/TUI gone checks. Earlier hosted
  first-close result stays distinct. This is actual incomplete worker cleanup,
  not demonstrated zombie/death-delay closure; cause remains unknown.
- Claude ordinary443 is the bounded ordinary onboarding TimeoutError, without
  retained UI evidence to establish a more specific cause.
- Channels channel_tls23 is existing OpenSSL lookup refusal. Source confirms
  parent portable workspace PATH is private-bin only. Independent offline
  Python-only data check confirms /usr/bin/openssl exists/is executable in e7
  and private-only PATH cannot resolve it. This supports the narrow fixture
  prerequisite correction, not a new dependency or protocol/runtime fix.
- Pi342->207->189->182 fails required /quit echo observation before sending Enter;
  no terminal/model cause or successful quit inferred.
- Agy609/stagewatcher fails actor-closed/primary-exit after its bounded overall
  loop. No narrower watcher/callback/provider cause or completed exit inferred.

OpenCode family/cases local passes are accepted as bounded positive evidence;
original hosted custom-target unknown cause/closure is unproved. Prior hosted
four positives, strict assertions, failed outcomes and capacity cancellations
remain qualified. New source or further finite Native execution requires existing
original source assessment/manager coordination, not blanket replay. No product
or budget change/reviewer Native/model/push/publication/account action. Existing
OpenSSL data-control container removed and original inventory restored. No raw
console/profile/provider body inspected or retained in this review.
