# Current-model native send schema checkpoint — reviewer/1

Source-only read of exact pinned ELF under manager's native TUI send-config
investigation. No Native network/help/version execution or new native scope.
Exact TUI currentselection->ConversationModel->config request5 dataflow, handler
registration and success ordering proof is awaited from developer.

Independent descriptor facts using existing incoming-schema reader:

- There are TWO SendUserCascadeMessageRequest/Response namesakes. At0x70d3b78
  SHA74ec1d1de5b07496f98f6109d44912d2a558db1ff578d049a7a1c04b3aa736d9,
  language-server request has cascade_id1/string, items2/TextOrScopeItem and
  cascade_config5/CascadeConfig. Response0x70d42e5 SHA
  b270fdb567389d98c55063bd1840a46ca744cec545ca0653de10bf9108cfd7d2 isEMPTY.
- Other namesake0x7057182 uses message_text2/items4/delivery_strategy5 and
  config_overrides7; it is not interchangeable. Its response has ID/status.
- Method at0x70f6314 SHA
  ca1523448fb4debb21348ce8f406b5c6275b86841188ef918b5a7cc63b91c0d0
  explicitly names.exa.language_server_pb.SendUserCascadeMessageRequest/Response.
  Other method0x706eb15 names.google.gca.aicode.v1main request/response.

Reproduce from works/ with existing inspect_incoming_schema.descriptors and
wire.fields/one, select ALL name matches and scope by fully qualified service
method input/output (method name1/input2/output3), not unique unqualified name.
Only selected typed metadata was read; no full vendor function body committed.

Language-server empty successful response cannot use the old external-client
recipient/content echo predicate. Native handler admission/call/return semantics
and exact owned listener/auth/route/content-type need verification before a new
response translator accepts it. Catalog/config read failure before sending is
definite non-admission; once an actual send can start, missing confirmation
remains uncertain/no retry. One shared caller budget covers lookup/selection
checks and actual request; no extra retry/budget from replacing transport.

This is an adapter-local existing native request candidate under approved scope,
not a common/public model field/interface or new dependency/service. Use CURRENT
receiving launch/model only, no historical pair/hardcode/inference/liveDB write.
Await exact call-path proof/implementation/source QA and finite binding before
Native; no preflight PASS from descriptor presence alone. FullTASK026/open
writer/current-launch gaps remain; reviewerNative0.
