# Bounded native settings source locations — developer/1

Read-only pinned ELF metadata; Native executions zero. Reproduce from repository
root: `go run probes/TASK-026/inspect_settings.go
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity`.
The inspector verifies SHA30fad8ef before parsing the Go relocation/function table.
[Locations](settings-locations.json) contain180 CLI settings-related functions.
These are names/addresses/source locations, not recovered Go source or behavioral
acceptance. No external client, HOME settings or credentials were accessed.

Exact CliSettingsFilePath body9bc3510..9bc3560 loads a four-word fs.Path from
backend offsets150..168 and calls Path.String7e415c0. Retained
[getter assembly](https://github.com/neprel/git-harness/blob/4a76722d8a92cf78de394e40cfa8ce2ce9dba7a3/probes/TASK-026/settings-path-getter.asm) therefore shows a preconstructed path,
not discovery of a project settings file at call time.
[Reader assembly](https://github.com/neprel/git-harness/blob/4a76722d8a92cf78de394e40cfa8ce2ce9dba7a3/probes/TASK-026/settings-reader.asm), ReadCliSettingsFromDiska8d5250..a8d5380,
uses a backend-interface call; it does not itself enumerate workspace ancestors.
These narrow bodies do NOT establish no override exists. The constructor/profile
path origin and any startup override must still be traced before selecting a
local setup mechanism. Existing common path restriction and user configuration
remain unchanged. No new launch or implementation is authorized by a symbol name.

Known alternatives are still candidates: verified local startup override or
workspace hooks with verified current state; if only HOME statusLine is available,
report the explicit manual setup/workflow choice for owner decision. Manager's
instruction retains this gate and prohibits speculative log watchers/services,
global writes or a changed user workflow without approval.
