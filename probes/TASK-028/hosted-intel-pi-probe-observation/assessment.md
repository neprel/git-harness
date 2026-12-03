# Pi probe observation validation: subprocess expiry, command not exported

Run47052671737 exact reviewedc8ef83dedcd6757ef85cbce4f352ce8cffe3f80f
FAILURE:1 test/1 failure/0errors/0skips49.55s. No outer165 expiry.
Artifact15694080303 macos-pi-1 ZIP SHA256
9c27e1955a70b6b75375cb58f3d4e420e276fd63a6559536eecf3ccc28792718.
Run/head/digest/single original report member and bytehash verified. Raw private
0600/48045B SHA25680a8bf52863c1bb691a3d3c15fe47978d3deedb9082886424fb625d3e6b9f95b.
Darwin24.6.0/x86_64/Pi0.80.6 entryaf302f23/Node22.19.0 binary8dfcb315.
PreparationPASS/nativecaseFAIL/artifactuploadPASS; scoped Linux direct skipped.
No raw transcript/path/command payload/PID/credential/provider contents exported.

## Actual facts and limits

Reported error_type=TimeoutExpired; retained frames are only the last four
stdlib subprocess.run/communicate/_communicate/_check_timeout frames. Capsule221
is the assertion of controller returncode, not the timed-out command callsite.
[Source mapping](source-mapping.json). Actual controller caller/command and numeric
timeout are absent. The private GHA job log does not contain that controller
traceback/argv; it cannot recover missing command facts. Do not infer which Core
operation expired, a specific actual amount, output receipt or physical cause.

Last pre-cleanup observation: target/owner/alive/available/idle allTrue. All startup
warning flagsFalse; all helper diagnostic fieldsNone and all six new probe_error
fieldsNone. Probe was queried and available/idle in that SAMPLE. No retained
wrapped exception since latest state reset is not global absence of errors;
global wrapper bindings can observe existing calls outside state until reset.
Warnings are last retained private-pump text, not full SDK or atomic liveness.
TrustselectionTrue is controller action, not independent authenticated consent.

This run does not reproduce or close the prior busy-probeUNKNOWN failure. No
this-run publiccheck/message/busy/safequeue/history/normalexit/fullSDK assertion
success is exported by these limited facts. Duplicate entries remain ONE test.
No provider count or historical cause inferred. Earlier failures/accepted
Agy902/OC11878 remain unchanged.

## Smallest next observation candidate

Existing controller run_process ALREADY catches TimeoutExpired, retains argv and
partial stdout/stderr privately, then rethrows unchanged. All its current command
sites are Core CLI operations, but the public failure filter omits those private
actions. Propose TESTONLY fixed command/phase code derived from already-available
argv plus bounded scalar representation of the already-passed timeout, in the
existing failure_observation dict. No new callback/clock/query/read/operation,
raw argv/input/stdout/stderr, returned-reason inference or budget change. Preserve
exact subprocess.run arguments/result/SAMEexception and current private actions.
Distinguish known fixed seed/followup/new-turn ONLY by already-available known
controller arguments if necessary, unknown remainsNone. Original reviewer exact
source/privacy/refusal/unknown/call-order controls before any actual follow-up.
Manager scope coordination precedes implementation; no diagnostic or fix included
in this checkpoint. Do not expand/collapse functional/wrapper deadlines without
a demonstrated source defect and approval. No newrun/retry/push/dispatch/local
Native/client. TASK028WORK/PiCodexClaude+allfivecyclepending/TASK016held/LICENSE retained.
