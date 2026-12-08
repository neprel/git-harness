# TASK-044 follow-up in-work assessment

Reviewer/1; source `91474956e5d0251140aa53219c52715d885be015`,
checkpoint `8df695f0d97834d5ebe83d3d6a3be43769afa3cf`.
**A1 closed for this source. TASK-044 remains in work, not accepted.**

## A1 independently verified

The two-path correction changes the live-path request with
`replace(request, session=native, timeout=budget.remaining())`. The original
cursor, dry_run and other request fields are retained; storage/Core/codecs are
unchanged. The original reviewer control is unchanged and now passes.
Independent **141 tests passed in 1.71s**, including owned runtime, storage,
history and that original control. Permanent cases cover real append delta,
repeat/no mutation, exact cursor/dry_run forwarding and changed sealed-prefix
refusal. [Testcase records](codex-tests.xml), [verification](assessment.json).
All 435 product hashes match source.json; the two corrected paths match exact
Git source. Executor Codex/cycle native passes and 5176 portable passes remain
their reported evidence, not reviewer native/full-suite replays.

## Claude: correct the summary and capture the actual outer boundary

The committed raw claude-task044-claude-events.jsonl contains **three** helper
invocations, not only two as RESULTS.md states:

| Helper / native PID | Mode | Native / helper code | Clean / receipt |
| --- | --- | --- | --- |
| 53 / 57 | fresh | 0 / 0 | true / true |
| 271 / 275 | resume | 0 / 0 | true / true |
| 629 / 640 | resume, different source hash | 0 / 0 | true / true |

The first two share the ordinary source hash. The third has a distinct source
hash and is consistent with the remaining imported owned launch in this full
selection; Channels uses a direct native TUI. The third record must not be omitted
or described as absent. It does not, by itself, supply the missing outer Core
PID/exit or pane status correlation. Preserve the raw events and correct the
narrative/provenance instead of replacing evidence.

Pane records still contain only ordinary fresh/resume. The recorder FACTS block
first executes `int(row["fields"][2])` inside an exception-swallowing try. A
data-only evaluation of the exact recorded literal confirms numeric0 and1 emit,
but an empty status emits nothing. [Boundary control](pane-capture-boundary.json).
This demonstrates a missing diagnostic branch, **not** that this failed pane was
necessarily signal-dead or that its status was empty.

The inherited Scenario.exit requires pane_dead_status == "0"; it remains the
right assertion. Helper/native0 and clean=true do not prove the outer Core/pane
exited normally. `launch.interactive` normally forwards its child's exit after
launch cleanup, so the missing boundary is above the already captured helper:
outer Core return/exception/signal, corresponding pane status/signal, and identity
correlation to helper629/native640. Do not invent a final-sync/stop error from the
aggregate controller exit1 or weaken that exit assertion.

Smallest justified next step: fix only the diagnostic boundary so it always emits
a closed record before the assertion, even for blank/non-numeric status. Record
presence/parse result and bounded numeric status/signal separately, plus phase and
existing PID/birth correlation. Reuse the existing outer-Core stderr/exit capture
boundary where possible. Record a diagnostic write/parse failure as unavailable
instead of silently implying no invocation. Verify numeric, blank and error cases
using ordinary data first; no new framework or additional native-helper probes
are needed. A new native operation, if manager later coordinates it, must retain
the original assertion/resources and cannot clear the historical R7 failure by
simply producing a later pass. The old R7 operation lacks the facts to reconstruct
its exact cause now.

## Antigravity: demonstrated output-relay defect, no DSR race in this operation

Independently verified the complete18472-byte stream hash and contiguous ordered
chunk offsets. The last watcher predicate uses prefix18086 with recorded hash
af4fa2e1…. Before it:43 chunks/feeds,3 mode replies,2 cursor observations and
**zero DSR replies**. The sole DSR reply is after this predicate in termination
output. The earlier DSR-reply race hypothesis is not supported for this capture.

The existing data replay matching the failed frame proves reproducibility through
the same renderer; it does not prove byte fidelity. In
`works/tests/native/claude/channel_controller.py`, Renderer.__init__ configures its
cat-only PTY by clearing ECHO/ECHONL, but leaves output post-processing enabled.
This is a second terminal-output stage for bytes already emitted by Native's PTY.

Ran one bounded data-only transport comparison using the unchanged existing
Renderer and the saved18086-byte prefix, with private HOME/socket/FIFO/PTY only:

| Output relay | OPOST / ONLCR before control | Current frame | Exact watcher rows |
| --- | --- | --- | --- |
| Existing | true / true | hash97756a37…, byte-identical to original failed capture; `H_NATIVE_REPLY` suffix | 0 |
| Disable only OPOST on private renderer PTY | true / true | hash0bcb5b44…; `TASK026_WATCH_NATIVE_REPLY` complete line | 1 |

[Reproducer](render_transport.py), [result](render-transport-result.json). No
native harness ran, no captured bytes changed, no DSR responses or oracle logic
were changed. Both private renderers were closed/removed. The unchanged exact
line predicate recognizes the resulting complete watcher line. Absence of a
contiguous marker in raw bytes was never proof of missing text: incremental
terminal updates can retain a prefix from prior screen state.

This justifies a **narrow test-fixture transport correction**: disable output
post-processing on the renderer's own output relay PTY at the existing termios
setup site, while preserving echo suppression, output-only ownership, geometry,
queries, input restrictions and exact current-frame oracle. Add a data-only
cursor/newline/prefix relay control and check users of the shared Renderer. Do
not alter Antigravity runtime, accept suffixes, use history/scrollback as completion
or create a new emulator/framework. The saved-stream corrected frame is not a
fresh native pass. Timer had not started in the captured delivery operation;
normal exits, watcher/timer completion and required affected native selections
still need exact-source verification after the fixture correction.

## Disposition and limits

Correct the Claude evidence summary, the demonstrated renderer relay defect and
the narrow outer-status diagnostic branch. No further speculative runtime patch
or repeated unchanged native gate is justified. Keep task work/incomplete and
hosted execution gated. Preserve original R7, instrumented and interrupted results
as separate evidence. The earlier R3 render diagnostic is not an R7 source pass.

Reviewer actions: ordinary141-test A1 verification, static source/receipt analysis,
ordinary-Python recorder boundary control, and two private data-only existing-
renderer controls. **Zero native harness calls**, no owner state, product source,
oracle/status assertion, task transition, installation, Git staging/commit, hosted
dispatch, push, publication or session/trigger change. The earlier failed A1
assessment/control and all original capture bytes remain unchanged.
