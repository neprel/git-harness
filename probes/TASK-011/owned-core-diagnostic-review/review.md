# Short request diagnostic preflight

Reviewer: reviewer/1. Submission38adf6d. Preflight requires correction R1 before
native execution. No other blocking source finding identified. No native/Docker
invocation during this review; no product edit or change to authorized scope.

R1 — mandatory evidence export can be skipped or fail without failing the driver.
run-owned-core-diagnostic.py performs container-to-host evidence copy in the main
try after docker exec, with check=False. A TimeoutExpired skips that copy and
finally removes the container, permanently losing any available finally exports.
A nonzero docker cp after successful exec is ignored and driver can exit0. Both
contradict the manager's mandatory failure-finally evidence requirement and the
preflight's explicit incomplete-export failure rule. Correct the driver so it
attempts bounded evidence copy before guaranteed removal on timeout/error too,
records unavailable/incomplete copy, and cannot report success after copy failure.
Keep the45/55/80 budgets and ONEview/ONEuser/MAX3HTTP limits unchanged.

Independent exact-driver fake subprocess reproduction from works/:
`uv run --locked python ../probes/TASK-011/owned-core-diagnostic-review/repro-driver-export.py`.
No actual subprocess/Docker operation occurs. timeout-repro.json preserves the
initial reproduction; driver-repros.json records timeout and copy-failure cases.
Timeout case attempts no evidence copy then removes container. Copy-failure case
records cp exit1 but returns driver exit0. Developer notified through native
messaging and has acknowledged/prepares a test-driver correction. Original freeze
and evidence remain preserved. Return the exact corrected revision/digest for
original reviewer verification; this finding does not authorize native execution.

Independent checks that pass:

- Static AST/literal decoding confirms all five frozen file hashes, embedded
  controller/exporter equality, exact dba5eaf Git archive98c722f5, wheel6317aa8d
  and all72 runtime source members, plus compilation. static-verification.json.
  No capsule execution/generation or native client is needed for these checks.
- Exact capsule callback smoke: three literal synthetic loopback HTTP requests,
  fixed diagnostic reply, full live/final parsed body equality and structural
  latest-user role observation pass. http-smoke.txt. No actual purpose attribution
  is made by this smoke; callback explicitly records purpose unclassified.
- Export helper smoke passes eight known Core/native artifact paths, parsed full
  provider JSON, deliberate failure-finally, link/FIFO/auth exclusion and explicit
  size-limit incompleteness. export-smoke.txt. This helper result cannot substitute
  for the outer driver's missing host-copy failure path.

Source scope reviewed: ONE ordinary installed Core/new native root, actual
parent/helper intent and native backend/TUI/peer/SID-FD bootstrap; ONE CLI idle
message, at most3 accepted strict local requests, no ordinal response hold or
BUSY/queued/uncertainty/resume/import. Completion selects actual root SID history,
exact diagnostic USER/ASSISTANT, same-SID provenance, public/native IDLE and empty
complete queue. Global HTTP ordinal/auxiliary reply cannot satisfy that condition.
All responses use one fixed synthetic reply. Brief background observation does
not request another user turn. Normal/forced cleanup outcomes remain distinct.

Live complete parsed request bodies include roles/last-user/path; headers are
excluded. Controller exports known private WORK/CODEX_HOME before/after cleanup;
capsule finally additionally exports provider requests and private state before
Docker removal. Helper limits8MiB/file and32MiB/export, records incompleteness;
running SQLite copies are explicitly non-atomic. Fresh unmounted private roots,
same pinned image/client/node/source/wheel/foundation, env-i/network-none,
positive audit/denial controls, full-subtree final audit and reject-only local
proxy remain unchanged. No host native help/version/config/history access.

Original failed full-composition evidence remains immutable; this diagnostic
must not claim to identify its lost request2 body. Approved future diagnostic
can provide new directly observed request evidence only. TASK-011/runtime/
capability/native composition and full-objective replay remain unaccepted.

## R1 correction and exact preflight result

Exact e0f8e3e closes R1. Driver SHA1fad1e9170863ffee08bcc78d1075a2fe2654c86a5ea510c4a77f235a65e1d20.
Bounded evidence copy10s is now in finally before bounded removal10s; removal is
still attempted on copy exceptions. Timeout partial stdout/stderr and command
are preserved. Copy failure/timeout and removal failure cannot return success.
A native exit5 remains5 when export/removal succeed. Unknown/unavailable export
is explicit failed evidence, not a recovered complete snapshot.

Independent reruns: exact developer six-case fake subprocess suite PASS
(driver-corrected-smoke.json); original reviewer timeout/copy-failure reproducer
against the corrected driver confirms export attempted before removal and both
failure statuses nonzero (original-repro-corrected.txt). Cases success/native5/
exec-timeout/copy-timeout/copy-exit1/remove-exit1 pass. No Docker/native commands
actually run. All five metadata hashes rechecked; only driver digest changed.
Git diff independently confirms product/capsule/controller/exporter/generator
unchanged, preserving the earlier static, HTTP and helper export scope. See
corrected-static.json. Original R1 failure/reproductions remain unchanged.

Verdict: exact corrected short diagnostic preflight passes. Manager-authorized
ONE execution may proceed with ONE Core view/ONE CLI idle message/MAX3 fixed local
HTTP requests,45controller/55audit/80docker-exec, exact existing pins/image and
private unmounted Linux Docker state. Copy/removal bounds are failure cleanup,
not an increase in native scenario budgets. Preserve full parsed synthetic JSON
and all finally exports/audit/cleanup outcomes and return evidence after any
result. No automatic repeat/full-objective replay or reviewer native run.
This is preflight approval only, not a request-purpose attribution, native
composition/runtime/capability or TASK-011 acceptance.
