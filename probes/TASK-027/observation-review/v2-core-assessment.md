# TASK-027 real Core v2 boundary assessment

Reviewer/1 reproduces the developer's realCore counterexample on7bbc4be/9e87771:
uv run --locked pytest /absolute/probes/TASK-027/test_final_v2_cursor.py --no-cov -o addopts='' -q
returns1passed in4.10s by requiring the actual changed-lineage conflict. Native
bytes/canonical state remain unchanged. Earlier source PASS accepted decoder-only
compatibility and missed record_checkpoint's format guard; that compatibility
conclusion is now reopened. Preserve prior review history. Freshv3 r8 actual
history/directEnd proof and unrelated source components remain valid.

Common record_checkpoint requires exact validated_from and stable format_version.
A no-change v2 read returningv3 fails this guard; this is a Claude compatibility
bug, not a reason to weaken common protection. ReadHistoryRequest supplies only
native session/timeout/cursor/dry_run, not the canonical prior event projection.

## Can an ordinary v2 stream safely accept the first channel USER as v2?

[Independent two-revision ambiguity experiment](v2-format-ambiguity.json) runs
only Python, old837reader and new694reader against the same reduced synthetic
native bytes. Normalizing the new cursor's label to v2 gives identical full
record_count/byte_offset/prefixhash/lastUUID/branchhead/harness/SID fields, but
old history is assistant-only and new history is USER+assistant. This is a
hypothetical relabeling experiment, not an implemented protocol or actualr8 graph.

After a new channel suffix were published under unchanged v2 fields, the next
read could not distinguish that correctly includedUSER checkpoint from an older
checkpoint that silently omitted the sameUSER. Blindly accepting both hides the
old data gap; blindly refusing both makes the newly accepted stream fail next
sync. The native reader lacks the canonical evidence to decide. Private UUID/
branch markers, hidden stores or reverse-reading common canonical state would
introduce a new representation/coupling, not the minimum ordinary-v2 repair.
A transparent common migration needs a separately coordinated lineage decision.

Minimum within current unchanged interfaces/cursor meanings: preserve v2 output
for ordinary legacy streams with unchanged interpretation, including repeated
no-op and ordinary appended text; fresh streams remainv3. Refuse an affected old
channel prefix and first interpretation-changing selected channel suffix before
publication, retaining all Native/canonical bytes/cursor. Do not invent blanket
v2-native unsupported behavior. Off-graph/unselected metadata whose portable
interpretation does not change is not the information ambiguity described here;
keep normal graph/exclusion rules and limit any necessary conflict accordingly.
No silent omission, automatic rewrite/backfill or common guard waiver.

This is a current implementation boundary, not a new universal product requirement
or permanent ban on a future coordinated migration. Document exactly; verify
realCore v2 no-op/ordinary append/new-channel conflict and unchanged files, plus
freshv3 channel continuation. No Native replay is needed for the codec-boundary
fix; r8 source/OS graph proof is unaffected. Final task acceptance stays pending.

## Acceptance impact and manager follow-up

Within the existing unchanged NativeCursor meanings/ReadHistoryRequest and stable
common lineage guard, no safe existing discriminator was found. Preserving v2
ordinary behavior and refusing only interpretation-changing selected channels is
the minimum technically sufficient correction. It is not an automatic waiver of
the approved existing-TUI/history requirements and not a permanent product ban.
A new persisted marker/overloaded UUID/context, canonical-store reverse lookup or
common migration would be an additional representation/architecture decision, not
an already available proof. None is authorized by this assessment.

An existing logical target with a real v2 canonical checkpoint is an actual
previously supported ordinary-history path. Enabling Channels there and refusing
its new portable USER suffix is a material compatibility boundary under TASK027
history preservation/FEATURE005/008. Transparent source-native delivery alone
does not make that history path complete. The current task also says report
unsupported modes, so the scope interpretation needs manager reconciliation;
truthful docs alone must not silently convert this into fully accepted support.
Keep wholeTASK027 acceptance open until approved scope is reconciled or a properly
coordinated migration resolves it. This is reported to manager; no owner permission
question, new requirement, common guard relaxation or Native replay is made here.
Continue ordinary-v2 source repair/tests independently in the meantime.
