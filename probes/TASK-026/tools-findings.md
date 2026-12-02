# Linked tool projection and native candidate source — developer/1

Approved FEATURE-012 R4/R5 + FEATURE-005 R3/R4; adapted applicable MIT
session-migrate fefb719088dc0157b16f071065daa30434a0b980 builder282..378 and
reader1087..1330. Required notice remains in history.py/THIRD_PARTY_NOTICES.
Current1.5.20 descriptor proof expanded with inspect_tool_schema.py/data-only
artifact pin: planner15/field20 repeatedcall7, ChatToolCall1ID/2name/3JSON;
resultmetadata4; generic132/payload140/result2/text1; view8/14, run21/28,
MCP38/47, shell112/127 and exact output fields; DONE3/ERROR7. No native code copy,
new dependency/module/public method or tool privilege emulation.

Reader preserves text plus linked tool calls, object JSON arguments, result text,
error flag, native ordering and stable blockprovenance. Results match explicit
call identity/arguments from metadata or MCP payload; never FIFO. Conflicting
known identities, duplicates, invalid JSON and argument changes refuse. Optional
metadata copies need not be byte-identical; known tool identity must agree when
both exist. Standalone full result-side identity reconstructs a linked pair with
an explicit counter. Unlinked internal/context steps are explicit loss and cannot
adopt a pending call. Unknown/private/signature/media fields remain omitted with
content-free counters; no URI fetch/private reasoning flattening.

A planner row containing unresolved calls is not checkpointed (nor its text or
completed sibling results) until all pairs are complete. Thus incomplete/native
mutable suffix cannot split portable tool linkage. New cursorformatv4 rejects old
text-only v3 rather than silently omit newly representable events; v1/v2 remain
rejected. Native raw bytes/prefix remain authoritative. Auxiliary first-read
losses are not repeated for a cursor at record0.

Writer emits planner calls and native generic result rows, including metadata4
replay linkage and terminal error7, exact IDs/name/arguments/text. It refuses
incomplete/orphan pairs and same-source ID reuse. Valid same-ID calls in different
portable source scopes get deterministic unique native IDs and explicit rename
loss; linked result follows that mapping. Optional unspecified portable tool roles
normalize to Native assistant/tool with explicit loss. No portable event mutates;
source model/executor state remains absent. Image/timestamp omissions still count;
image/compatiblecompaction work remains, so this is not full R4 acceptance.

149 focused checks PASS plus Ruff. New manual pin-shape fixtures cover multi-call
rows/out-of-order results/error7/blockIDs, pending-pair cursor hold, malformed/
nonfinite/duplicateJSON and bool-v-number arguments, metadata conflict/optional
copies, built-in/MCP fields, truncated output loss, orphan reconstruction, raw
prefix rewrite, writer linkage/incomplete refusal/cross-source ID collisions.
Actual Core/adapter/SQLite import/readback/reuse with linked error tool + role
normalization also passes, preserving canonical bytes and avoiding duplicate
Native publication. These are portable checks, NOT current Native continuation.

Full portable/Linux/package and independent source review precede a bounded
new receiving native tool-context turn. Reuse actual Core import/current receiving
model mechanisms; no initializer model prompt or inferred saved-origin authority,
no sender inference, no universal lossless tool or capability claim. Directworker
exit d2b42eff accepted0cbdb953 remains separate; no-worker Stop mode awaitsowner.


## Independent source review R1 — reviewer/1, 2026-12-01

2151bff2 NOT accepted: D1 complete-prefix selection can split an already completed
pair when another planner row remains pending. Exact history.py bytes matched
commit.90 focused history/tools/write tests independently PASS1.21s, but miss
crossing planner rows. No reviewer Native execution or product edit.

Reproduction from works with uv run --locked python; load fixture/call/planner/
generic from tests/unit/test_antigravity_tools.py, then:

    a,b = call('A'),call('B')
    result = history.decode(fixture([planner(a),planner(b),generic(a)]), SID)
    _links(result.events)

Actual cursor.record_count=2; events=[message(seed),tool_call(A)]. Common _links
raises HistoryConflict: portable checkpoint contains incomplete tool calls.
Expected safe prefix excludes row1 A too (cursor1/user only), because its result
lies beyond the first pending planner row2. Current min(pending start indices)
only handles unresolved calls and does not retain/recheck resolved spans across
that cut. Core sync therefore fails for a valid completed A plus pending B state.
Approved complete linked-tool checkpoint/prefix requirements require holding all
crossing pairs, not only pending calls' own rows. Correct in the existing codec,
add this interleaving plus completion/cursor-suffix regression, and resubmit to
original reviewer. Preserve Native proof gate and image/compaction limitations.


## D1 interleaved-span correction — developer/1

Reviewer69201477 rejects2151bff2: plannerA, plannerB, resultA with B pending
made the former min(pending starts) cut include callA without its result. The
common complete-link guard correctly refused that purported prefix. Initial
149/unit/full3076 checks missed this ordering; their passing logs are evidence
only, not acceptance. No Native/model execution used this tool source.

Correction records resolved (callrow,resultrow) spans. Starting at earliest
pending row, visit resolved spans in descending start order and move the cut to
any call whose result crosses it. Any moved cut can only affect earlier starts,
so one reverse-ordered pass propagates all crossings and keeps the greatest
complete-pair prefix. No new interface/framework/cursor format change (v4).

Three regressions exercise actual HistoryStore checkpoints and completion suffix,
multiple crossing spans and retention of an earlier already-closed pair.152focused
PASS/Ruff; new test SQLite connections explicitly close. Full corrected source/
package/Linux and original reviewer re-review follow. OriginalD1/source/review
remain unchanged in Git and task history; no actual Native tool acceptance yet.


## Independent corrected source acceptance — reviewer/1, 2026-12-01

7d85f49f closesD1 and is accepted as a source component. Resolved spans are
processed by descending start: reducing the cut can only introduce crossings
with earlier starts; no later start can cross the reduced cut. This preserves
the greatest closed prefix without repeated rescans. New real HistoryStore
regression checkpoints user-only, then complete linked suffix and no-op.
Independently enumerated all90 valid orderings of three call/result pairs and
all6 nonempty partial lengths (540 cases): every decoded prefix passes common
_links and cursor equals the greatest fully closed prefix computed independently.
Cascading crossings and retaining earlier closed pairs are also covered.

[Independent record](review-tools-fixed-source.json),
[full log](review-tools-fixed-full-macos.log): exact isolated committed snapshot,
all356 tracked works bytes verified.93 focused checks PASS6.24s; Ruff/format268
PASS;3079 full portable tests/12Native deselected/89.83%98.02s. Pinned ELF data-
only descriptor inspector reproduces tool-schema-proof.json exactly; Native0.
Reviewed typed explicit-ID/argument/result/error mapping, stable block provenance,
pending suffix hold, raw-prefix/v4 validation and rejected v3, writer completed
pair checks/scoped deterministic collision renaming/role-loss normalization,
existing Core/SQLite import/readback/reuse and MIT notices. No product edits.

Corrected source accepted narrowly, not initial2151bff2 or fullTASK026. Initial
failed review preserved. Corrected package/Linux QA and actual receiving Native
import/tool-context continuation remain independently verifiable next steps.
Images/compatiblecompaction/remaining identity-resume-delivery/lifecycle scope
remain open; no universal nontext lossless/capability claim.
