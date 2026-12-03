# Channels startup budget: confirmed phase gap, actual cause unknown

Developer/1, TASK-028, 2026-12-03. Manager authorized read-only source inspection
and controlled-clock reproduction while0bb31ff1 is independently reviewed.
No product/test runner change, Native execution, additional query, socket or
process launch. This report does not select a runtime fix or authorize a run.

`channel_server.serve`134 creates Budget(DEFAULT15) BEFORE waiting for wire.ready.
The same deadline bounds the normal handshake, parent capture retries, and
publication retries. When exhausted, the outer channel.ERRORS handler sets
wire.failed, emits the fixed parent/publication warning and finally sets stopped.
Even a valid late ready event leaves publication only the original remainder.

`channel_wire.consume`145 independently starts a15-second input deadline. While
not ready, or while a partial frame is pending, it enforces that deadline. Each
completed input frame resets it; idle fully initialized input can wait without
a deadline. Therefore the consume startup bound is not the same total deadline
as serve. Merely moving serve's Budget after ready would remove its initial
bound and still leave consume's bound; it is not a demonstrated complete fix.

`main` starts the ingress worker before consuming stdin. Serve failure sets the
shared stopped event, so consume then stops even when its own frame deadline
would still permit input. EOF exits consume; main finally sets stopped and joins
the worker for DEFAULT+1, returning failure if it remains alive or wire.failed.
EOF/child death never grants parent cleanup authority. No lifecycle or cleanup
change is proposed. A hypothetical successful isolated consume below does not
claim a successful concurrent main: the independently expiring serve would
stop it first.

[Actual-function controlled-clock counter](check_claude_channel_startup_budget.py)
and [results](claude-channel-startup-budget.json), run from works/ with
`uv run --locked python ../probes/TASK-028/check_claude_channel_startup_budget.py`:

| Actual function / fixture schedule | Observed result |
|---|---|
| serve: ready0, metadata available after2 | publish1, handle1, clean fixture stop at2, no warning |
| serve: ready14, metadata available after2 | deadline15, capture retries10, publish0, failed/stopped/fixed warning |
| serve: ready20, metadata immediately available | deadline15, ingress0/capture0/publish0, failed/stopped/fixed warning |
| consume: initialize14, initialized20, EOF21 | negotiated/ready true, one initialize response, normal EOF21 |
| consume: initialize14, initialized31 | timeout29, negotiated true/ready false |

The actual unmodified Budget, serve and consume execute. Clock, selector/read,
Ingress and capture/publication are controlled fixtures; no actual identity or
registration is invented. These demonstrate source behavior, not Native timing.
Existing real-pipe startup/partial-frame/EOF and publication/ingress-lifecycle
tests also pass: `uv run --locked pytest -o addopts= -q tests/unit/test_claude_channel.py -k 'input_startup_or_partial_frame_timeout_and_eof or child_waits_for_native_publication_then_closes_only_its_ingress'` (3 PASS).

The test controller permits45 seconds for complete Native onboarding, including
multiple independent consent screens. That alone does NOT require a MCP child
to exist for45 seconds before initialized, nor establish that it did so in the
hosted failure. FEATURE-008 R1/R2 require normal consent, actual session/owner
verification and fail-closed uncertainty. FEATURE-006/default timeout preserves
finite operation bounds; no approved source here states that handshake plus
publication must share one15-second total, or grants a new startup allowance.

Bounded read-only inspection of the hash-verified pinned Intel Claude2.1.295
Mach-O as data is recorded as [offsets/hashes/facts](claude-channel-startup-static.json).
No Native/source files were executed or copied. Project-MCP consent updates
enabled/disabled configuration; development-channel consent is a distinct UI.
The SDK connect method awaits transport connection, sends initialize, awaits
the response and sends notifications/initialized directly. The local stdio
construction/connect slice contains no identified consent UI wait. This does
not establish complete outer consent/spawn ordering, scheduling latency or the
actual hosted handshake times. Native SDK-manifest/in-process shortcuts are not
evidence for this stdio child. OpenCode's verified context-before-attach ordering
is an analogy, not proof of Claude's startup requirement.

Minimum candidate for manager assessment, NOT implemented: retain a finite
pre-ready bound and the existing consume partial/startup/EOF/cancellation rules;
after actual ready, start the publication operation's existing15-second Budget
instead of consuming handshake time from it. This would change the combined
maximum and needs an explicit scope decision plus both-loop/main controls and
original review. It would NOT solve a handshake arriving after both startup
bounds. No longer handshake timeout,45-second allowance, removed bound or
new phase authority follows from this counter.

Current precise gap: no retained hosted timing for child start, initialize,
initialized, capture attempt or publication refusal. The last blank frame and
read_registration FileNotFound do not identify one. Thus this read-only work
supports investigating phase allocation, but not a causal runtime patch on its
own. No parent parser, helper, UI input, guard or timeout change. Last actual
three FAIL and0bb31ff1 timeout-localization source review remain separate;
TASK-028 WORK, TASK-016 held, shared cycle gated on actual Claude acceptance.
