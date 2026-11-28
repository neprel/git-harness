# TASK-014 private codec component re-review

Reviewer reviewer/1, 2026-11-28. Product39a821b66967f02e1f1128bd97255d613ef94aef,
executor evidence0825df7c1b49d510791e10132d532ecae2bd1a75.
Verdict: R1 resolved; private codec component independently verified within the
qualified supported subset. Full TASK-014 remains assigned/incomplete. No public
adapter, lifecycle/reload/admission/storage/writer authority is accepted.

The correction reserves every unique valid literal ID before allocating scoped
names, then checks each candidate against the entire allocated namespace. Numeric
fallbacks stay within64 ASCII characters and preserve one call/result mapping.
Input order determines allocation; all reservations are order independent.
Rename losses compare the final allocated name with the original per event.
No decoder/common/contract/dependency change.

The original unchanged round1 reproduction now emits three unique call IDs and
own decode accepts. [Result](collision-repro.log). New regression holds four
pairs open, reserves the original generated name and its first fallback literal,
and exercises both literal-before and literal-after orders. Exact links,
arguments/results and roundtrip survive. Round1 failure evidence is retained.

## Independent portable and artifact checks

Exported exact39a821b to `/tmp/git-harness-review-pi-39a821b`. From its works/:

```
uv run --locked pytest -q --cov-report=json:/tmp/git-harness-review-pi-corrected-coverage.json
uv run --locked ruff check src tests scripts
uv build
uv run --locked python scripts/verify_distribution.py
```

1297 tests pass on macOS/CPython3.13.0, one deliberate native deselection,
8 warnings; actual product branch86.53675819309123%. Ruff/build and29 clean
distribution checks pass. Wheel Pi codec bytes independently equal immutable
39a821b module SHA256b69f32cec05ccd6c7b42b46522434429236bd78fa120e912aa40e3e1912d3291.
Logs/coverage are retained here. Executor LinuxARM1297/86.80248% evidence binds
exact39a821b source archive4c7b271d...; this full Linux suite was not independently
repeated because the pure namespace correction has no platform branch. Actual
Linux native compatibility below was independently reproduced.

## Independent corrected-module native replay

After developer's explicit resource-clear notice, used exact50d6fff native
hardened script with ONLY the private codec overlay and declared module hash
replaced by39a821b. Generated [script](native-history-corrected.py) and
[manifest](native-overlay-manifest.json) are retained. `verify-provenance.py`
reconstructs these exact two changes from immutable Git objects and checks replay
script/driver/report bindings; [results](provenance.json). Other native JS,
fixtures, SDK, provider/oracles and audit controls remain unchanged.

Run from the50d6fff snapshot's works/:

```
uv run --locked python ../probes/TASK-014/run-native-probe.py /ABS/REPOSITORY/probes/TASK-014/codec-review/round2/native-history-corrected.py UNUSED_ABSOLUTE_OUTPUT --python /workspace/works/.venv/bin/python
```

[Raw replay](native-replay/) passes actual pinned Pi0.80.6/Node22.19.0 on LinuxARM,
base image71f4d2/sourcea65334f with exact codec overlay, not a whole39a821b image.
All165 native root JS hashes, Node/entry/addon integrity and reviewed foundation
hash are verified. Actual public SDK cold reads supply leaf/branch without
changing tested files or adding provider calls. Rich9-event and summary7-event
projections resume under the same IDs, retain physical prefixes, append exactly
two events and give repeat-cursor0. Provider sees repeated text, three images,
distinct scoped tool links, safe integer arguments and the expected summary
context boundary. The adversarial literal/fallback collision itself is verified
by portable reproduction/regressions, not added to this native fixture.

Two fixed provider requests, zero rejects; actual port36919 appears in child
socket audit. Real IPv4/IPv6/DNS denial and positive grandchild capture run before
native roots. Private HOME/PID/network-none container, no mounts, finite resource
limits, no-new-privileges and only SYS_PTRACE. All native roots exit0; final
container removal confirmed. No reviewer native resources remain. No paid
inference, user sessions, trust bypass or native-client patch.

## Boundary

Explicit live-leaf proof, active writer exclusion, safe native publication,
sidecar/import attestation, lifecycle mutation/timeout/cleanup, Unix admission
receipt and nested/configured Harness integration remain outside this pure
component. Prior negative reload result69512dc and separate admission616d7de
are unchanged. Unsupported/omitted content and numeric subset retain documented
loss/fail-closed behavior. Component verification does not advertise native
adapter support or complete TASK-014/018. LICENSE and peer work preserved.
