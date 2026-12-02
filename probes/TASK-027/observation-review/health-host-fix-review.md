# TASK-027 corrected health-host preflight

Reviewer/1: PASS exactcb0a90d, manifest
`cf1e2addbd6a2340c8653997b943ecf100ab6916288994fea08644595f9cb38a`.
P1 from the e176c0a review is CLOSED. Previous findings/evidence are retained.

The actual HEAD handler now checks API Host before its unchanged root path and
budget. Independent frozen-snapshot command from works:
`uv run --locked pytest ../probes/TASK-027/test_observation_preflight.py --no-cov -o addopts='' -q`
returned29passed in2.90s. Real verified-TLS/SAN/Host regressions include the exact
original counterexample: API HEAD200/head1, auth HEAD404/head0/unexpected marker.
Existing strict GET pairs, duplicate limits, wrong host/path, TLS mismatch,
bounded rejection capture, isolated import and PTY checks pass.

All17 frozen input hashes match exact Git revision; unchanged wheel80d3c51 and
95runtime hashes verified. All three failed native bundles match previously
recorded byte hashes. Executor29exact-image Linux cohort/report and Ruff were
inspected; Linux container removed/Native0. Reviewer checks Native/model0.
No product changes or new request/capability budgets. Previous independent
source-origin/connectivity assessment remains applicable.

This PASS is for the proposed fresh observation-native-result-r3 only, subject
to NEW manager single-run scope with this exact manifest. No automatic retry or
extra native diagnostic is authorized. One ordinary explicit-opt-in TUI,
one MAIN/atmost one known TITLE, bounded bootstrap including two exact health
GETs/max1each, zero workers/timers and all other reviewed limits remain.
The actual r2 rejected GET path stays unknown. Direct automatic finalizer is
known absent; this review accepts no whole-task/native-capability/cleanup or
actual delivery/history/ordering result.
