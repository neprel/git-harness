# TASK-026 current TUI model configuration and native send path

Data-only proof, Native0. Reproduce from works/:

```sh
PATH=/opt/homebrew/bin:$PATH uv run --locked python ../probes/TASK-026/inspect_configured_send.py /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

[Inspector](inspect_configured_send.py) pins ELF SHA and checks only sparse
instructions, selected names/types and descriptor hashes. [Output](configured-send-proof.json).
No vendor function body is committed. Namespace selection is explicit: the
language-server request at0x70d3b78 has cascade_id1/items2/cascade_config5, verified
against Go runtime type language_server_go_proto.SendUserCascadeMessageRequest.
The namesake remote-proxy request uses field5 differently; it is not this API.
Language-server response at0x70d42e5 has no protobuf fields. It must not be treated
as the remote-proxy ID/status response or the old Native CLI recipient/content echo.

## Exact normal TUI dataflow

ServerBackend.SendUserMessage calls buildCascadeConfigAndAgentSpec at0x9bc9100;
the returned config is saved atsp68 and agent spec atsp78. The builder calls
ConversationModel and buildCascadeConfigInternal (0x9bc7a80/0x9bc7a9c).
ConversationModel checks the current backend per-conversation map, otherwise the
current selected override, not history model metadata (0x9bccf54/0x9bccf9c).
SetConversationModel writes/deletes that in-process map; bounded server method
inspection found no separate exported conversation-model setter RPC.

SendUserMessage saves config/spec into its submission closure at+0x20/+0x28.
The closure reloads config throughsp58 and stores it into request offset176.
Runtime type metadata binds offset176 to CascadeConfig, protobuf field5; spec
is offset184. The closure calls sendUserCascadeMessage with that request.
Normal TUI therefore applies its CURRENT selected config as part of the native
message submission. This explains why the older external send-message event,
which has only recipient/content, can miss a plan model on a freshly imported
conversation; it is not evidence that portable history needs a source model.

## HTTP registration and response meaning

Server.setUpHTTPServeMux calls generated NewLanguageServerServiceHandler at
0xa5db3c4 and registers its returned handler with net/http.ServeMux.Handle at
0xa5db44c. The factory binds the exact GetCascadeModelConfigData route literal
at0x691e42e to its generated handler closure and Connect NewUnaryHandler.
The catalog handler delegates to modelapiinterface.GetCascadeModelConfigData.
Live HTTP/1 Connect/catalog behavior still needs the separately scoped run.

Language-server SendUserCascadeMessage forwards the exact parsed request Msg to
the conversation backend (0xa56f5a4). It awaits that call, branches on its error
at0xa56f604, converts an error to a Connect error, or returns the empty success
response with nil error. A complete successful empty unary response can support
API admission for the exact request bound to the verified owned endpoint; it
contains no recipient/content echo and does not prove model completion/delivery.
Once actual SEND request transmission starts, missing/failed confirmation remains
uncertain with no retry. Read-only catalog failure before SEND is definite
non-delivery. All phases must share the existing budget and current-origin checks.

## Minimal implementation direction

Use a harness-local stdlib Connect unary read to resolve the exact CURRENT status
model.id against Native catalog model_id21 and ModelOrAlias2.model1; refuse any
missing/disabled/ambiguous/alias-only result. Attach only that current model pair
to SendUserCascadeMessage field5. Use text item1 within repeated request items2,
exact current cascade_id1, current process's CSRF in memory and the existing
verified owned loopback listener. No inference/catalog/default/old pair guess,
new process, service, common interface or live-database rewrite.

The old pair-from-history constructor option is unnecessary for this direction
and should be removed from product integration. Keep model out of portable
records and imported DB initialization; normal receiving TUI and configured send
supply the launch's current model at submission. The source proof is not Native
acceptance. Original focused implementation review and a new finite gate remain
required. The old same-model diagnostic is unbound and must not run.
