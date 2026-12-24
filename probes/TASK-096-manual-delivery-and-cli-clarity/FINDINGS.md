# TASK-096 discovery

Owner observations are reports, not yet causal diagnoses. Research scope preserves selected assistant/1 state without Native/messages/mutations. Developer contribution ag-pi.md; reviewer contribution claude-output.md; manager owns aggregate/README/requirements. No raw owner data belongs here.

## Verified presentation baseline
Installed executable reports1.0.8. commands/message.py directly formats target.path, result.transport, status and raw adapter reason in normal success/error text. CLI.main likewise emits internal error code/message. FEATURE-003R4 currently explicitly requires target/transport in human output, so changing this requires a narrow approved contract delta; truthful status/exit/no-blind-retry guarantees stay.

Root README overview currently has only caller/CLI-MCP/automation/session/history nodes. Older25962654 flow more clearly showed directory selection→registered conversation, but its runtime-label/version/platform claims are obsolete and must not be restored. README currently links1.0.7 though1.0.8 is published; update its release reference as part of approved documentation work.

## Proposed human-output examples (not yet approved/implemented)
| Outcome | Default text |
|---|---|
| accepted message | Message sent. |
| readiness unverified / definitely not sent | Message not sent: the agent is not ready for input. |
| offline | Message not sent: the agent is offline. |
| uncertain admission | Delivery not confirmed. Check the conversation before retrying. |
| missing target registration | Agent not found. Start it in the target directory. |
| unsupported operation | This operation is unavailable for the current session. |
| active or unverified destination profile | Cannot switch while another session may be using this profile. |

Exact outcome distinctions remain internal/structured: accepted is admission, not processing; uncertain may already have delivered, never auto-retry. Short human text omits absolute descriptor paths, current adapter, transport/API/proof terms and repeated status prefixes by default. Existing --verbose exposes safe troubleshooting details, existing JSON/check/sync/MCP fields and exit codes remain compatible. Keep meaningful user arguments, counts/names/status and required setup actions; do not suppress errors, edit native TUI output, hide explicit dry-run plans or invent success. Exact common wording/affected-command surface to settle in concrete contract packet; avoid a new logging/error framework.

## Proposed README visual scope
Retain quickstart near top, five-client support sentence and concise linked limitations. Expand overview enough to show sender/CLI-or-MCP→directory-addressed running conversations, with watcher/timer sources and history switch path. Then four compact feature blocks, each ONE Mermaid diagram + one usable command + a short outcome/limit:
- Messaging: sender→target directory→existing conversation, explicit outcome; accepted does not mean finished.
- Watcher: selected files→matching changes→debounced notification; alternate inactivity branch one reminder, matching change rearms it.
- Timer: interval/cron→due tick→delivery to current agent; busy ticks coalesce, saved definitions restore on a later managed run.
- History: normal source exit→supported portable checkpoint→destination start/resume→continued conversation; documented losses/explicit Git inclusion remain linked.
No generic architecture wall, stale backend/version tables, new rendering dependency or fabricated universal delivery/lossless history. Render existing Mermaid tools if available, validate local links/CLI examples; preserve concise root README instead of moving guide internals into it.
