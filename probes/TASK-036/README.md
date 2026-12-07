# TASK-036 ordinary Docker report-route evidence

Developer/1. No native clients, inference, hosted CI or push. Existing cached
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
