# TASK-026 current-launch model provisioning boundary

Owner clarification008413e2 takes precedence over the same-model diagnostic.
Review070edb4b accepts only the private pair utilities, not final Native preflight
or current-launch model provisioning. No Native execution/binding exists.

## Existing model exclusion and four other adapters

PortableEvent and canonical JSONL contain no model selection/configuration.
Antigravity ReceiverModel stays harness-private; model_id is only in the existing
Native owner view. Opaque captured context contains original process/profile/
view/generation locators, not a model field. No source model is recovered from
portable records. The tested mismatch refusal prevents copying an old receiver
pair over a changed status ID, but does not resolve the newly selected enum.

Bounded source inspection finds no material source-selection-copy conflict in
other adapters: Codex storage resolves the destination provider through Native
configuration; its fresh session metadata does not restore a source model.
Claude/Pi/OpenCode serializers use destination-format historical message metadata
with unknown/default placeholders; writers do not recover source selection from
portable events. Pi does not emit a model_change selection event on import.
Their actual changed-launch behavior is not newly verified by this inspection.
No unrelated rewrite or new acceptance claim.

## Concrete gap and source-supported current-launch candidate

The current same-model test5d934c81/53270749 reads a previous receiver snapshot
and then requires the next launch to use that same ID. It can verify a limited
native format, not satisfy the changed-model/virgin-receiver requirement. That
gate is not ready for Native binding under the clarified requirement.

Pinned Native has a read-only language-server method:

`/exa.language_server_pb.LanguageServerService/GetCascadeModelConfigData`

Its method descriptor takes an empty GetCascadeModelConfigDataRequest and returns
codeium_common_pb.CascadeModelConfigData. Unlike GetCascadeModelConfigs (which
returns empty), this handler delegates to the actual model API. The response's
client_model_configs field1 contains ClientModelConfig entries; entry field21 is
model_id, field2 is ModelOrAlias, whose model field1 is the native enum. This is a
source-supported way to match the CURRENT verified Native status model.id and
resolve its enum without deriving placeholder names or using prior history.
Alias-only, duplicate, disabled, missing or failed matches must not fall back.

The binary contains generated Connect handlers for the exact method and existing
CSRF/unary support. A narrowly scoped stdlib HTTP unary read at the already
verified owned loopback listener is a candidate. Use the current process's CSRF
value only in memory, exact request path, bounded protobuf response, caller budget,
identity/status checks before and after, no proxy, no redirect, no retries and no
stored catalog/auth/account output. Return only matching enum/current model ID.
HTTP/1 Connect transport registration and actual catalog/model-ID availability
still require source verification and a separately reviewed Native case; no
network call or implementation is claimed here.

This requires an actual current receiving launch, not a manufactured model turn.
An empty-ID TUI can supply status model.id even though Core capture currently
waits for its first natural conversation ID. Reusing that exact launch's original
PID/birth/cwd/HOME/owned listener for a read-only model query must not create Core
or writer authority. Ordinary write-before-launch ordering remains an integration
gap: WriteHistoryRequest has launch_directory/environment/events/projection, no
live receiving session. Do not silently create a temporary TUI/backend, infer
ownership from a profile file, change a public interface, or run calibration to
bridge it. Report this boundary before choosing a runtime workaround.

Native executions0; no current scope. Root owner files and all previous cases
unchanged. Public writer/TASK-026 remain open.
