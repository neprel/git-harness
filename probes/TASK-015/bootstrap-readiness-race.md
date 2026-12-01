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
Core/codec cases. Ruff/format4 pass. Full portable verification is in progress;
wholeTASK-015 and actual Native cycle remain open. Original independent component
review follows; no Native replay is requested merely for this concurrency fix.
