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
