# TASK-036 ordinary Docker report-route evidence

Developer/1. Baseline checkpoint `f95067b0`; authorized correction `c1d7793f`.
No native clients, inference, hosted CI or push. Existing cached
image e969475ffb5e6d3f569f151df3be446a00e02873f714d9777d6b95260900735f
runs only an ordinary Python FIFO-controlled payload. All created containers
are uniquely named task036-ordinary-* and removed; unrelated containers untouched.

## Baseline source and actual observations

[Source/host identity](baseline-source.json) records the exact existing workflow
step hash, cached image and local Darwin/Bash3.2 environment. The experiment
extracts the real nested Bash/Docker step, substitutes only one ordinary case,
image/entrypoint/payload, and adds owned identity/finish observations. Docker
isolation flags, deferred copy and EXIT cleanup remain the actual baseline route.
No arbitrary expiry, elapsed assertion, native binary or model request is used.

| Ordinary control | Outer exit | Actual report outcome | Owned cleanup |
| --- | --- | --- | --- |
| [Normal success](baseline-success.json) | 0 | final exit0/count1 | removed |
| [Normal failure](baseline-failure.json) | 1 | final exit7/failure1 | removed |
| [Outer-only TERM](baseline-outer-term.json) | -15 | incomplete exists inside, absent at host upload snapshot; copied later | removed after later owned cleanup |

Cancellation is controlled after the READY event proves the in-container stub
exists. TERM targets only the outer Bash; the host report is inspected immediately
after that shell ends while the container is verified running. A later explicit
TERM to that known owned container models deferred orphan cleanup. Only then does
the original nested EXIT trap copy incomplete data and remove its container.
This demonstrates a report-route gap under that signal/order model. It does NOT
prove GitHub used these signals or that the historical Linux writer ran, and it
does not reproduce or identify the historical native hang.

Actual third CI47818605267 was manager-cancelled for Linux, not a natural Linux
failure. Reviewer source assessment and original evidence remain at
[the TASK033 review](../TASK-033/linux-cancellation-recovery-review.md).
The earlier two full successes and separate Mac failure remain preserved.

## Manager-coordinated next correction

Manager approved creating the existing host reports directory before Docker,
binding it into the same offline container and writing the same per-case report
there directly. Replace delayed cp by a report existence failure check; preserve
actual exit/failure propagation, all isolation flags and original owned removal.
No new workflow/artifact/collector/monitor/dependency or time inflation. Candidate
workflow has not yet been edited in this baseline checkpoint. The same ordinary
0/7/interruption controls will verify the authorized candidate separately.


## Authorized candidate and verification

Manager approved the direct existing-report-directory route before the workflow
was edited. Only the existing native-linux run step changes. It creates reports
before Docker create, binds that same host directory at /reports, and passes the
same per-case artifact basename directly to --report. The delayed docker cp is
replaced by a file-existence failure check. Artifact upload/path, case matrix,
normal final writer, native exit inspection, cleanup/removal checks, all Docker
isolation flags and job budgets remain unchanged. No new workflow or collection
step, dependency, monitor or deadline.

[Source proof](candidate-source-check.json) shows undoing only those approved
route edits recovers the exact d308 shell step; restoring that step recovers the
entire baseline workflow JSON. Bash syntax passes. Product runtime/source,
public interfaces, pins and dependency files are untouched.

The final reproducer can read frozen workflow source with --workflow-ref d308...
without a checkout mutation, or current candidate source by default. The same
four semantic controls were executed against both:

| Model | Frozen source | Candidate | Guard retained |
| --- | --- | --- | --- |
| success | outer0/final exit0 | outer0/final exit0 | final replaces initial incomplete |
| failure | outer1/final exit7 | outer1/final exit7 | real nonzero remains nonzero |
| outer TERM | host absent at snapshot | host contains valid incomplete before delayed cleanup | outer-15, no success/count stub |
| missing report | outer1 | outer1 | native exit0 without report cannot pass |

Exact results are baseline-recheck-*.json and candidate-*.json in this directory.
All eight runs verified owned-container removal BEFORE the probe's emergency
finally cleanup. None remained under the unique task036-ordinary-* prefix.
Cleanup in the interruption model is deliberately later than the upload snapshot;
we do not claim cleanup completed before upload or prove GitHub's signal routing.

From repository works/, examples (outputs are ordinary control evidence):

```
uv run --locked python ../probes/TASK-036/reproduce.py outer-term --workflow-ref d308de764928a284c7435d96303e5241ff0cbcbe --output /tmp/task036-baseline.json
uv run --locked python ../probes/TASK-036/reproduce.py outer-term --expect-visible --output /tmp/task036-candidate.json
uv run --locked python ../probes/TASK-036/reproduce.py success --output /tmp/task036-success.json
uv run --locked python ../probes/TASK-036/reproduce.py failure --output /tmp/task036-failure.json
uv run --locked python ../probes/TASK-036/reproduce.py missing-report --output /tmp/task036-missing.json
```

[Focused verification](focused-verification.log):180 existing CI/release,
isolation and incomplete-report tests pass in4.81s with --no-cov. Probe Ruff
check/format and git diff check pass. Local actionlint is not on PATH and was
not run; JSON structure, bash -n and real ordinary Docker execution are verified.
No full-suite or coverage percentage is claimed for these selected checks.

This correction demonstrates visibility once a writer has written its report.
It does not prove the historical writer reached that point, guarantee all hosted
cancellation modes, or fix the unknown native hang/Mac stop error. TASK-033 stays
incomplete; further CI/native work requires manager disposition. Original reviewer
must independently accept TASK-036. Root LICENSE remains unchanged with SHA256
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
