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

## Field allowance and input path follow-up

main reads registered settings string at globald687770 and calls parseSessionSettings
acd6430. That function trims input, reads a file for the path form, unmarshals a
map, sorts keys and validates them with the same ValidateSessionSetting. The
CLI settings initialization call list includes applyUserSettings before
applySessionSettings; the latter applies supplied override entries via Effective.
This is field replacement, not arbitrary recursive object merge. Existing user
statusLine properties must be copied into the generated local statusLine object
before replacing the command with the preserving delegate wrapper.

Lazy allowed-field map init.func1/func1.1 builds the field index by reflection.
Exact reflected CliSetting descriptorcf8d628 has kindstruct/size576/43fields.
Its field21 at byte232 is StatusLine with JSONtag statusLine,omitempty;
field23 Overrides has JSONtag"-". Selected descriptor facts are reproduced by the
updated pin-checking inspector and bounded relocation reads. Retained allowed-
field/input/init/main-input bodies make these observations reviewable. This
supports statusLine as a known native setting; actual command execution/session
priority and unchanged HOME still require the new Native composition case.

Product8300949a writes the local override resource, derives runtime's effective
status source from the actual original process --settings arguments, and includes
closest project settings in exact-ID/fresh ordinary launch plans. No new common
interface, profile location or service. Public capabilities remain empty.167
Antigravity portable tests/Ruff pass; full final QA and Native composition pending.

## Local product source independently accepted — reviewer/1

Exact8300949a/product with ff459bd2 expanded source proof: no further source finding.
Independently reran final pin-check inspector and reproduced JSON/statusLine field
facts; independently disassembled four additional input/init/allowed-fields/main-
input bodies byte-for-byte. Existing four source bodies were previously reproduced.
User settings apply at a8d20f0 before session settings a8d2188; parseSessionSettings
trims/reads file or JSON, validates sorted keys; reflected StatusLine is a known
field. Native command execution and side-effect preservation remain actual checks.

Inspected configure/local selection/current/launch implementation and tests:
local resource stays inside selected config directory; native HOME is read only.
Status properties, disabled state and original delegate are preserved; unrelated
HOME hooks/settings are untouched. Runtime validates the original process's actual
settings file/inline override and uses HOME only without a status override; bad
provided overrides cannot fall back. Current owner/view checks remain. Closest
configured ancestor supplies nested launch --settings; fresh argv fabricates no ID
and exact resume retains --conversation. No common interface/boundary change.

[Source/check record](review-local-settings-source.json),
[independent full output](review-local-settings-full-macos.log):167Antigravity
checks pass2.51s; Ruff/format264files pass. Exact isolated revision passes3025tests,
12native deselected,89.86% coverage99.95s. All352tracked works/ files in tested
snapshot independently equal committed8300949a bytes. ReviewerNative0.

Source component accepted. Final installed package/Linux QA and actual generated
local settings/current ID/user output/unchanged HOME in regular and nested launch
remain pending. Public caps/fullTASK026/normal exit not accepted. Developer may
continue ordinary9b39973a verification without additional approval/preflight pause.

## Final package/Linux QA independently bound — reviewer/1

Exact5773aee9:487 QA and508 Native-case input hashes independently equal committed
bytes. QA manifestec898d2cc762f8555ea7a9c49d2ac2b20eb80fc55e899e57c6d7480065aed4b5;
Native manifest1f0d7c8d5ce1b7f0967c0a83b6e4b799643f9a788c3929c1d545d071247c23e5.
Both package hashes verified and every108 wheel/sdist product file independently
equals committed source. Final3025macOS89.86%92.73s and3025Linux90.00%117.20s
reports/29distribution inspected; Linux report bound to exact QA manifest and
owned QA container independently absent. Final source/package QA accepted narrowly.
Native config behavior remains separately qualified below/in actual result reports.
