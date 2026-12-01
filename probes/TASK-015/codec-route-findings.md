# Twenty synthetic Core/codec routes and representation accounting

Current scope: owner refinementc15c8a65; twenty synthetic combinations plus reuse
of accepted per-adapter Native proofs and one five-switch actual Core Native
cycle. The old twenty-Native-pair proposal is historical only. No Native/model
execution occurs in this component.

## Verified component

works/tests/integration/test_cross_harness_routes.py parametrizes the twenty
ordered pairs of five actual registry adapter types. Each uses actual owning
write_history/read_history and common synchronize/HistoryStore. A generic seed
is setup only: Core first materializes the source with its real writer, then
reads that actual source and routes to the destination through Core. It is not
an alpha/beta substitute for either tested adapter. The source descriptor omits
ownerless history_context as required; Core restores its genuine earlier import
mapping's captured context. A real private Python child supplies the seed's
verified local owner and ends before source registration. Lifecycle enrollment
and inactivity/API boundaries are modeled; this is explicitly not Native proof.

Reuse the existing Antigravity initialized-profile fixture, Codex configuration
provider fake and accepted OpenCode API recipe. OpenCode import stores native
payload bytes; subsequent export independently parses those stored bytes through
the actual codec. Other native history is stored/read through owning file/SQLite
implementations. No production service, new framework or dependency is added.

Each route includes repeated identical Unicode/newline messages, user image,
linked completed tool call/result with image, compatible summary and final turn.
Independent semantic expectations verify exact order, roles, text/arguments/image
bytes, call/result linkage, known Claude block splitting and Codex tool-image
omission. Canonical event IDs/provenance/prefix remain exact and distinct. Source
bytes/payloads are preserved; repeated sync must reuse the same candidate without
another API import. Tests assert the demonstrated relevant explicit loss counts.
20 text-only cases passed1.37s before rich extension. Current rich20 plus owning
Claude/OpenCode regressions pass188checks2.07s (codec-route-owning.log); lint/format
of all five changed Python files pass. Whole-task coverage is not claimed: the
repeated cycle, nested cleanup composition and Native cycle remain to implement.

## Concrete defects and minimal owning corrections

1. Claude native USER text/image blocks decode as separate portable events. One
   mixed input event became two events while serialize reported losses(). Core's
   unchanged lossless readback check correctly refused. Writer now reports
   claude.split_message_blocks for each extra event boundary. New storage tests
   cover text+one/two images and image-only multi-image cases, checking exact
   ordered contents, roles, distinct event IDs, projection and precise counts.
   Core route semantic expectations independently allow only that known split.
2. OpenCode input ISO timestamp00Z or00+00:00 becomes00.000Z even without lost
   precision; prior writer declared no transformation. Report
   opencode.timestamp_format_normalized per changed supplied representation.
   Tests verify equal instants and unchanged message content/role, with exact
   counts for normalized and already canonical formats.
3. OpenCode export qualifies tool IDs by native session/message/block even when
   the physical ID is preserved. Its reader already reports this transformation;
   the writer now reports opencode.qualified_tool_identity for both linked events.
   A standalone pair with an unchanged physical ID verifies changed portable ID,
   preserved linkage/order/name/arguments/result and exact count2.

These corrections change loss metadata only. Native payload/reader/runtime and
common guards remain unchanged. A nonzero counter alone is not accepted semantic
proof; independent decoded assertions above are mandatory. No blanket per-adapter
Native replay follows from accounting-only changes.

Reproduce from works/ with uv run --locked pytest --no-cov:
tests/integration/test_cross_harness_routes.py tests/unit/test_claude_history.py
tests/unit/test_claude_storage.py tests/unit/test_opencode_history.py
tests/unit/test_opencode_write.py. No client binary, paid provider or tmux needed.

## Independent component review — reviewer/1, 2026-12-01

ACCEPT qualified component at067f0e780be9bb50f045b800cc6deb6c4e4274db.
Exact isolated snapshot /tmp/task015-review-067f0e78/works: independently188owning
checks PASS2.98s and165common history/synchronization/recovery/codec/store/preview/
rotation checks PASS3.16s. Ruff check and format pass for all five changed Python
files. Reproduction uses the owning command above and, from works/,
`uv run --locked pytest --no-cov tests/integration/test_synchronization.py
tests/integration/test_history_recovery.py tests/unit/test_history_codec.py
tests/unit/test_history_store.py tests/unit/test_history_preview.py
tests/unit/test_history_rotation.py`. See [owning log](review-codec-route-owning.log)
and [common log](review-codec-route-common.log). Native/model executions: 0.

All twenty distinct registry source/destination combinations exercise owning
materialization/readers and actual Core/HistoryStore projection/reuse. The generic
seed is setup only; real source readback and real destination readback are checked
independently against expected rich contents, roles, tool linkage and documented
image/block projection. Existing canonical event IDs/provenance/prefix and source
bytes/payloads remain unchanged on destination materialization and repeated sync.
Modeled inactivity, platform enrollment and OpenCode API do not prove native
receiving context or lifecycle. The test does not claim a new native appended
suffix, full-cycle composition, fault matrix or nested workflow.

Three minimal accounting changes correspond to actual decoder representations:
Claude extra message block boundaries, OpenCode timestamp lexical normalization
and qualified native tool IDs. Explicit semantic regressions check the preserved
content/linkage and exact counts. Product delta adds counters only; native payload
construction/readers/runtime and common import guards are unchanged. This avoids
misclassifying transformed round trips as lossless; it does not treat a nonzero
counter alone as proof of correctness. No blocking component defect found.

The current plan and task checkpoint now accurately reflect approved refinement;
stale pending twenty-native baseline text has been removed from current planning
while Git retains that history. Whole TASK-015 remains OPEN for repeated portable
cycle/nested cleanup and approved real native cycle/remaining acceptance evidence.
No native replay, hosted/release acceptance or broader product change is inferred.
