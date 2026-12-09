# Final exact8f hosted assessment — reviewer/1

Verdict: NOT READY FOR ACCEPTANCE. Actual macOS Claude Channels testcase fails
starting its background timer: expected exit0, actual5. Root reason/admission
state is unproved. No automatic timer or CI retry; TASK-045 remains work.

CI48293025631 https://github.com/neprel/git-harness/actions/runs/48293025631
completed FAILURE, head5b9579affd0ebd0aab33b26b5e0a036d96fc20c9; all439Git
files match reviewed8f9647b8/map398a279c.12jobs success/1failure. Mac job148265142023
step5 failure is confirmed by final API, not inferred from watch X/duration.
Watch finished exit1; no active watch. All12bundles/22original JSON retained and
hashed: aggregate1failure/0errors/skips. Actual functional failure, not cancellation
or outer job-cap expiry. Original failed-step log retained.

## Precise failing boundary and newly retained facts

Mac Claude selection3tests:1failed,2passed; failing
tests/native/test_claude.py::test_channels_existing_tui, case claude-channels.
Controller AssertionError, stack run975→start_timer818→core528, controller_exit1.
The exact timer invocation is timer --every1h --check-interval1h --background
--name TASK027-never-fires. core528 rejects actual exit5 against expected0.

Control flow returned successfully from wait_ready(native) before start_timer.
The retained stage=channel_wait/wait_call_line568 is cached from the prior wait;
it is NOT the failing readiness predicate or a terminal-helper event. The failure
occurs before the later Main message. Exact timer stdout/stderr/error reason and
worker receipt were not exported. Empty closing_worker facts do not prove no
worker was admitted. Preserve uncertainty/no-retry; do not blindly retry timer.

New HTTP facts are present: eval2,policy2,head0,api_hello1,oauth_hello1,event_ack4,
settings_absent1,metrics_enabled0,metrics_ack0,bootstrap1,penguin1,registry0,
registry_urls1,main0,title0; exported total rejections0. No reject slots because no
rejection was observed in that snapshot. These are bounded observations, not an
atomic assertion about every possible request.

Helper capture status=empty, helper lines[], all channel_failure and preceding
guard-site scalars null. The new known-terminal guard therefore did not produce
this failure: its fixed error is RuntimeError, whereas this is the existing Core
exit assertion. Empty capture is not proof that no helper issue ever occurred,
nor healthy continuing ownership; it supplies no MetadataUnknown/guard site.
Do not infer the older publication-budget failure or cancelled case from it.

Legacy diagnostic metadata_types_ok=false/version_match=false remain observations,
not proven reasons for timer5. Version-match compares legacy diagnostic2.1.295
with actual2.1.337; it is not a product release gate, and types_ok includes optional
native fields. No allowlist/schema/owner relaxation is justified by those flags.

## Successful scopes and actual retained logs

Linux all5 adapters and original cycle pass; Mac Codex1/OpenCode4/Pi1/Antigravity2
and original cycle1 pass, plus2Claude tests. Official log shows the pipeline
continued through those selections after the Claude failure; no missing later
cycle or substituted pass. All6portable jobs pass: Linux5357each/Mac5369each
Python3.11/3.12/3.13, branch85.75960521677828–85.81247796968628%,0F/E/skip.
Lint/map/build/clean-install and four foundation/version gates successful.

BOTH actual current cycle diagnostic payloads verified captured, source/text
24276bytes/SHA256
20ea1b2b2cff1079de6efcfae037e092e9cce567b6534dd41f83de980e95bc25,
redacted=false. Each decoded/read/compared,336lines/44distinct inspected: all5
adapter extra-field and existing privacy/projection warnings, no errors/traceback/
operation_failed/escapes. These are bounded readable logs, not historical or atomic
proof. linux/mac-diagnostics-verification.json records current source and facts.

Combined actual clients both OS: Codex0.175.0, Claude2.1.337, OpenCode2.5.0,
Pi1.8.0, Antigravity1.5.27. Comparable pin/client/Node records match first765 green
run48266550718 after fresh resolution; original full platform provenance retained.
Same product resources/versions do not establish a timing/ownership root cause.

Earlier765 success, cancelled stability repeat and actual482481 failure keep their
exact scopes. No claim that new fixture predicate would have fired in cancellation
or that current timer5 reproduces its cause. Corrected8f candidate has no full
successful hosted run/stability proof yet; owner-requested repeat evidence remains
unmet. Source/spec/R1/R2/DSR/diagnostic/terminal-event reviews retain local scopes.

Final metadata/artifacts/raw log/hashes in final-evidence.json. No reviewer source/
index/Native/retry/cancel/dispatch/new timeout/monitor action. Await manager disposition.
