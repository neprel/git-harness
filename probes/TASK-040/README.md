# Approved native fixture clarification and bounded cleanup facts

Developer/1; exact source `48f719c5` (seven test/support files and two scope-guard
artifacts, verified exact commit paths). Baseline accepted TASK-039 `96405390`.
TASK-039 was in done/ before implementation. Environment Darwin arm64,
Python3.13.0, uv0.13.0. Independent acceptance pending.

## Authority and change

Owner approved “Да, поправить только тест”. Current
[FEATURE-011 R7](../../specs/current/git-harness/FEATURE-011.md) and
[TASK-040](../../tasks/review/reviewer/1/TASK-040.md) authorize controlled macOS
Claude normal-End timer0/6 only with all existing cleanup/history/identity proof.
This explicitly supersedes TASK-031/038 zero-only preservation in that fixture
context. No worker conflict or runtime behavior changes.

OriginalTimerExit.observed defaults to zero-only. The existing controlled native
controller alone passes controlled_end=True, after normal native exit0 and before
history/manual sync/cleanup. Exact captured PID/birth and event identity/filter/
flags, blocking kqueue wait, actual wait-status decoding and numeric observation
remain unchanged. Only that context can retain0 or6 and continue to proof; other
statuses/signals still fail. The helper returning an exit event is not success.

functional_lifecycle validates the complete existing normal native exit,
no-forced-cleanup, original timer identity/before-cleanup event, alive-before,
dead-after/no-records, unchanged descriptor, actual automatic End assistant/user,
source/cursor/prefix and manual no-op sync proof before returning its success
observation. Unknown forced-cleanup/worker-record facts cannot pass. It returns
the actual signed original_worker_exit_status and truthful exit-zero boolean:
status6 means original_worker_exit_zero=False. The native assertion checks those
facts instead of falsely requiring/claiming zero. The Linux lifecycle path,
product worker semantics and negative replacement/unknown guards are preserved.

For OpenCode, only the existing family controller-return write is extended.
The same existing atomic incomplete report may include a closed controller
object: result passed/failed/unknown, exact bool forced_tui/forced_server or
unknown, exact signed int tui_exit/server_exit in[-255,255] or unknown. Missing,
malformed, bool-as-exit, oversized and text values do not become fabricated exits.
Raw report fields, PIDs, errors/paths/transcripts are excluded. All other case/
phase writes keep their prior shape. Outer result remains incomplete, with no
test count or success exit; normal runner completion overwrites the stub with
the existing final report. No new file, collector or process mechanism is added.

## Verification

From works/ using locked dependencies, ordinary processes only:

```
uv run --locked pytest --no-cov -q tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_native_incomplete_report.py tests/unit/test_opencode_readiness_fixture.py
# Final183 passed in0.86s
uv run --locked pytest --no-cov -q tests/unit/test_claude*.py tests/unit/test_opencode*.py tests/unit/test_native_incomplete_report.py tests/unit/test_native_isolation.py tests/integration/test_worker_shutdown.py tests/integration/test_timer.py
# 1781 passed in35.02s; before seven final additional OC branch/malformed
# controls, all of which pass in the final183 run above. Production source
# behavior was already final for this broader execution.
uv run --locked ruff check tests/native/claude/channel_darwin.py tests/native/claude/channel_controller.py tests/native/test_claude.py scripts/run_native.py tests/native/opencode/family_controller.py tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_native_incomplete_report.py ../probes/TASK-040/source_guards.py
uv run --locked ruff format --check tests/native/claude/channel_darwin.py tests/native/claude/channel_controller.py tests/native/test_claude.py scripts/run_native.py tests/native/opencode/family_controller.py tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_native_incomplete_report.py ../probes/TASK-040/source_guards.py
# Lint pass / eight files formatted
uv run --locked python ../probes/TASK-040/source_guards.py
# All guards pass; exact seven-file SHA256 receipt in source-guards.json
```

The actual Darwin helper runs ordinary Python children exiting0,6,7 and SIGTERM
(-15), each in default and controlled contexts. Default6 still asserts failure;
controlled6 returns6;7 and signal remain failure in both contexts. Known event,
birth/subscription, invalid PID/filter/flags, malformed/undecodable status and
existing closed report/stdout privacy controls still pass. Functional controls
verify every required lifecycle proof independently for both0 and6, including
unknown/replacement, automatic assistant/channel user and history/cursor/manual
no-op controls; unsupported/unknown statuses fail. No status-only success.

OC tests execute the actual existing final marker call extracted from its source
for normal, failed, forced-TUI and forced-server report branches. Typed unknowns,
signed limits, missing/malformed reports, privacy, case/phase confinement and
existing runner interruption/final-overwrite controls pass. These tests do not
claim actual native cleanup or process exit, and launch no client.

[AST guards](source_guards.py) and [receipt](source-guards.json) verify exact
controller reversal of only the controlled_end argument, exact family reversal
of only the same-marker write, unchanged whole remaining controller and cleanup
ASTs, unchanged helper subscription/PID/filter/flags/decode/wait and unchanged
automatic/manual history validation tail. Removing just the new closed OC
projection restores the prior complete runner AST, including atomic write and
final overwrite. Runtime source, workflows, dependencies and native audit match
the accepted baseline. The only works/ diffs are the seven stated files.

git diff --check passes. Root LICENSE SHA256 remains
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
All ordinary test children ended; no active executor resources/watchers remain.
No native client, paid inference, Docker, hosted CI, dispatch/retry, push or
publication was used. No product interface, timeout/wait, pin, tracer lifetime,
audit or runtime changes are included.

## Limits

CI47839909697 exact5814 remains whole FAILURE: Mac11P1F with actual original
timer+6; Linux job watchdog cancellation with incomplete OCcontroller-return.
Historical cause/category/order remains unknown. This correction changes only
approved verification semantics and future bounded observation; it does not
prove automatic-history completion for the old failed case, identify its timer
error category, prove OS/controller/tracer exit from a marker, or fix the Linux
wait. TASK-033 remains incomplete at0/3; manager owns any next coherent CI.
Earlier task/review/source and all failure/cancellation evidence are preserved.
