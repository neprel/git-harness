# TASK-011 explicit embedded observations: exact preflight fixture

Manager authorized exactly TWO explicit --no-daemon observations after readonly
checkpoint1fd8b16: new session then same-ID normal resume, fixed mocks only. This
is source/observation scope, not product mode approval, integration or default change.
Original reviewer readonly assessment accepts the qualified metadata evidence only.

Files: generate-embedded.py, native-embedded.py, embedded-controller.py,
embedded-hook-recorder.py, embedded-manifest.json. Embedded source archive341/
wheel6e4 remain unchanged; no product edits. Existing image51 is mandatory.
Driver0683/foundation60a77/native0.165 binaryb32/lockee729/Node22.19 unchanged.

## Exact behavior

One audited Python controller owns exactly two native TUI launches:

1. `codex --no-daemon --no-alt-screen TASK011_EMBED_NEW`.
2. `codex --no-daemon resume SAME_ID --no-alt-screen TASK011_EMBED_RESUME`.

Both use the same fresh private home/cwd and normal native hook trust consent
(option2 only when its actual prompt appears). Supported config hooks=true and
offline feature flags are reused from native-hooks2; no trust bypass. New/resume
have distinct dummy sentinels and distinct selected-target fixture path values.
The keys TASK011_DUMMY_SENTINEL and TASK011_SELECTED_TARGET carry fixture data,
not Core selection/ownership authority. No files are registered by their values.

Hook recorder only copies six known hook fields if present and those two env
keys. It records bounded process ancestors by PID/PPID/startticks/executable/hash,
boot and monotonic time. No argv, whole environment or credentials are recorded.
It does no native/file integration mutation, only its evidence JSONL append.

Each TUI must yield a distinct fixed reply then a native completion marker in the
current chunk before normal /quit. Distinct resume reply avoids a replayed old
reply satisfying readiness. Actual Responses fixture helper deterministically
selects reply from the request's synthetic resume marker; no model inference.
The normal provider receives at most8 requests. Parent records request hashes and
synthetic context booleans, not full requests or headers. At least one resume
request must contain old prompt/reply plus the new resume prompt.

Observations assert Start/End pair, expected source startup/resume and reasonother,
SID/cwd, exact per-view sentinel/selected path and actual direct native parent PID/
birth/executable. Two distinct TUI PIDs and same SID, native version0.165/sourcecli,
unchanged old rollout prefix, one rollout, no managed-daemon process, both exit0.
Existing control socket presence is recorded without connecting/starting a server.
No queue, tmux, product registration, stop command, API authority or delivery claim.

Bounds:18s per native view, existing55s audited invoke/120s driver outer. No
increase. Failure retains terminal/controller/trace/report evidence and exact
owned PID+birth+binary pidfd cleanup, followed by container removal. Success
requires normal exit and no forced cleanup/remaining native process. Optional
announcements CONNECT proxy rejects without tunnel, as existing readonly fixture.
Isolation denials/positive child syscall audit precede any native execution.

## Pre-native checks

- Generator compiles controller/recorder/capsule and verifies all63 wheel runtime
  files byte-for-byte against source341 and its embedded archive.
- embedded-recorder-smoke-linux: actual recorder in private image51, outputpath
  relocated only; two synthetic events, actual parent identity, no stdout/stderr,
  exact env/payload allowlist and unrelated values excluded; driver0/rm/native0.
  First attempted host smoke failed because Linux /proc is unavailable on macOS;
  original missing diagnostics qualification preserved, no native invocation.
- embedded-provider-smoke.json: actual local nonstream/stream Responses HTTP using
  exact function extracted from frozen capsule; distinct new/resume replies pass,
  provider clean, native0. The prior successful offline image/bootstrap import
  path remains unchanged; no new dependencies, network resolution or image build.

## Reproduction after original reviewer exact preflight

From works/, preserve existing evidence directories:

```sh
uv run --locked python ../probes/TASK-011/run-native-probe.py native-embedded.py embedded-native-first --image sha256:51c96ebcd6ce9c4896da5e4f512bd94011758ab45a01e67f4f5610b93c2949ad
```

No execution until exact fixture preflight. At most those two native observations;
failure does not authorize additional launches. Qualified output will establish
process/environment/callback facts, not same-process runtime generation, safe
terminal input, exclusive writer, public capability or TASK-011 acceptance.
