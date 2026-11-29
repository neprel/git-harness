# Retained-evidence diagnosis before fixture correction

TASK-011 /8fc504f, reviewed b5adbe7. Source and saved evidence only; no native
execution or fixture/product changes. Machine facts in owned-core-failure-diagnosis.json.

The concrete defect is selecting the response hold by global provider request
ordinal rather than the intended BUSY user turn. Generator response() writes
whole-request substring flags and holds sequence==2. Source controller waits
for busy-provider-entered plus the unchanged product Activity.BUSY condition.
Request2 has IDLE/noBUSY/no reply1. Request3 has IDLE+BUSY+reply1. Actual CLI
acknowledges BUSY and PTY displays reply3; no displayed reply2. Thus the held
request is not the intended BUSY input. Request bodies1/2 have distinct digests;
this proves different JSON, not a specific retry/continuation/title purpose.

Exact request2 purpose is UNRECOVERABLE from these exports. Whole accumulated
request flags do not expose roles, latest user input, instructions, stream,
metadata or thread association. Raw bodies existed only in OfflineProvider
server memory and were not exported; container is removed. Trace intentionally
uses-s0, so it cannot reconstruct HTTP payload. SHA256 cannot reconstruct input.
Local checked native source supports background title requests (active-input-
source/app_event.rs366 andapp.rs637; core session.rs1755 thread_title), but this
is only a possible source behavior, not attribution of actual request2. No
continuation/title/retry claim is justified for this run.

The concrete latest-user requirement for a future fixture is therefore: parse
Responses input structurally, preserve role/order/text, extract the LAST user
message only, require its complete text to equal the intended synthetic BUSY
marker, and record the result/raw request before holding. Whole-context BUSY
substring must not count; prior BUSY text can occur in later requests. Malformed,
unsupported or ambiguous input must be recorded as unclassified, never guessed.
This is a test oracle proposal; native compatibility remains unverified until a
separately reviewed corrected objective. Keep actual product BUSY assertion and
all original deadlines. No broad native behavior/config change follows.

Fixed6request counters also assume1request==1turn. These did not identify the
extra request and cannot simply be raised or silently reinterpreted. Preserve
the finite manager resource boundary; any corrected composition objective must
state its request/turn bounds explicitly. No replay is authorized by diagnosis.

Future export correction is test-only: original raw provider JSON plus path and
sequence (no authorization headers), request classification, bounded sampled
probe public values; known selected target descriptors/runtime proofs/worker
records/Core history and known captured native home rollouts/index/config/hook
files into evidence in finally, BEFORE container removal. Export after cleanup
also on assertion failure, record absent/unreadable/truncated separately. Keep
startup/current checkpoints separate if desired by existing proof objective.
Use only fixture-created roots/known selected files, no host/owner/native mount
or ambient PID census. Native source/pins/wheel/config/trust remain unchanged.
The original exports and omissions remain immutable evidence.
