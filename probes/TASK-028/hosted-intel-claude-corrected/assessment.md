# TASK-028 corrected Claude three-case actual — developer/1

FAILURE:3 tests,3 failures,0 errors,0 skips; no actual Claude acceptance.

| Fact | Exact observation |
| --- | --- |
| Run/attempt | 47100316762 / 1 |
| Reviewed ready SHA | b4ca6aa01e87c448c9c7df4e55f79aa782fe1658 |
| Source binding | works/.github equal reviewedf25a0776;4016 corrections included, Codex progress absent |
| Mac/Linux jobs | 144232046263 exit1;144232048637 skipped |
| Raw pytest | 3 failed in160.18s |
| Artifact | 15713959941, macos-claude-1, sole macos-claude.json |
| ZIP SHA256 | 35e18f007bf10650efefd8eb3acdd60d9fadc42247cbb4fda52e45e408fab9de |
| Private raw | 40788 bytes/mode0600/SHA256408be6c98d90d736bb091627bf3967b4da8d1beb6387dddcb06569cd065ba9eb |

Final API head/run binding, actual ZIP digest and sole report bytes were
verified independently. API/report/provenance remain here; raw logs stay private
outside Git. Report binds Darwin24.6.0/Intel and the same Claude/Node pins.

There are now THREE distinct failure facts, including imported context, with
no duplicate aliases. Ordinary and imported cases both report RuntimeError at
channel_controller.py318, the shared Renderer.tmux nonzero-result exception,
with audited exit1. Its basename does not make these Channels-case failures.
The retained artifact does not identify the exact completed renderer command,
return code or stderr. The earlier ordinary fixture socket defect was proved
separately; these facts do not prove that it explained every earlier failure.

Channels reports controller exit1/TimeoutError at629, the overall onboarding/
readiness failure, and MAIN0/rejection0 after the controller. Last wait_call_line608
is prior metadata, not evidence that transition8 failed. The final captured
frame has shortcuts visible and the other closed menu predicates false; all
six controller step-done flags are true. These are observations of controller
actions/transitions, not Native consent, registration or enrollment receipts.
The unchanged required Native selection was not observed by the readiness loop
before failure. No claim of never publishing, precise failed predicate, process
liveness, Native lifecycle, context/history or successful cleanup follows.

The selected source correction and ordinary process controls retain their
accepted limited scope; actual compatibility is not accepted. Source inspection
now identifies a separate ordinary attach portability defect: argv0 is hardcoded
/usr/bin/tmux while other calls use PATH. That absolute path is absent on the
current local Darwin host; an ordinary isolated full-attach comparison is
required before any minimum correction. Hosted exact exec stderr is unknown.
Do not turn this candidate into an asserted hosted cause or change a guard.

Manager requested the existing renderer result/exception and exact selection
predicate investigation before further execution. No retry, larger budget,
extra Native query, raw-frame export or diagnostic framework is authorized by
this assessment. Prior Claude3FAIL and all three Codex unknowns remain preserved.
TASK-028 WORK/TASK-016 held; original reviewer independently assesses this proof.
