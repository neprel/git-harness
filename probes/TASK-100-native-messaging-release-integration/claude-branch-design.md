# Closed Channel continuation: bounded design assessment

Developer/1, 2026-12-24. Research only; product remains at1573923d. No Native
execution, transcript mutation, decoder change or new dependency.

## Finding and authority limit

The selected private capture contains the resumed Channel USER35, its completed
ASSISTANT37 (`stop_reason=end_turn`) and child system38 (`turn_duration`). The
older saved anchor23 is also a turn-duration record; marker24 precedes this
continuation. Current full and incremental decoding hold it behind that anchor.
These are content-free structural observations, not exported transcript data.

Completion, unique ancestry and positive process end establish a persisted,
completed candidate. They do not independently establish that Native selected
that candidate rather than the marker's branch. We have no verified producer
contract making `last-prompt` merely a stale hint after a Channel turn. A marker
written AFTER candidates can express selection/rewind and must not be ignored.
An older marker plus a unique later chain is a narrower possible mapping, but
its interpretation would be a newly specified reader rule, not a fact proved
by these bytes or by exit0. There is no supported product patch yet.

## Official pure-reader reference and limits

Pinned official SDK revision6194733ee06e0a032d1c34afaafe0363d23aeb1e:

- [sessions.py](https://github.com/anthropics/claude-agent-sdk-python/blob/6194733ee06e0a032d1c34afaafe0363d23aeb1e/src/claude_agent_sdk/_internal/sessions.py#L962)
  reconstructs terminal ancestry, breaks multiple-leaf ties by file position,
  and does not consume `last-prompt` records. Its visible-message filter at1279
  excludes `isMeta`, including our required Channel USER shape. Its compaction
  traversal also differs from ours.
- [test_sessions.py](https://github.com/anthropics/claude-agent-sdk-python/blob/6194733ee06e0a032d1c34afaafe0363d23aeb1e/tests/test_sessions.py#L970)
  explicitly tests latest-file-position selection across competing leaves.
- The [session-browser cookbook](https://platform.claude.com/cookbook/claude-agent-sdk-05-building-a-session-browser)
  documents `get_session_messages` as a file-only read without a running agent.

This supports investigation of parent-linked mainline reconstruction, not a
guarantee about our selected Native branch. Direct SDK adoption would lose the
Channel USER and weaken fork/compaction semantics; it also adds a dependency.
It is therefore not an approved or sufficient export alternative. No verified
official export discovered here preserves all required Channel/provenance and
strict ambiguity properties without a changed mapping. No SDK was installed.

## Minimum conditional option for a separate deliverable

If manager/owner accepts an explicit narrow interpretation, evaluate ONLY a
unique completed Channel continuation below an older selected anchor in an
exact positively ended source. This is a proposal, not a passing algorithm:

1. Keep original source SID, canonical cwd, private profile/context, captured
   generation/child birth and required native prefix. Reuse existing managed
   scope/`process_alive` proof; do not turn an absent/foreign-boot owner or
   offline endpoint into end authority. Inspect before/after a stable file read.
2. An explicit newer marker wins. No inference across a marker written after
   the candidate, rewind, competing non-sidechain path, missing/cyclic parent,
   compaction boundary or unsupported control record affecting selection.
3. Require a unique parent-linked continuation of the selected anchor with the
   recognized exact Channel USER family and completed assistant; incomplete
   tool pairs/partial records/pending turns stay deferred or conflict. Text
   equality, timestamps, file-tail order and normal exit alone never select.
4. Keep live/unknown/ownerless reads on conservative rules. Do not manufacture
   current ownership or silently change a public message/status result.
5. Preserve canonical event IDs/provenance and previously validated graph/events.
   Validate the saved physical prefix using its historical interpretation before
   admitting an appended suffix; never reclassify already consumed metadata.

The first two items are necessary but not currently a proof of Native selection.
In particular, the missing native meaning of an older marker must be resolved
by an approved mapping or a supported producer/consumer reference before code.
If it cannot be resolved, retain an explicit conflict rather than call a latest
or unique leaf authoritative. An optional reader that shows candidate content
would not satisfy the required checkpoint guarantee.

## Existing API and compatibility boundary

`ReadHistoryRequest` carries NativeSession, cursor and read/empty options, not a
closed-export attestation. Managed Claude can validate its existing scope and
captured child; generic ownerless retained locators deliberately lack that
authority. No new public schema or proof registry is justified. Whether an
adapter-private read mode is sufficient needs owning lifecycle controls; a
boolean copied from the fixture would be invalid product authority.

Graph-v3 cursors hold a physical hash/count, selected head and last record.
Our actual baseline30/current35 stop before USER35, so a proposed appended pair
could preserve their published prefix. That does not prove every old cursor
can adopt a changed selector. Graph-v2 intentionally omits Channel metadata and
must retain its existing conflict, not be relabeled/backfilled. Common Writer
rejects changed cursor formats and equal-count cursor replacement. Therefore a
new format is NOT a free migration: either prove unchanged interpretation of
every accepted old prefix and preserve lineage, or specify a precise refusal
and explicit migration decision. Never reset the cursor or rewrite history.

Also test a later live resume of a source previously checkpointed with closed
interpretation: a conservative live read must not rewind the saved branch or
pretend its checkpoint did not happen. This is coupled codec/lifecycle work.

## Controls and prospective verification

[claude_branch_boundaries.py](claude_branch_boundaries.py) is an independent
synthetic CURRENT-behavior control. It checks completed/pending/incomplete
descendants, competing fork, newer old-anchor marker, explicit new selection,
rewind, wrong SID, changed physical prefix, v2 refusal and repeat no-op. It
demonstrates that two labels for identical bytes add no authority; it does not
model an observed Native rewind. Counterfactual markers exist in memory only.
Result PASS; Ruff check/format PASS. Existing Claude history + Channel history
89 tests PASS/0.42s, including selected/inactive graph, pending-prefix and legacy
continuity controls. No new selector is tested or claimed correct.

Before implementation acceptance, add causal controls for exact ended versus
live/unknown/ownerless/foreign-boot source, replacement generation/process,
changed profile/context, wrong SID; pending/incomplete/tool/error turns; newer
marker/explicit rewind/forks/sidechains; compaction/logical-parent changes;
saved-prefix edits and historical cursor modes; repeat sync/no duplicate losses;
post-close then live-resume continuity; preview/no-write and checkpoint recovery.
These are PROSPECTIVE, not proof supplied by the read-only decoder controls.

## Scope recommendation and handoff

Propose manager-created TASK101 for the separately verifiable Claude closed
Channel graph mapping/authority/legacy compatibility, including contract
resolution and owning controls. Do not begin or estimate implementation until
manager scopes it and resolves the mapping limit with R1. Existing100 retains
its initial5/revised agreed8 and completed AG accounting history; remaining100
integrates the accepted fix and performs existing bothOS/portable/packages/
privacy/final release gates. No elapsed-work or accepted097–099 re-estimation.
This is not permission to defer mandatory Channel durability or add a fallback.

Mind: recalled native-oracle-contract/native-result-retention via semtools;
the useful lesson is the distinction between observable completed content and
selection authority. This bounded finding is captured here; no general Native
format guarantee or reusable repair is established.
