# Minimal coherent capture plan — original scope/equivalence review

Developer/1, TASK-028, 2026-12-03. Manager requested this concrete plan before
edits. Last actual47174001945 remains3 FAIL248.19s, independently NOT ACCEPTED
7f51c6fd. No current runtime/test implementation edits or Native dispatch.

## Positive MESSAGE boundary and root-only capture

FEATURE-001 R1 specifies15s **per transport operation**, not per CLI invocation.
Actual MessageCommand -> deliver obtains a bounded mutation lock, verifies the
session, tries native send, then uses safe tmux only after definite unavailable/
unsupported. For an owned Claude session without URL, native send immediately
returns Unsupported. Tmux then performs three fresh verify/probe calls, pane
checks, load, paste, exact-input verification, separate Enter and buffer cleanup.
Each receives its own15s; probe internally shares its request Budget across
metadata/owned/visible checks. Uncertain admission never falls back or retries.
CLI/message print their result/error only after delivery returns: existing
TimeoutExpired.output/stderr may contain partial/final output but generally
cannot identify an intermediate internal stage. The completed actual's private
child files are gone, and the retained raw log/artifact do not retain these bytes.

[Actual-function counter](check_claude_message_composition.py),
[result](claude-message-composition.json): MessageCommand/deliver/Tmux.send,
controlled identity/lock/probe/pane/command boundaries, zero Native/process/socket
I/O. A valid39-second command has four6-second probes, bounded lock/pane/tmux
steps, one paste/Enter, normal delete-buffer, and every operation <15s. It lies
inside the original imported case380s. Native request/hold can begin at Enter;
the counter returns2 seconds after Enter, within unchanged provider hold20s.
This proves the20s whole-command test boundary is not derived from the per-op
contract; it does NOT prove this caused the actual failure.

Proposed TEST-ONLY scope: positive `message` (`expected == 0`) in the shared
ordinary controller, inherited by imported controller. Use its **existing**
remaining case deadline. Small local selection:

```python
maximum = 8 if expected is None else TIMING["command"]
if expected == 0 and args[:1] == ("message",):
    maximum = self.deadline - self.started
# Existing self.remaining(maximum): one unchanged monotonic query + global clamp.
```

No bigger number, extra clock, new per-message budget or change to product
`--timeout15`. Other positive CLI commands, negative/expected-result windows,
provider holds, controller/capsule/runner deadlines, cleanup5 and all receiving/
history/finalization oracles stay unchanged. All-positive CLI expansion is not
needed for the localized message failure and is outside this minimum. The old
`command20` ledger remains a finite allowance for other calls, not a demonstrated
whole-MESSAGE bound. A command consuming the case deadline still fails subsequent
required oracles; no late response or incomplete cleanup becomes a pass. Existing
provider hold20 is independent and may still fail closed; it is not expanded.

For this same positive MESSAGE only, replace PIPE stdout/stderr with private
TemporaryFile descriptors and use the SAME subprocess.run arguments, inherited
cwd/env/group, `input=""`, text mode and the selected timeout. subprocess.run
keeps its root-only timeout kill/reap. Snapshot original file sizes with fstat,
then pread exactly those sizes from offset0 after root completion/timeout;
require exact reads. Decode completed output with the same text/universal-newline
semantics; TimeoutExpired partial output remains bytes. Return CompletedProcess
with original args/returncode/output types. Preserve original failure/cause if
snapshot or spool teardown also fails. Never call Processes.spawn/close: those
create a session and kill groups, which would change real worker/timer topology.

[Ordinary capture proof](check_claude_private_capture_plan.py),
[results](claude-private-capture-plan.json): root exits with a descendant retaining
PIPE ->0.3s timeout; identical argv/stdin/cwd/env/group with files ->root0/same
bytes while descendant remains alive. A genuinely live root still hits0.3s and
leaves partial bytes. Known ordinary fixture descendants are terminated/waited;
this is not product descendant cleanup or proof that actual20s meant root-live.
Reuse the accepted file/fstat/pread principle only, no generic helper/framework.

## Decisive private Channels catch capture

[Pinned source offsets/hashes](claude-native-stderr-source.json) show stdio MCP
connect buffers stderr, flushes it on success/failure, then on success removes
the listener and resumes/drains the stream. Post-ready capture/publication
warnings therefore are not proved retained by that listener. An ordinary Node
PassThrough counter reproduces the listener removal/drain behavior, not Bun
runtime equivalence. Native's known candidate is
CLAUDE_CONFIG_DIR/debug/<known fixture SID>.txt; source inventories that path but
does not prove default file creation/retention of post-ready stderr. No directory
walk, debug flag, new Native request or speculative log collection is proposed.

Proposed TEST-ONLY exact-file route: after the real installed configure result
is verified, precreate output/mcp-helper.stderr0600 in the existing disposable
case; replace ONLY that test .mcp entry's launcher with:

```text
/bin/sh -c 'exec "$@" 2>"$0"' <known private path> <original Python argv...>
```

Quoted positional arguments preserve paths/scripts as data. exec replaces the
same child, adding no concurrent process. The ordinary proof runs the actual
generated version/origin/digest-guarded MCP invocation: allocated PID/full birth,
ordinary parent PID, final argv, cwd/env remain equal; original initialize input
and sole MCP stdout response survive, and the existing post-ready warning is
captured in the0600 file. Missing Claude SID deliberately causes that refusal;
no Native is invoked or impersonated. The first counter needed canonical /tmp
path normalization; its child was killed/reaped before correction.

The modified test entry is intentionally **not** recognized by product managed()
on reconfigure. Preserve initial installed configuration verification; do not
reconfigure after redirection, widen managed grammar, alter production config,
claim the transient entry is the production launcher, or change native opt-in.
Current binding checks final helper identity, not .mcp configuration hash; the
original installed guard executes unchanged. Fixture cleanup removes its whole
private state. This is diagnostic test plumbing, not a new MCP feature.

Minimum product change proposed ONLY in existing private channel_server catches:
retain the exact legacy warning, then emit one optional bounded closed stderr
tag from already-caught error and local stage/callback values. MCP stdout,
exceptions/outcomes, deadlines, retry/ownership/EOF/cleanup behavior stay intact;
diagnostic failure cannot mask the original path. No logger, extra query or
error repr/message/argv/identity dump. Proposed five nullable numeric fields:

| Field | Closed values |
|---|---|
| channel_failure_phase | 1 ready wait,2 post-ready,3 capture,4 publish,5 serving,6 consume |
| channel_failure_type | 1 MetadataUnknown,2 OwnedUnknown,3 GitHarnessError,4 psutil.Error,5 OSError,6 ValueError/TypeError/KeyError,7 RuntimeError/HTTPException,8 other caught error |
| channel_failure_site | fixed1..10 ready budget/wait/post-ready budget/Ingress/capture/capture-retry/publish/publish-retry/handle_request/consume call sites |
| channel_last_callback | 1 capture,2 publish |
| channel_last_type | same closed error groups; last already-caught callback refusal |

Local site is set before the existing call; metadata retry and publish retry
retain only last callback/type, so budget exhaustion can identify the callback
that preceded it. No new callback/invocation or timing query. One line <=256B,
fixed tag and exact keys; unavailable values null. It is diagnostic evidence,
never session authority, native consent/enrollment or admission proof.

Read ONLY the known private capture file once at failed-case cleanup before
TemporaryDirectory disposal. Use a bounded regular/no-follow snapshot and
strict closed-tag/type/range validation. Export only these five fields through
existing failure_observation/stdout allowlist (if selected:23 numeric/34 boolean).
Keep raw stderr private. Missing, malformed, incomplete or conflicting tags stay
unknown; a Native retry may truncate the file, so no claim to complete launch
history or first cause. Guard failure before helper main may produce no tag.

Required implementation controls: both actual controller main paths, negative
windows/args/env/cwd/group/stdin/result/text/partial-error preservation; inherited
FD vs live-root failure; identical global/capsule/holds/cleanup bounds; installed
config-before-test-redirect/final guard identity and stdout protocol; actual
ready/capture/publish/consume catches including retry-before-budget failure,
optional diagnostic failure/privacy and exact public schema. Original reviewer
scope/equivalence confirmation permits minimal implementation per manager;
then coherent source review precedes any manager-selected ONE actual. No new
proposal cycle/owner gate, Native dispatch or proven hosted root cause here.
