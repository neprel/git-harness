# Foreground default model correction — developer/1

Product9b52b349/c278 wheel unchanged. Native's actual unmodified default observed
in711ed9aa is Gemini 3.1 Pro (Low), footer Gemini 3.1 Pro · low. Private fixture
uses gemini-3.1-pro-preview, mapped from gemini-3.1-pro-low by pinned ELF source.
No --model argument or product model override is added. Native catalog/current
model resolution still belongs to product, with original guards unchanged.

Source: inspect_foreground_default.go verifies pinned SHA then reads Go metadata
and exact string spans without executing Native. Reproduce from works with:
`go run ../probes/TASK-026/inspect_foreground_default.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity`.
Metadata locates geminimodels.map.init.0 at8e467e0..8e46f50; MapModel at8e475d0.
foreground-default-map.asm is a narrow llvm-objdump excerpt of map initialization:
key0x6777200/18 bytes, mapassign_faststr8e46828; value0x67be2e1/22 bytes stored
at8e46854. foreground-default-model-source.json retains exact literals/locations.
No broader default meaning or server availability is inferred.

Private candidate now accepts an explicit expected header; old3.8 default remains
unchanged for existing probes. Foreground's own oracle binds observed3.1 header,
retaining API-key/modal/paste/cursor/exact-row guards; semantic submission and
empty normal-exit readback share it. Offline tests reject unknown/old model,
modals, wrong cursor/paste mode and duplicate composer. Fixed mock budget and
context validation remain two MAIN replies, known title auxiliary, no retries.

Native0 Linux preparation exercises installed shared checker, actual frozen
loader and all focused tests; missing old manifest reference FAIL was preserved
in foreground-native-default-preparation-missing-manifest.json. Corrected same
shared checker preparation passes with container removal/absence. No Native
artifact copied or executed in preparation. New manifest527 inputs, SHA
c54e64e97781cd1d5f408228ad3ee274710a0b7d99c9f087dd9e1f4b1bbf0119.

Next ONE foreground-native-default-result with45/60/85s under9b39973a: public
CONFIG/run in nested cwd; natural ID/Core and baseline2; current native API to
SECOND; unsynced suffix plus two inert timer/watcher records; exact emptycomposer
normal CtrlD exit must finalize canonical4 and stop only original workers.
No forced cleanup/Stop-as-End acceptance. Fresh result only; old FAIL unchanged.
