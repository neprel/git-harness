# TASK-028 Codex bounded-capture validation — developer/1

FAILURE. Native compatibility, case counts and last inner stage remain unknown.
No rerun, larger budget or product-guard change follows from this result.

| Fact | Exact observation |
| --- | --- |
| Run/attempt | 47084941230 / 1 |
| Reviewed ready SHA | 7077c6689d68ee42314d0e77534f32946860ef36 |
| Source binding | works/.github identical to accepted capture implementation b648dfc2; Claude bb91/e2 edits excluded |
| Mac job | 144178383992, failure, native command exit4 |
| Reused Linux direct job | 144178386832, skipped |
| Artifact | 15708178673, macos-codex-1, one macos-codex.json member |
| ZIP SHA256 | 3566d6fb4e7f317d3dc7e7769d00812a222009ff368dbe45ae4fea9e1a85175b |
| Published report | Darwin/x86_64, codex/acceptance, outer_runner, TimeoutExpired1134.0, exit4 |
| Case counts | No tests/failures/errors/skipped fields; unknown |
| Private raw | 35379 bytes, mode0600, SHA256c0b03337b41f8a0dab3ce129adb93276ae7d3135305458858a7aa60da3cf3541 |

The final API head matches the exact dispatched SHA. Provisioning/setup passed;
the native command failed and the bounded typed error artifact uploaded. The
downloaded ZIP's actual digest matches the artifact API; its only JSON member
was decoded independently. API snapshots, report and provenance are retained
here; raw logs remain private outside Git. No Native process path, PID or
transcript is exported in the typed report.

The new actual observation is the preserved original outer1134 TimeoutExpired
and content-free report. It does not show controller1089 or capsule1097 expiry,
where either was running, client execution/version, writer admission, provider
requests, history, shutdown or successful cleanup. The generic stderr prefix
native_isolation_unavailable includes timeouts, so it does not prove a
confinement failure. No last stage is inferred from absent inner fields.

Ordinary detached-stdio controls and accepted capture source remain valid in
their recorded scope; this actual timeout does not identify either historical
run's cause. Earlier47069871873 remains its separate unknown failure with zero
artifacts, and its evidence/source reviews are preserved. This new report is
not a Native PASS or a historical-cause closure.

Manager directed source investigation of mock teardown before another run.
The initial proxy default-non-daemon hypothesis is corrected: stdlib
ThreadingHTTPServer daemon_threads=True and its close join excludes daemon
handlers. OfflineProvider explicitly sets daemon_threads=False but its Handler
already sets socket timeout1. These source facts do not establish an unbounded
idle-handler failure or actual cause. Ordinary controlled interaction evidence
must precede a minimum teardown correction; do not simply daemonize handlers
or treat root return as Native cleanup proof. Exports already bound copied
bytes/file size and avoid following symlinks; no actual export stage is known.

Original reviewer independently assesses this same exact artifact. Manager
selects any further work/execution scope. TASK-028 remains WORK, TASK-016 held;
Pi/Agy/OpenCode accepted proofs and Claude source review remain separate.
