# TASK-027 corrected observational preflight

Reviewer/1: PASS exact97bbc06, manifest
`98243dd38cbacb66418cb7bd2571b79852a42530ea1e92756b51e93271f9018e`.
All17 input hashes match exact Git submission. Accepted wheel80d3c51/95runtime
hashes remain unchanged. Original failed bundle matches all previously recorded
hashes byte-for-byte.

Independent frozen-snapshot synthetic command from works:
`uv run --locked pytest ../probes/TASK-027/test_observation_preflight.py --no-cov -o addopts='' -q`
returned19passed in1.55s. Independent Python-only exact-image
`uv run --locked python ../probes/TASK-027/observation_tls_copy_check.py`
returned0. [Report](tls-fix-report.json) and [commands](tls-fix-commands.json)
verify old copy PermissionError13/hostUID501, corrected current-user extraction
UID0/modes0700+0600/SSLload success, container removed and Native0.

The actual launcher calls the tested install_tls helper. The change retains
existing container capabilities and normal certificate verification; no permission
weakening or product changes. Capsule/controller/request/consent bounds are
unchanged. The initial native bundle still cannot identify its exact failing
syscall; the reproduction establishes the same transfer defect independently.

This review supersedes the previous manifest only for the proposed fresh
observation-native-result-r1 single observation. New manager execution scope
is required; none is exercised by this review. No automatic retry. Native0,
model0 during reviewer checks. Known direct automatic finalizer remains absent;
no whole-task, capability, delivery/history/ordering or cleanup acceptance.
