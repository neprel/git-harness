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

## Independent source checkpoint review — reviewer/1

Exact550af56f independently verified as pinned ELF data, Native executions0.
Reproduced inspect_settings.go180-location output and final inspect_local_settings.go
function/call/literal JSON byte-for-byte with SHA30fad8ef binary. Independently
re-ran /usr/bin/objdump over all four retained exact ranges; flags/apply/validator/
effective assembly equals committed evidence. No Native client execution.

Flag registration literal/settings description and parse/apply direct calls support
the stated session-only inline/file seam. Validator known-field lookup and
ParseSettingsFields calls precede acceptance; Effective applies supplied override
entries. These narrow bodies do not prove all indirect side effects, statusLine
allowance or actual hook/user-field preservation. No automatic local discovery or
recursive array merge is inferred. Native behavior remains to be verified with
actual generated local settings and unchanged HOME/user output.

FEATURE-006 R1/R4/R6 and manager0638b904 authorize the local-file/run/prime/manual
--settings implementation within existing interfaces. Preserve original status
command/delegation and unrelated settings/hooks, regular/nested launch target,
custom DIR/FILE, dry-run/idempotence/common selected-directory boundary. Do not
widen common configuration paths or relocate Native HOME/profile. Existing
runtime.current currently requires marker in HOME settings; implementation must
adapt this to the actual effective local launch configuration while retaining
current original-owner/view/config validation. This is an integration obligation,
not a new authorization mechanism. No product edit made by reviewer.

Source seam checkpoint accepted narrowly, not runtime/local-config acceptance.
Developer may implement and verify under9b39973a without further unchanged-source
or owner approval pause. FullTASK026/capabilities/lifecycle remain open.
