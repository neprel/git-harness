# CI47830425859 Linux report failure

Reviewer/1. Exact9b942f89f7ecb79cf9bf9d2a26a4cd9f1907cda2, push/attempt1.
Linux Native job146667537179 completed FAILURE at2026-12-07T13:31:38Z.
Original raw job log is ci-47830425859-linux-native.log,56325bytes,
SHA256fc3399bdadd3426e43b99ae3baeadafd9001ace9ce469016bbccd3e8d75b15fc.

All six native payload summaries printed12passing cases (1/3/4/1/2/1), but each
final /reports/native-acceptance-{case}.json write failed with Errno13. The run
step exited1 and upload explicitly reported no files. No native artifact exists;
the initial artifact lookup failure is explained by that log, not upload timing.
Passing printed summaries do not turn the failed required gate into a pass.

This is a TASK-036 bind-report regression. Reviewer ordinary Darwin-host Docker
controls had passed but missed Linux filesystem ownership/mode compatibility.
Preserve that review coverage escape; actual failing CI host UID/GID/mode is
unknown. The later controlled TASK-037 Linux proof demonstrates0755 different-
owner denial under the unchanged capability mask and a directory-only correction;
it does not reconstruct unmeasured historical identities.

Original log download first exited without data because gh rejected terminal
escape sequences. Explicit --allow-escape-sequences then retained the original
56325bytes. No existing raw log was overwritten with normalized text. Raw trailing
whitespace/escape bytes are upstream evidence, not editorial content.

All six portable reports separately verify expected4888Mac/4882Linux tests,
zero failures/errors/skips, >85branch coverage, exact9b commit. Cache:
/tmp/task033-review-ci-47830425859/. Mac native remains active at this record;
whole-run final result/report verification is pending. Standard watch47774 stays
on the same run, not a retry/dispatch. Manager explicitly left Mac running.

No success counted; TASK-033 new series remains0/3. Prior d308 two successes and
third failure remain separate. No historical native-hang/Mac-stop cause inferred.
TASK-037 acceptance/source does not retroactively fix this run. No reviewer native
client, source edit, dispatch/cancel/push or paid inference.

Manager subsequently reported canceling the already-failed run with Mac still
active after approximately34minutes. Final API/report recovery is pending at
this checkpoint. Cancellation must remain separate from a natural Mac failure;
no Mac inner cause is inferred. Manager owns the next CI disposition.

Final recovery is now recorded in [final review](ci-47830425859-final-review.md):
run/Mac CANCELLED, Linux FAILURE,11jobs SUCCESS. A Claude testcase failed before
cancellation; see original report and exact assertion assessment.
