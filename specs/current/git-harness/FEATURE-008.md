# Claude Code integration

## R1 - Native integration

Run the ordinary interactive Claude child in the selected launch directory,
configured native home/profile and canonical registration target. Resume the
requested saved SID with the native resume interface. Use lightweight native
metadata/hooks to bind SID, process/create_time/boot and cwd; do not hash the
native binary, parse raw process tables through custom ctypes or repeatedly
revalidate fixed parent argument lists. Missing optional procStart/native fields
follow FEATURE-003 R6; actual session/PID disagreement is still an error. Keep
the accepted rare clock-rollback plus PID-reuse limitation explicit.

Register the actually started Claude session even when Channels is not selected;
agent.json must not remain attributed to Codex after successful Claude init.
No generated discovery prompt or endpoint-ready handshake blocks ordinary user
input. Repeated start/exit and zero-turn exit must not leave a permanent launch
conflict. A real different active owner still blocks duplicate startup.

Keep the selectively merged project .mcp.json declaration for the Python stdio
Channels server and direct SessionStart/SessionEnd callbacks. Preserve unrelated
MCP servers/settings/hooks and normal native consent. Do not move or override
user configuration merely to make this integration work. Test actual native
configuration discovery in private default/custom profiles and nested targets.

When development Channels is NOT selected, the configured MCP helper remains a
valid inert stdio MCP server: complete the ordinary MCP handshake and standard
discovery with no experimental claude/channel capability, expose no active Git
Harness delivery ingress, send no channel notification and create no registration/
cleanup authority. Exit cleanly on stdin EOF. This prevents an
expected no-opt-in mode from appearing as a broken server. Direct native launches without selection remain inert; do not silently enable
their Channels. Managed git-harness run for fresh/resumed Claude MUST select
the existing native development channel server:git-harness in its native argv,
with the supported selection preceding other options. Preserve the native
development warning, project/MCP trust, account eligibility and organization policy;
never answer consent or edit approval/policy settings automatically. Missing or
denied Channels does not prevent truthful registration/history/lifecycle of an
otherwise running native TUI and never authorizes terminal fallback. When selected,
use the official experimental Channels notification path as the sole delivery to
the actual current TUI, with its selected session/process association. Preserve
unambiguously recognized native opt-in when known ordinary flags precede it;
do not silently select standby merely because the old parser expected an option
prefix. Test known leading options and option-value/prompt ambiguity without
reimplementing the whole native parser. Document verified ordering/mode limits;
keep the development-channel selection first in concise setup examples.

Native channel writes do not provide a delivery admission acknowledgement:
possible submission remains UNCERTAIN (exit5), with no retry/fallback. Verified
busy refusal remains DEFERRED (exit3). With no active native channel, return a
short not-enabled/unavailable message and safe setup/restart action without sending.
Never use composer/screen/geometry matching, terminal emulation, paste/Enter or
shared tmux as Claude message readiness or delivery fallback. Never launch a
headless Claude or replacement MCP agent to deliver a message. Preserve exact
text/from routing, native consent/organization policy and native busy/unavailable refusal. Channels delivery does not inspect or emulate terminal draft content and does not claim empty-composer or partial-input detection that the native interface does not provide. Exact terminal-input/post-paste safeguards apply only to the future shared tmux transport under FEATURE-003 R3.

Hooks perform lightweight registration/owned-worker stop, not bulk history work.
The managed foreground helper waits for the native child, then checkpoints with
its original owner/source and attempts stop even if checkpoint fails. Native
exit0 plus verified zero conversation is successful; native or nonempty-history
errors remain visible. Native in-process clear/fork must update/withdraw the
old selected session; delayed old callbacks cannot touch a successor.

Read/write native JSONL through the owning codecs. An inactive imported transcript
that has its valid imported prefix plus newly appended turns must checkpoint
normally; do not require whole-file equality to its creation seal as a liveness
condition. Preserve actual prefix/cursor continuity, branch/compaction/loss
semantics and interrupted-import no-duplicate recovery. Unknown real writers or
changed required imported content still block mutation.

Reference: [official Channels reference](https://code.claude.com/docs/en/channels-reference).
Keep the existing Python transport implementation; a documentation example using
another language is not permission for a new dependency or rewrite.

## R2 - Acceptance

Verify latest Claude on Linux Docker and hosted macOS with private generated
profiles and local mock APIs. Record actual client/OS/mode identities in technical
reports; no release allowlist in product code/docs. Preserve archived evidence.

Cover ordinary configured launch without Channels: valid idle MCP handshake,
no failed-server notice, current Claude registration, first/later user turns,
normal/zero-turn exit, relaunch and a subsequent different-harness continuation.
With the managed default Channels selection on fresh and resumed runs, verify
exact native notification text, actual receiving turn, idle wake, truthful busy/
uncertain outcomes and no automatic retry. Test direct-native explicit selection
and inert no-selection behavior separately. A recording terminal transport MUST
prove no capture/paste/Enter for missing, denied, busy, disconnected or post-write
uncertain Channels. Preserve current owner/SID/generation, policy/consent and
original history/finalization negatives; no synthetic test proves actual native consent.

Verify native export/import through the portable model, prior-context loading,
new completed mocked turn, appended suffix, no duplicates, normal wrapper exit
checkpoint and original-worker cleanup. A native SessionEnd after MCP death
cannot borrow a new label. Check inactive grown-import recovery, real active
writer conflict and changed-prefix refusal separately. Purely synthetic results
do not establish native compatibility. TASK-058/059 preserved failures and
unknown predicates remain evidence, not a declaration these defects were fixed.

## R3 - Package boundary

Implement the common Harness interface in harnesses/claude/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Construct managed hook entries as Python dictionaries in the adapter. Merge them into the user's settings.json; do not package a JSON template. Keep any necessary executable helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Test the configure method from an installed wheel. Verify that it preserves unrelated user settings and hooks at the native path specified above.
