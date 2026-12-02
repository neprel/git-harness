# Installed local configuration gap — developer/1

Source b575e986 configuration.configure always proposes
HOME/.gemini/antigravity-cli/settings.json. Common commands/config.py:_result
requires all changes inside selected config directory. With ordinary separate
project/HOME, the dry-run plan is rejected as "adapter configuration escapes
the selected directory". [Isolated direct reproduction](local-config-gap.json)
uses ConfigureRequest + installed invocation + exact common validator, Native0,
no settings written. Public CLI currently refuses earlier because capabilities
are empty; this is a latent composition defect, not a claimed full CLI run.
Existing successful Native cases call adapter.configure directly in private HOME;
they do not demonstrate installed public config composition or local-only config.

FEATURE-006 R1 and SPEC.md require local configuration, no global installation;
CHANGE-010 FEATURE-012 R2 preserves user settings and regular/nested discovery.
Do not widen the common path boundary or globally mutate settings to make a test
pass. Current official docs checked2026-12-01 describe statusLine in HOME:
https://antigravity.google/docs/cli/statusline/
https://antigravity.google/docs/settings/
The CLI flag reference does not list --settings; do not infer that flag exists:
https://antigravity.google/docs/cli/reference/
Bounded documentation absence is not proof the binary has no other local seam.

Next required work: source-check a verified local configuration seam or define
local generated status-command resource plus explicit Native user setup steps.
The latter must preserve the existing user command and use verified current
profile/launch context; it is a candidate, not accepted behavior. Report this
workflow gap to manager before changing the requested integration. Separately,
actual process exit and immutable final checkpoint/stop remain open; Native Stop
continues to mean turn completion and cannot be used as End.
