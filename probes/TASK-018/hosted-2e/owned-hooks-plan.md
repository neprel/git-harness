# TASK-018 ordinary fixture prerequisite mapping, source only

Concrete existing mechanism: git_harness.harnesses.claude.configuration.hook_edit
builds the installed-invocation-guarded selective SessionStart/SessionEnd edit.
Public configure calls (hook_edit, channel_edit), validates both and applies both.
The ordinary PRIVATE fresh fixture can call the SAME hook_edit(request), validate,
apply; omit channel_edit entirely. No schema/disable flag guess, permission/trust
setting, enablement, deletion, Native flag or product/API change is required.
Assert fresh fixture .mcp.json absent before/after; retain seeded user env and
existing /usr/bin/true SessionStart preservation checks. Core run still owns the
same native child and original receipt; supervisor finalization does not require
Channels startup. Adapter fallback still must prove owner/empty/tmux safety.

Mapping for original review before source delta:

| Existing requirement/proof | Maintained location after proposed private fixture change |
| --- | --- |
| Owned supervisor/start/resume/clear/normal exit0 | test_claude.py::test_owned_core_ordinary, current controller |
| Real workspace trust/known native input | same ordinary onboarding and actual owner/empty check; no pretrust |
| Safe tmux exact delivery/history/worker cleanup | same ordinary installed Core scenario/assertions |
| Selective installed guarded lifecycle hooks/user entry preservation | SAME hook_edit source, same fixture preservation assertions; test_claude_configuration.py |
| Public full configure produces hooks and managedMCP/selective user preservation/conflict/idempotence | test_claude_configuration.py existing full Adapter.configure tests |
| Actual full configuration/MCP/Channels opt-in/consent/native delivery/busy/finalization | test_claude_channels.py existing native node/channel_capsule.py:145 still full HARNESSES.configure; earlier actual positive preserved |
| Global all-five transfer | existing cycle source/full configuration unchanged, earlier positive preserved |

TASK-012 acceptance requires Python-generated selective hook merge and lifecycle,
verified delivery/history; it does not require unused MCP launch in EVERY native
node. FEATURE011R7 retains11distinct maintained nodes; none removed/skipped.
FEATURE003/006/008 owner/timeout/uncertainty/history interfaces unchanged. Private
hook-only setup is not a new public configure mode or claim that public configure
omits MCP. Normal configured users retain full current behavior.

Current attached fixture can remain (legitimate open TUI), same key/owner/empty/
history/normalCore0/cleanup bounds; optionalMCP menu should no longer be introduced
by this private hook-only preparation. Do not add Esc or any new key. Do not strip
Native environment, write a pretrusted setting or modify server entries. Actual
Native behavior remains unproved; mapping review first, then minimal exactsource
and image preflight before ONE ordinary360. All TEN positives/Agy/cycle excluded.
Prior attached/reader/detached FAILs remain; whole018/finalhosted OPEN/016 waits.


## Independent prerequisite mapping review — reviewer/1

Source-only mapping PASS for plan40e769e6. Existing hook_edit is exactly the
installed-invocation-guarded selective lifecycle edit used by public configure;
validate/apply on the fresh private ordinary fixture introduces no new public
mode or guessed Native schema. Assert .mcp.json absent before/after and preserve
seeded user settings/hooks. No concrete FEATURE003/006/008/011 resource conflict
was found. Preserve original owner, actual empty/tmux, history, Native/Core exit0,
worker and deadline requirements. This is not actual Native acceptance.

Clarification of a0439ce6: full configure followed by private generated-entry
omission was a permissible example, not a compulsory ordinary-fixture prerequisite.
Using existing hook_edit alone is also permissible when coverage claims are
accurate. Public configure still validates/applies hook_edit plus channel_edit,
and its merge/conflict/idempotency/dry-run/installed-resource coverage remains in
test_claude_configuration.py. Channel capsule:145 calls full public configure
with installed invocation and actual Native consent/startup/delivery follows in
its separate accepted node. No need to replay that positive for this separation.

For the concrete delta, update acceptance.json's Claude configuration entry to
its full-configuration Native node, tests/native/test_claude.py::test_channels_existing_tui,
and describe ordinary hook-preservation coverage separately. The plan table's
reference to test_claude_channels.py should use that actual test_claude.py node.
This corrects maintained traceability; no node/case/requirement is removed.
Ordinary remains selected for its lifecycle/check/run/history obligations;
Channels/busy and global nested cycle remain selected as before. Existing
configuration/map controls from a0439ce6 already pass16 checks; no tests or Native
runs were repeated for this source-only plan. Concrete minimal implementation,
exact source/image preflight and actual ordinary result remain pending. No new
key/flag/trust setting/product edit, extra owner gate or unchanged Native retry.
All TEN positives and prior failures stay preserved. Reviewer Native/model:0.
