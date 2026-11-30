# TASK-027 r6 settings absence and additional startup GET refusals

One manager-authorized739f9bb/be6d30b9 invocation launched one ordinary Native
TUI. The trace also has native-binary exec attempts in Native descendants;
this is not a claim that only one binary exec occurred.
The [controller](observation-native-result-r6/controller.json) records the same
nine normal input actions. [HTTP events](observation-native-result-r6/http-events.json)
record health1each, eval1, policy2 and expected settings_absent1. No metric,
event, MAIN or TITLE response occurred before the fixture stop.

The [bounded rejection record](observation-native-result-r6/rejected-http.json)
contains actual GETs for /api/claude_cli/bootstrap,
/api/claude_code_penguin_mode and /mcp-registry/v0/servers, each404/unexpected_get.
No query/auth/body is retained. One raw.githubusercontent.com and one
downloads.claude.ai CONNECT received local503 without forwarding.

[Last stable frame](observation-native-result-r6/last-frame.txt) shows the main
TUI prompt with development channels waiting for organization policy and messages
being dropped until it loads. This is not delivery readiness. The fixture stop
interrupted the development-transition wait before it could return. No Core CLI,
registered-target verification, channel payload or history inspection occurred.
Do not infer that policy response contents caused this transient screen; the
request/state callback ordering was interrupted by the fixture rejection.

[Driver](observation-native-result-r6/driver.json): exit1/export0/
container_removed=true. Controller forced private cleanup=true. Scope consumed;
no automatic retry or extra Native diagnostics. The six earlier bundles remain
unchanged. Product837f819/wheel80d3c51 are unchanged.

Manager and original reviewer were notified. Next assessment is source-only,
bounded to these three actual paths and normal policy-response/load handling.
No wildcard API, fabricated policy/account grant, new Native scope, delivery/
history/exit/finalizer acceptance follows from this result. TASK-027 stays
assigned/incomplete; direct automatic finalization remains absent.
