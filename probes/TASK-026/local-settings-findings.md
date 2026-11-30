# Local session-only settings seam — source checkpoint

Pinned1.5.20 ELF data inspection only; Native0. Reproduce metadata, selected exact
literals and direct call targets with `go run probes/TASK-026/inspect_local_settings.go
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity` from root.

main.init.2 acd7134..714c constructs string8 at66870a1 (settings), description106
at69516ed, and registers it through7708070. Description explicitly states session-
only settings.json keys from inline JSON or file, never saved. Exact bytes and
function locations/calls are in local-settings-source.json and flag assembly.

applySessionSettings a8d45b0..4bc0 iterates supplied map entries, calls
ValidateSessionSetting before storing, then obtains CliSetting.Effective and
replaces the in-memory setting state under its mutex. Its direct call list has
no file write; this narrow body does not prove every indirect effect. Effective
iterates override entries and reflectively sets corresponding fields. Validator
looks up known setting fields and calls ParseSettingsFields. Full bodies retained;
statusLine runtime applicability/normal and nested discovery remain to be tested.

This supports a local generated override file, preserving HOME configuration and
passing --settings LOCALFILE on Native launch. Preserve original status command
via existing delegate. Do not infer a local automatic discovery path, relocate
profile, widen common path checks or claim public config/capabilities yet.
Manager prefers this existing-interface seam if verified. Source review requested;
actual native acceptance must demonstrate HOME preservation and original user
output/current ID in regular and nested launch directories.
