# Ready publication and temporary bootstrap directory race

TASK-015 concurrency/cleanup correction authorized by manager; no requirement
change, Native process, model call or new framework. The nested two-instance
composition exposed a background worker returning ready then losing its lease.
Initial captured child traceback identifies atomic_json -> _fsync_directory ->
os.open(bootstrap.parent) FileNotFoundError after the parent removed its consumed
TemporaryDirectory. That diagnostic was displayed during the failed nested test;
its scratch log was later removed by pytest retention and is not claimed as a
retained raw file. The separate deterministic red run is preserved below.

## Cause and bounded correction

atomic_json previously fsynced the temporary file, replaced the published path,
then reopened path.parent for directory fsync. start_background can observe the
ready JSON and verify its live worker lease before that reopen. It then returns
and deletes its temporary directory; the child's reopen fails and worker finally
removes its otherwise valid record. A peer stop was not the cause.

Open the existing parent directory BEFORE replace and retain that FD through
fsync. Normal durable publication still fsyncs the full file before replacement
and the same directory afterward; descriptor closure is in finally. Windows
retains its prior directory-fsync omission. No ownership/protocol/timeout/cleanup
relaxation is introduced. A narrowly special readiness protocol/file/ack would
add coordination that is unnecessary for this demonstrated path-lifetime race;
the existing publication primitive can retain its required directory handle.

## Deterministic regression and composition evidence

Existing test-only worker_program.py gains --wait-bootstrap-removal. Only in that
mode, its replace boundary waits after publishing the exact bootstrap until the
parent consumes/removes that directory, under the existing finite3s budget.
The real parent uses start_background without a special production branch. The
child prints its existing JSON only AFTER ready publication fully returns.
Before the fix, the log was a traceback and test json.loads failed; exact
[red run](bootstrap-race-before.log) is retained. Afterward, it prints the correct
worker PID/ID and its verified lease remains running until explicit cleanup.
This is actual local process evidence, not synthetic counter matching.

The separate Core/codec test executes the requested portable
OpenCode->Codex->Claude->Pi->Antigravity->OpenCode cycle twice, preserving exact
canonical events and verified candidates without duplication. Modeled native
owner receipts use real disposable local process identities, then end before
each switch. Native ancestry/enrollment/live continuation is NOT claimed.

Nested agents/developer/1 and2 use separate configured DIR/FILE targets and
actual Codex/Antigravity materializations. One foreground and one background
worker use existing worker helpers. Stopping the first preserves the second
worker, exact peer registration/index/events and candidate reuse; stopping the
second preserves both histories and the modeled native owner process.
Initial fixture errors (absolute DIR component, then background record id key)
were corrected; neither is claimed as a product defect.

[134 owning checks](bootstrap-cycle-owning.log) pass6.73s: registration, real worker
lifecycle, interrupted history publication/recovery, synchronization and all22
Core/codec cases. Ruff/format4 pass. Full portable3209PASS103.14s/89.85% coverage (portable-current.log);
wholeTASK-015 and actual Native cycle remain open. Original independent component
review follows; no Native replay is requested merely for this concurrency fix.

## Independent component review — reviewer/1, 2026-12-01

ACCEPT qualified component7b44413081efdd5ffcff17846cc03da8e2c32829. Exact
isolated works snapshot: /tmp/task015-review-7b444130/works. Independent134checks
PASS6.81s; Ruff/format pass all four changed Python files.
[Independent test log](review-bootstrap-cycle-owning.log). Reproduce from works/:
`uv run --locked pytest --no-cov tests/unit/test_session.py
tests/integration/test_worker_lifecycle.py tests/integration/test_history_recovery.py
tests/integration/test_synchronization.py
tests/integration/test_cross_harness_routes.py`. An initial reviewer command used
the nonexistent test_registration.py filename and collected zero tests; corrected
test_session.py command above ran the full134. No product failure followed.

Independent direct boundary experiment compiled the previous atomic_json function
from git7b444130^ into an isolated namespace, then used the same replace callback
for each version: after the actual replacement, remove the bootstrap parent.
Previous function raises FileNotFoundError on directory reopen; submitted
function returns successfully after fsync of its preopened handle. The checked-in
real-process regression independently passes the actual parent-consumption/worker
lease path. Existing file fsync-before-replace and directory fsync-after-replace
remain; opened directory FD closes even on replace/fsync failure. Windows keeps
its previous omission. No bootstrap protocol, receipt, owner, timeout or cleanup
policy change is introduced. No blocking source defect found.

Two portable cycles traverse all five owning codecs through Core and verify
unchanged canonical prefix, readback and candidate reuse. They intentionally
contain no new native turns; no accumulated Native suffix or live enrollment
claim follows. Nested configured targets verify separate Codex/Antigravity
materializations and real foreground/background worker cleanup while preserving
peer descriptor/index/events/worker and both histories. Fixture owner receipts
are modeled; actual Native ancestry/configuration/queue/continuation is separate.
The repeated cycle/nested portable component is accepted within those limits.

Whole TASK-015 remains open: this component does not establish the approved
actual Native five-switch cycle, hosted gates or release. Existing prior findings
and failed experiments remain preserved. Reviewer Native/model executions:0.
No product, LICENSE or peer file edits by reviewer.
