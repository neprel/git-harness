# Coherent MESSAGE/Channels capture implementation — source submission

Developer/1, TASK-028, 2026-12-03. Manager authorized minimum implementation
after original scope/equivalence PASS5d77697a for plan85afc03b. Last actual
47174001945 remains NOT ACCEPTED7f51c6fd/3 FAIL248.19s. No Native run here.

Only positive MESSAGE (`expected == 0`, first argument exactly message) in the
shared ordinary controller, inherited by imported, now uses the existing
remaining-case deadline. Its maximum is the already stored deadline-started;
the unchanged remaining() makes one clock query and clamps to current remainder.
No new number, clock, case allowance or product15s-per-operation change. Other
positive commands, negatives8/5s, provider holds, controller/capsule/runner
deadlines, cleanup and receiving/history/finalization oracles are unchanged.

That same selected invocation uses private TemporaryFiles for stdout/stderr
through subprocess.run, with original args/input=""/text mode and inherited
cwd/env/session/group. Root timeout kill/reap remains subprocess.run's own;
no group cleanup or Processes.spawn/close. Fixed fstat sizes and pread offset0
snapshot output after root completion/failure without waiting for inherited
pipe EOF. CompletedProcess preserves text/universal-newline output; timeout
partials remain bytes and original exception/cause survive snapshot/teardown
failure. A short snapshot on a successful root fails instead of passing.
This addresses demonstrated source constraints/pipe behavior, not proof of
the last actual's physical cause or delivery outcome.

The only product runtime edit is private channel_server diagnostic bookkeeping
and catches. Existing warnings remain exact; an optional <=256B stderr tag adds
five closed nullable facts. It contains no exception string/argv/path/PID/SID or
timing query. Diagnostic failure cannot replace the original failure, wire.failed,
stopped state, exit or cleanup. Last callback error is retained only after its
actual invocation: a later budget error before publish cannot overwrite it.
Original argument-evaluation order and Budget call counts are preserved.

| Public failure observation | Meaning |
|---|---|
| channel_failure_phase1..6 | wait ready; post-ready; capture; publish; serving; consume |
| channel_failure_type1..8 | MetadataUnknown; OwnedUnknown; GitHarnessError; psutil.Error; OSError; ValueError/TypeError/KeyError; RuntimeError/HTTPException; other caught |
| channel_failure_site1..10 | ready remaining; ready wait; post-ready remaining; Ingress; capture; capture retry wait; publish; publish retry remaining/wait; handle_request; consume |
| channel_failure_last_callback1..2 | capture; publish |
| channel_failure_last_type1..8 | Same groups for last already-caught callback refusal |

MCP stdout, protocol/state ordering, selected30/15/45 startup caps, retries,
identity/opt-in/receipts and shutdown/EOF authority are unchanged. No logger,
parent parser, helper process, dependency, profile, pin or public option.

Mac test capsule first verifies the exact real installed MCP config via its
own channel_edit().validate()/unchanged result, preserving unrelated entries.
It precreates one output/mcp-helper.stderr0600 and changes only that disposable
entry to `/bin/sh -c 'exec "$@" 2>"$0"' <capture> <original argv...>`.
exec preserves PID/birth/Native PPID/final argv/env/cwd/stdin/stdout and executes
the original installed version/origin/digest guard. It adds no concurrent
process. The test entry is intentionally transient/unmanaged: no reconfigure
afterward and no product managed-grammar relaxation. Linux fixture unchanged.

On failed Mac cases only, the capsule reads that exact known file once before
private disposal, independently of Native's post-connect stderr listener.
Regular/no-follow/nonblocking/fstat-bounded1MiB/pread snapshot; require exactly
one complete <=256B tag, exact keys and bounded int/null values. Missing, short,
malformed, duplicate/conflicting tags stay unknown; raw stderr stays private.
Native retries may truncate this diagnostic file: not a complete launch history
or first-cause receipt. Guard failure before helper entry may have no tag.
Existing failure_facts/stdout allowlist now has23 numeric/34 boolean fields,
same3 cases/4 frames/16KiB bounds. Future collector must derive that executed
schema; every prior actual collector remains FINALIZED and must not be rerun.

Verification, commands from works/:

- `uv run --locked pytest -o addopts= -q tests/unit/test_claude_native_gate.py tests/unit/test_claude_message_capture.py tests/unit/test_claude_channel_failure_capture.py tests/unit/test_claude_channel_startup_budget.py tests/unit/test_claude_failure_stdout.py tests/unit/test_claude_timeout_projection.py`:173 PASS,1.81s.
- `uv run --locked pytest`:4501 PASS,18 Native deselected,61 warnings,125.13s,90.92% coverage.
- Ruff check and format check of all9 changed/new product/test Python files PASS.
- `uv run --locked python ../probes/TASK-028/check_claude_private_capture_source.py`: [whole-source controls](claude-private-capture-source.json) PASS: complete original server/controller/projection/capsule/runner ASTs restored by reversing only selected changes; root run has no cwd/env/group overrides; every other runtime, native fixture, support budget/hold, workflow and current spec byte-identical against5d77697a.
- Acceptance map complete true; workflow lint PASS(exit0).
- `uv build`: fresh [distribution provenance](claude-private-capture-distribution.json), all111 runtime files exact in BOTH wheel and sdist. Existing unchanged verifier in a disposable works snapshot with exact selected1.0.0 artifacts/tests/script/pyproject:29 checks PASS. Historical0.1.0 artifacts remain untouched.

The53 new cases cover both inherited CLI paths/unchanged non-message and negative
windows, single clock/args/topology/stdio, text and partial-byte output, original
exception/cause under read failure, real completed-root/inherited-descriptor vs
live-root timeout and fixture cleanup; actual runtime capture catch, optional
diagnostic failure, retry-budget last callback, type/privacy/one-file snapshot,
strict public schema, malformed/FIFO/symlink/oversized/partial records, exact
config guard/unrelated settings/refusal and REAL ordinary guarded MCP exec with
same identity/stdin/stdout plus post-ready closed file capture. Existing actual
main/consume/EOF controls and source reversibility cover remaining lifecycle.
No local Native or paid inference. Scope counters85af remain historical proof,
not a Native result or a reason to rerun old collectors.

Initial new-test setup collided with the standard fixture's existing work/
directory; a separate private directory fixed it. Diagnostic tests clarified
the exact ready-boundary site and exposed last-callback bookkeeping replacing a
callback refusal with a pre-call budget error; that was corrected without
changing calls/deadlines. First full run:4500 PASS/1 FAIL121.54s, the old positive
CLI stub lacked stored deadline/output; its owning test now checks existing case
remainder and unchanged negative bounds. Final focused/full results include all
corrections. Earlier failures and ordinary counter incidents remain recorded.

Original reviewer/1 must independently accept this exact coherent source before
manager selects ONE actual Claude3 run. No developer push/dispatch/retry/new
Native/task acceptance. Source935/098e/61eb and four accepted actual components
remain qualified; all previous Claude FAILs preserved, TASK-028 WORK/TASK-016
held/shared cycle gated on actual Claude. Root LICENSEfac6 and peer edits remain.
