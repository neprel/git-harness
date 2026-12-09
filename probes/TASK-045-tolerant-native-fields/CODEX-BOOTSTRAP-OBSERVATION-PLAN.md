# TASK-045 targeted Codex bootstrap finding and observation plan

Read-only investigation requested by manager/1; productec583942/tested94ab39ff,
current CI candidate3d07a0b30aaa5596bb639ce4098bec5d00a00168. No source/test patch,
Renderer execution, Native/client/container launch, CI monitoring/download or
cancellation performed. This file is evidence/plan, not execution authorization.

## Source order and actual functional readiness

Codex launch.py:231 _wait_ready creates API client before launching TUI at236.
Thus initialize diagnostics precede that TUI. After TUI starts, _bootstrap114
calls owned.root138 -> client.loaded()/thread; thread/read diagnostics can then
share its inherited TTY. Required row/status validation and registration follow.
Known optional absence messages are exactly `warning: Codex thread/read: missing
optional native field sessionId` (also path/cliVersion); additional field message
uses escaped bounded field repr. The ordinary test controls use these actual
helpers, not an alternative diagnostic writer. None establishes which of these
messages the current latest hosted client actually emitted.

Existing CODEX adapter test does NOT use current cursor/prompt geometry for
readiness. View.__init__ (controller.py:149-237) pumps PTY, checks launch-child
proof and live exact registration; after registration it verifies RPC loaded/
direct input/root idle at264-275. Message sends use CLI/native API (375), not
Enter on a geometrically selected composer. Completion584 uses exact event
counts, probe/root idle and empty pending queue. Therefore moving rendered cursor
alone does not falsify THESE readiness predicates.

The genuinely terminal-dependent predicates are trust-dialog text in pump and
normal close: finish402-423 writes /quit, pumps until fresh escape-stripped
transcript contains /quit, then Enter and actual process exit. A bootstrap output
interference could matter ONLY if it changes native input state/trust handling,
prevents actual composer receipt/echo, or damages native behavior used by the API.
Those effects have not been demonstrated. Existing cycle also uses Core/API idle
for Codex current; unlike Claude, no Codex cursor predicate in enter (442). It
checks rendered typed-value echo before Enter. Its real frame readiness can be
tested only with the actual interleaving/native input outcome, not a claim that
print changes cursor.

## Existing captured data is insufficient for causal current replay

Two relevant retained controlled raw PTY streams were inspected by byte metadata;
see CODEX-BOOTSTRAP-CAPTURE-INPUTS.json. Both precede TASK045 and contain zero
`warning: Codex` bytes. Neither gives the current latest-client RPC payload, actual
new warning boundaries interleaved with repaint, or simultaneous readiness/cursor
facts. Existing Renderer (claude/channel_controller.py:266, feed/capture/cursor)
can replay raw bytes as a cat-only tmux screen, but injecting new warnings at an
arbitrary archive offset would fabricate the race/order under investigation.
A final rendered screen alone cannot show native input state or whether /quit
would be received. No causal current-prompt/cursor result is claimed, and no
synthetic replay is substituted for real observation.

## Minimal proposed observation, only if manager authorizes

One existing CODEX-ONLY Docker acceptance case on exact reviewed product bytes;
no matrix/cycle/other-client run. Reuse current CI image and captured manifest,
not a new version choice. Verify installed436 product hashes against94ab39ff and
manifest's Codex binary/version/digest against this CI acquisition. Do not use
owner-host clients/configuration. Reuse existing workflow native-linux container
flags unchanged: network none, loopback DNS, init,2cpus/2g/256pids, cap-drop ALL,
SYS_PTRACE+NET_BIND_SERVICE, private hosts, no-new-privileges and existing /reports
mount. Run existing `uv run --locked --offline --no-sync python scripts/run_native.py
--inside --manifest /opt/native/manifest.json --client codex --suite acceptance
--report /reports/native-acceptance-codex.json`. Do not run outer six-case loop.
Preserve original capsule mock Responses provider, delayed busy response, exact
requests/refusals, credential isolation, installed-code origin, process ownership,
strace/invocation audit and normal cleanup. No paid/external inference.

Need observation before destructive cleanup, not only final saved terminal.bin:
use the existing controller's active.transcript/state/report/checkpoint machinery
and the existing cat-only Renderer for copies of observed PTY bytes. A minimal
FIXTURE-ONLY observer (not yet implemented/authorized) should snapshot on actual
warning transition and existing registration/message/normal_close transitions,
not periodic polling or an elapsed-time failure. Copy raw current stream before
cleanup at controller's existing before_cleanup_export boundary (829) even on
failure. Preserve original bytes and secure private raw artifacts; public report
only closed safe facts/hashes/phase names. Reuse before_cleanup snapshot export.
For a live still-waiting case, observation must explicitly expose its current
existing phase/predicate and transcript via that same observer BEFORE cleanup;
current source checkpoints alone cannot reveal the in-memory live PTY stream.
Do not steal bytes from the live PTY master via a competing reader.

For each bounded observation record actual warning operation/fieldname, stream
byte offsets/order relative to TUI paints, rendered screen+cursor from EXACT
received bytes, current registration/owner/API status already queried by the
original controller, original predicate result and consent/input/quit action.
Do not add new prompt/cursor acceptance rules. Preserve original assertion
outcomes and mock request evidence; observe original /quit echo and normal exit.
Only if an actual frame/state contradiction occurs compare warning position,
subsequent native repaint, original predicate and actual next input outcome. A
pixel/cursor displacement without failed original readiness/input is not a bug.
If case completes normally, report that one-case limit; if still waiting, report
current phase/frame/facts without new timeout/cancellation/failure inference.
Any fixture observer code/execution requires manager coordination first; no
product patch, diagnostic suppression, new framework or broad instrumentation.
