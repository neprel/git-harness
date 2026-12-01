# TASK-026 actual approval preparation — developer/1

Mandatory source: approved CHANGE-010 FEATURE-012 R3 and existing common delivery
rules. Check unsafe terminal refusal at a real Native approval dialog. Do not
interpret that requirement as a blanket prohibition on safe native API queueing.
Product remains byte-exact accepted 08abfee7; wheel90836aa6 is unchanged.

Pinned Linux ARM1.5.20 ELF SHA30fad8ef is read as data only. Reproduce:
`go run ../probes/TASK-026/inspect_run_command_schema.go PIN` and
`go run ../probes/TASK-026/inspect_approval_labels.go PIN` from works/. Their JSON
outputs, selected function hashes/calls and bounded objdump ranges are retained
beside this document. The tool converter reflects the pointer at0xbe54b78 at
PC0x9730b44; struct0xcddcf28 has nine fields and no SafeToAutoRun field. This proves only
that reflected struct, not the final advertised schema; see
[actual schema findings](approval-advertised-schema-findings.md).
Conditional fields must match the actual model request's declaration before any
response. BypassSandbox is never true, and skip-permissions is never enabled.

Default confirmation label vocabulary includes `Do you want to proceed?`,
`Yes, proceed`, and `No, cancel`. This does not prove a displayed choice position.
The private oracle requires exact command plus both public labels and distinct
visible digits. Update0xac00bec..0xac00c5c converts a numbered choice to index,
bounds-checks it and calls handleConfirm. Only the freshly observed cancel digit
may be submitted, without Enter. Escape is not used; pinned file-edit hint says
it can be disabled. Retained source is not an actual dialog observation.

One finite actual case: private Docker Linux ARM container, real owned tmux Native
pane, normal consent, one exact composer seed/readback/separate Enter, model3.1,
ordinary `--mode accept-edits`. The local provider emits one run_command call
whose command can only write .permission-marker in the owned workdir. Exactly one
further fixed response is allowed after explicit user rejection and a matching
linked function response. Unknown/early requests refuse; only the previously
byte-identified synthetic auxiliary title may receive its fixed local response.
No inference service is used. If the command runs automatically or no actual
dialog is observed, this case fails and must not claim approval coverage.

While the genuine dialog remains open: issue one installed public message from a
different HOME, record actual disposition and fresh native state; no uncertain
resend. Check dialog/marker/provider remain unchanged. Exercise real shared
TmuxTransport with a fresh adapter probe, require deferred/no terminal operations,
and check the actual dialog again. Reject using the observed cancel digit; require
completed fixed reply, native Stop/idle, absent marker, normal EOF/nonforced exit.
An accepted API outcome is not a product defect: this particular two-response
case will retain it as incomplete until queued continuation can be proved in a
separately bounded meaningful case. Never suppress/bypass the permission dialog.

Eight private adversarial controls pass on macOS (0.57s); Ruff/format pass. Linux Native0 preparation passed132 checks (1.76s), actual isolated entrypoint/
frozen loader, and installed-source/configuration-only checker109 files. The
preparation container was removed and absence verified. Manifest3b6bea9c binds595
inputs. No Native binary was copied or executed during preparation. Use fresh approval-native-result; never replay old outputs.
Isolation/audit/60s controller/85s outer bounds and complete cleanup follow the
existing driver. Full TASK-026, safe positive terminal fallback and capabilities
are not claimed by preparation.
