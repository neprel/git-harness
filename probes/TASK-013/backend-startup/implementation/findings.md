# Approved cold CLI history verification

Source: 631e0987b93ba1b75d891f40232ab6cc4178a24b, following e781603 and97f02dc.
Approval: revised reuse-first CHANGE-007; the historical generic START_BACKEND
proposal was superseded. No runtime session-migrate import, invocation or dependency.
Applicable MIT source notices remain in cold.py and packaged third-party notices.

## Result and scope

The single frozen installed-wheel Linux ARM64 native oracle passed. Ordinary Core
run resumed a saved OpenCode2.0.23 SID after normal view exit and official managed
service stop. Cold history used official temporary standalone CLI helpers for the
same verified persistent database. Strict preview refused before native command or
initialization. The foreground native launch then started its ordinary replacement
managed service. No Core startup operation, persistent history service or new
profile field was added.

Native source, all62 wheel runtime files and recorded runtime source hashes match.
Exact source archive a4326b645353e97d19bddf492bcd3939f697716b1b164d1cfbf751eef7d04802;
wheel9622ece1f0bd9320b33b60b857efc47a5762fa767270e5d04940f59141d4fee1;
frozen capsule7ac6ccf61a8a2f1dabc7d69c027d0d8c959e495848acdb3cd39fa048d289fa76.
See native-manifest.json, verification.json, native-first/report.json and driver.json.
Original reviewer preflight is backend-startup-review/cold-fixture-preflight.md.

## Actual assertions

- Real Core-created session A was checkpointed with two native message events.
  Normal TUI exit0 and official service stop0 established old-process end.
- Cold run--print returned5 with identical owned file bytes/mtimes, proof/index,
  no new native command and no native process.
- Ordinary public sync cold-exported A with zero additions, no persistent service
  or helper left, unchanged proof/index and no provider request.
- An owned temporary receiving-profile OPENCODE_DB mismatch refused before any
  helper invocation or alternate database creation. Original config absence/bytes
  were restored.
- A separate explicit synthetic-source target exercised the inherited real public
  OpenCode writer. Its single official CLI import produced a durable candidate;
  a deliberate read interruption returned5. Strict preview left it unchanged and
  invoked no helper. A fresh process using an alias launch path recovered the SAME
  receipt with zero additions, no second import and unchanged source bytes.
  This is not a native different-harness route claim.
- Actual ordinary Core run on A used cold prepare/final verification, resumed the
  same SID/context under a fresh native PID/Core label/token, and normal native
  foreground startup created a replacement backend. A fixed new turn saw old
  context, preserved the native prefix and added exactly two canonical events.
  The former activation remained UNKNOWN. Final TUI and official service stop
  exited0; no forced TUI kill. Container removal completed.

Only the fixed loopback provider was used: three requests (two initial, one explicit
new turn), zero infrastructure requests, zero rejected/unexpected requests. No
user configuration, subscriptions or paid tokens were used. External IPv4/IPv6/DNS
denial and positive child syscall audit passed. Metadata-only traces retain no
payload buffers. Commands are in native-first/native-commands.jsonl; raw owned TUI
transcripts contain only fixture context/replies.

## Portable verification and corrections

Final source:1676 tests pass on macOS3.12.13 and Linux ARM3.12.12, one deliberate
native deselection each; Mac combined coverage90.53%, Linux actual branch85.3493%.
Ruff/142 format files, workflow lint, build and29 distribution checks pass.
228 focused executor checks and218 independent reviewer checks pass.

Preserved earlier failures remain qualified to their source:
- e781603 failed reviewer R1: WAL-mode metadata/launch refusal after recovery;
  R2:1.13357s read against0.5s budget. old-control-first preserves its separate
  setup lock failure; old-control-second reproduces both real defects.
-97f02dc fixes connection closure, committed-WAL metadata and remaining-budget
  lock/progress handling; checkpoint-backed launch avoids redundant WAL refusal.
  Its full Mac/Linux runs had1669 passes and7 direct-private-constructor failures.
-631e098 restores private constructor default from SyncRequest.dry_run. Explicit
  actual-final-read permission remains private; canonical preview/noimport and
  public preview strictness remain unchanged. Timeout-cleanup test now waits at
  most5s for owned fake-child readiness, then measures the .05s command timeout;
  production timeout is unchanged. Earlier missing-file selection and fake-child
  startup failures are preserved, not reported as passes.

## Reproduce

Run product/test/build commands from works/. Use source631e098 in an isolated
checkout for exact-source tests/builds. The frozen native capsule embeds the exact
archive and wheel and does not depend on current worktree runtime code.

    uv run --locked pytest
    uv run --locked ruff check src tests scripts
    uv run --locked ruff format --check src tests scripts
    uv run --locked python scripts/lint_workflows.py
    uv build
    uv run --locked python scripts/verify_distribution.py
    uv run --locked python ../probes/TASK-023/linux-verify.py 631e0987b93ba1b75d891f40232ab6cc4178a24b ABS_UNUSED_DEST

For an independently coordinated native replay only, retain the existing pinned
ARM image, no mounts/networknone, cap-dropALL plusSYS_PTRACE, no-new-privileges,
CPU2/memory2g/PID256, mandatory audit/denials and normal cleanup:

    uv run --locked python ../probes/TASK-013/run-native-probe.py native-cold-history.py backend-startup/implementation/FRESH_UNUSED_DEST

Do not run paid inference or repeat the completed campaign without a concrete
verification need. Original driver invoke100s/outer120s remain unchanged.

TASK-013 andTASK-018 remain incomplete. macOS native compatibility, other native
harness routes and remaining full acceptance gates are not established by this
Linux same-harness/cold-import component. Generic cold CLI errors remain uncertain,
not MissingHistory. In-memory cold reads, unknown origins/processes and conflicting
profile configuration are not silently reconstructed or retried.
