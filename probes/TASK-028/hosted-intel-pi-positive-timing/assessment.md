# Pi positive fixture validation: initial current RPC receive TimeoutError

Run47055827696 exact revieweda4e704e6a65717e8e9137cfb0e98a55f5c5d35dc
FAILURE:1 test/1 failure/0errors/0skips75.52s. No outer643 expiry.
Controller480 FIRST initial a.wait(idle) ->wait233 bounded-observation assertion;
capsule221 returncode assertion. Public check/seed/busy/queue/reload/history/
receiving-context oracles were not reached in this run.

Artifact15694098406 macos-pi-1 ZIP SHA256
d2d9caa45f93ef43164b5415b45dcaf2b1b1272a34d3518bf1a2dfb3032c9f39.
Live run/head/digest/single original report member and bytehash verified. Raw
private0600/49100B SHA2565d9d4916f17d31b6132fbadf0227e2709ebaa03538a7ea808680601c79ad7d8a.
Darwin24.6.0/x86_64/Pi0.80.6 entryaf302f23/Node22.19.0 binary8dfcb315.
PreparationPASS/nativecaseFAIL/artifactuploadPASS; scoped Linux direct skipped.
No raw transcript/endpoint/PID/credential/provider contents exported.

## Decisive first-caught metadata and limits

Target/owner/aliveTrue. Queried probe_available/idle=None UNKNOWN. First retained
wrapped error since latest state reset: phase2/current, kind4/TimeoutError,
site6/protocol.py line137, caller unknown. [Exact mapping](source-mapping.json)
identifies connection.recv in the existing response loop after connect/peer/
endpoint check/sendall in source order. This records receive expiry, not a
specific cause. Neither pending-buffer size nor numeric remaining timeout is
exported: zero response versus partial response versus waiting for stream close
cannot be distinguished. No new15-second latency claim or deadline increase is
justified. No overall controller603/capsule628/runner643 expiry is reported.

Metadata is FIRST CAUGHT AMONG THREE WRAPPED CALLBACKS since lateststate reset,
not global first exception; source point is LAST KNOWN allowed frame, not an
entire authenticated traceback. Startup warning flagsFalse/helper fieldsNone
mean no matching text in the last private pump, not proof all SDK state healthy.
Trustprompt/selectionTrue is controller action, not an authenticated consent
receipt. Owner-alive and view_exitedFalse are separate last samples, not an
atomic process/event-loop responsiveness claim. Pre-cleanup snapshot preserves
these facts; duplicate entries remain ONE test.

This initial receive timeout neither closes nor reproduces the earlier busy-
probeUNKNOWN path after provider-held. Old unknown-command TimeoutExpired is
also not identified retroactively. No provider request count, later functional
success, actual SDK support or historical physical cause inferred. Previous
Pi failures and accepted Agy902/OC11878 remain unchanged.

## Next source investigation, no further deadline expansion

The controller pumps its Native PTY once before calling the synchronous state()
probe and also waits synchronously for Core CLI subprocesses. Node may need to
service output and Unix-socket callbacks in the same event loop. Investigate
ordinary Node/Python PTY/socket backpressure as a SOURCE-SUPPORTED candidate using
only controlled processes and actual existing bridge code where useful. Do not
claim actual hosted terminal backpressure without evidence, weaken peer/path/
SDK/ownership checks, change budgets, or add another broad diagnostic framework.
A concrete minimal fixture interaction correction requires source counterexample
and manager coordination/original reviewer before an actual follow-up.
No product/fixture edit/newrun/retry/push/dispatch/localNative in this evidence.
TASK028WORK/PiCodexClaude+allfivecyclepending/TASK016held/LICENSE retained.
