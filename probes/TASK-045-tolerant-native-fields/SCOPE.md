# TASK-045 native-field implementation scope

Owner-approved amendment200f9b8b, confirmed2026-12-09; build on closedTASK044
product70b6c1df. No new protocol, transport, dependency, configuration option,
history migration or compatibility registry. Known-field sets below only select
adapter-local diagnostics; they never impose whole Native schema equality.

| Adapter / actual boundary | Optional/additional behavior | Operation-critical data retained |
|---|---|---|
| Codex rollout envelopes/root/payload and existing RPC initialize/thread | Added structural fields warn; absent event timestamp is omitted; native default history_mode remains supported and warns; release/path observations may be absent. Missing duplicate sessionId uses the same RPC row's already verified exact id. | SID/cwd/root identity, physical prefix/ordinals, required content/tool links, actual OS peer/home, parent/root/direct-input/ephemeral/activity checks and receipt echo remain. Conflicting duplicate IDs still reject. |
| Claude selected graph records/messages/blocks and lifecycle hook | Added structural fields warn without parsing user tool arguments. Existing absent timestamp becomes an explicitly warned omitted observation. Lifecycle extra fields warn without callback authority. | Session/cwd/UUID/selected parent graph, role/content/tool linkage, branch/prefix, native original callback/end pairing and owner checks remain. |
| OpenCode API envelope/info/queue and history bundle/info/message/time | Extra envelope/structural fields warn; absent observational version, history projectID or timestamps do not veto usable reads; event timestamps are omitted. Queue receipt time may be absent because exact native receipt/session/input identity already proves admission. | Actual peer PID, exact requested SID/cwd/location, required messages/content/tool links and settled completion/prefix remain. Missing admission identity cannot report acceptance; uncertainty/no retry/fallback remains. |
| Pi native package and selected v3 header/entries/messages | Missing application release warns and returns unknown. Extra structural fields warn. Missing entry/header/message timestamp is omitted, never replaced with a guessed time. | Actual package entry/process/home/extension, v3 internal codec version, selected lineage/leaf, parent IDs, required role/content/tool links/completion and raw physical prefix remain. |
| Antigravity coherent SQLite/wire history and native status callback | Read known columns by name, not SELECT* positions/schema equality; extra tables/columns/wire fields warn. Absent optional metadata columns/tables warn and omit metadata. Status release/model/activity omissions warn; unknown observations are not invented. | Required trajectory/session/step identities, payload/status/encoding/link flags, blob/value validation, known-row sealed prefix and callback origin remain. Missing model still cannot authorize send; missing required tables/columns errors. |

Antigravity's fixed known-column projection supplies NULL only for absent metadata
that the reader already treats as an omitted observation. Populated old metadata
cannot disappear behind a sealed cursor: the known-row prefix differs and is
rejected. Added protobuf fields in step_payload remain physical prefix bytes;
inserting them into an already sealed record still rejects, while initial useful
reading tolerates them with a field-number warning. No native file is rewritten.

Warnings and explicit missing receipt-field errors use existing stderr console
output. They name adapter/operation/field, never its value; JSON/protocol stdout
remains usable. Git Harness-owned receipts, indexes, challenge/enrollment protocols,
native callback authority and internal codec versions retain their validation.
Native user/tool argument objects are not traversed or classified as schema fields.
Existing supported portable-loss accounting remains; this change does not make
unknown required content parseable or authorize silently dropping known content.

Meaningful verification uses existing Native-shaped fixtures and actual decoder
calls, public sync CLI integration, real private mock API transport, callback and
ownership tests. Five public sync failures prove error6/empty JSON stdout,
unchanged registration/native files and no worker stop for actual required-data
decoder failures. Receipt negatives preserve uncertain/no retry after possible
admission. Source/tests/docs are the only product changes; no Native client or
paid inference has been run for TASK045. Fresh native checks are left to the
existing manager-coordinated CI selections after exact independent review.

Early focused/source snapshots and their failures are preserved. One portable
snapshot5240P/90.97% preceded a concrete five-case nested-warning gap; tests
demonstrated5F then5P after diagnostic-only adapter-local corrections. It is
historical, not substituted for final changed-source regression. The final
source/patch/results are separately recorded in this directory.
