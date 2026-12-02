# Public writer source checkpoint review: Linux contract correction required

Reviewer: reviewer/1. Exact product
`cc8e2fcfc61fe642afedd93481d7d0c73d4f1aac`.
Result: source checkpoint needs the Linux contract correction below before
acceptance/native oracle. No product behavior defect identified in the reviewed
writer orchestration. TASK013 remains assigned work/incomplete.

## R1: Linux interface expectations were not updated

The adapter adds WRITE_HISTORY to Linux capabilities and delegates write_history
to the new writer. tests/integration/test_interfaces.py still expects exactly
PROBE/CONFIGURE/SEND/LAUNCH/READ_HISTORY on Linux (no WRITE_HISTORY). Its later
method loop still treats Linux write_history as unimplemented and requires
Unsupported.reason to contain 'not implemented'. New writer empty/unrepresentable
input instead returns the defined 'cannot represent this portable projection'
result. Thus the unchanged Linux interface test fails even though macOS passes.

Independently reproduced exact test function's Linux branch using the actual
adapter class recomputed under Linux platform selection, restoring host platform
before executing it. It fails at capability equality; actual set includes
write_history. This isolates class/test platform selection without native
resources or pretending to run an actual Linux suite. Minimal correction is to
update both the capability expectation and the unsupported-method branch for the
now-implemented capability, retaining meaningful dedicated writer tests. Verify
the relevant contract under actual Linux before qualifying that platform.

146 independent macOS Python3.13 focused writer/materialization/API/origin/
interface checks pass in2.07s at isolated exact archive. They exercise modeled
real HTTP import/readback/onePOST/loss receipt/no-op reuse/prefix conflict6/
known candidate recovery/no-write and unknown write outcomes. The normal
macOS platform branch does not catch R1. No native compatibility inferred.

## Source orchestration and proposed native plan

Writer reuses existing serializer, fresh native SID and one official API import;
selects a verified already-running requested service profile, never ensure/start;
checks origin/backend/deadline after readback and attaches existing prefix/
projection context. Conversion/no-profile before write has a defined Unsupported
result so common intent can retire; ambiguous write/readback stays uncertain and
is not retried/deleted/fallback. No new dependency/setting/common interface.
Existing native codec/API tests support source composition; native default-model
and receiving-client behavior still need the proposed actual oracle.

Plan reviewed: real public sync/registered adapter writer with a synthetic source
is a qualified public writer-path proof; a controlled post-writer readback error
can exercise persisted-candidate recovery in a fresh process without replacing
the writer. Observe actual import attempts, no extra session, identical context,
canonical/source/proof preservation. Unmodified serializer default model metadata
must be consumed by the real receiver; do not inject fixture model args into the
product writer to conceal failure. Native response-context/new-turn/prefix and
loss counters remain necessary.

Separate receiving target is acceptable to avoid falsely claiming a Core
migration from an unsupported synthetic predecessor. Keep its concrete receiving
registration FILE/launch cwd consistent with the imported session's native
location (for example a different empty file in that same cwd), and verify actual
SID/process/origin/proof. A separate target is not permission to relocate native
history, weaken predecessor/selected-proof checks, or count a Core cross-route as
passed. Native --session success alone is insufficient because missing history
can be created; show prior content loaded and subsequent explicit turn reaches
mock provider with that content. Actual fixture source remains synthetic, even
with a real public destination writer and receiving native TUI.

No blanket missing-history inference or absent-backend startup; macOS/fullTask013/
018/native cross-routes remain open. Source/plan review is not native acceptance.
No product/spec edits or new native campaign. All reviewer checks ended/nativeclear;
owner AGENTS.md/LICENSE and peer work preserved.
