# TASK-008 portable storage mapping, version 1

Defined by developer/1 before product implementation, 2026-11-27. This concretizes
approved FEATURE-005 and the reviewed TASK-001 mapping; no public CLI/default or
native-format change. Reference revision fefb719088dc0157b16f071065daa30434a0b980;
reference.json records verified hashes. Keep the upstream MIT notice and per-file
provenance for adapted neutral model, JSONL/hash and private durable publication
patterns. Native format helpers/readers/writers stay in their harness packages.

## Records and identity

UTF-8, LF, one complete JSON object per event. Deterministic encoding uses sorted
keys, compact separators, ensure_ascii=False and allow_nan=False. Reject duplicate
keys, invalid Unicode/types, non-finite numbers, unknown fields/versions and
incomplete lines. Do not persist raw native blocks or reasoning/runtime/auth data.

Each event has version=1, event_id, provenance, kind, content, optional role and
optional timestamp. Provenance fields are harness, exact session_id, zero-based
original native record_index, optional source_id and optional block_index. Assign
positions before native filtering. Stored canonical identity is a domain-separated
SHA-256 of version, harness/session, native source_id when available (otherwise
record_index), and block_index. Never deduplicate by text/timestamp/dataclass
comparison. An independent digest of kind/role/timestamp/content detects a stable
identity changing payload. Reusing a native identity for a new record is a conflict;
identical text with a different source identity/position is a distinct event.

Content allowlists match existing typed model values:

- message: text and images; role user or assistant.
- tool_call: call_id, name, JSON-object arguments; role assistant or absent.
- tool_result: call_id, text, images, boolean is_error; role tool or absent.
- compaction: summary; role assistant or absent.

Image objects contain mime_type and data_base64. Adopt the reviewed neutral
PNG/JPEG/GIF/WebP allowlist and strict base64 validation, without native envelope
parsing. Tool links are qualified by source harness/session and call ID, must
appear in order and be complete; the caller/adapter must not advance its cursor
past unresolved tool state. Optional timestamps must be valid timezone-aware
RFC3339-like strings; they never control identity, direction or publication date.
The owning adapters count unsupported/omitted content without embedding it.

## Index and checkpoints

history/ is beside the canonical registration file. index.json version=1 is the
explicit opt-in marker; reading/checking does not enable history. Index fields:
canonical revision, publication generation, ordered segment metadata, active source
identity, per-exact-session cursor/import mapping, total event count, content-free
loss counters and stable identity/payload digests. Session keys hash the exact
harness/session tuple to avoid delimiter ambiguity. Each entry also stores that
identity and validates its key.

Canonical revision increments for a canonical event extension; generation
increments for each published index mutation. Cursor/projection metadata-only
updates do not manufacture a new canonical event revision. Empty identical
checkpoints are no-ops. Loss counters for a checkpoint are incremental after its
validated prior native cursor; projection losses are stored separately. Reasons
are fixed content-free codes, counts are nonnegative integers.

A native cursor binds harness/session, format_version, consumed record_count,
prefix_sha256 and optional byte_offset/last_record_id/branch_head. The adapter must
validate the exact saved prefix/lineage before returning a suffix. The shared
checkpoint receives the exact validated prior cursor and rejects stale or unrelated
checkpoints, rewind, format changes and inconsistent equal-count cursors. It never
opens native files or guesses continuity from timestamps/counts/text. Branch ancestry
on append is an adapter responsibility under the existing Harness read contract.

A verified native materialization records its exact native cursor plus the
ProjectionBoundary (canonical_revision, event_count, last_event_id), covering all
canonical events including native omissions. Re-exported native records before
that consumed boundary are imported prefix, never new history. A different source
may extend history only from a projection covering the current canonical tip;
independent extensions from an older boundary conflict. Failed/unverified imports
do not update destination mapping or current harness.

## Rotation, locking and publication

Default max segment size is Environment.history_max_size (256K=262144), frozen at
store startup. Date is the UTC publication clock, independent of event timestamps.
Names YYYY-MM-DD.NNN.jsonl start at 001; pad at least three digits and compare the
sequence numerically. Index order is authoritative. Rotate before exceeding the
byte limit or on a new UTC date. Never split an event; one oversized record gets
its own larger segment. A backward UTC publication date conflicts before mutation.
No truncation, compression, pruning, deletion, auto-commit or inference.

One canonical history-path OS lock serializes all writers, including registration
file aliases/layouts sharing that history directory. A writer context can span
adapter read/write orchestration; it does not recursively enter another command.
New history/runtime files are private. Transaction staging/journals live in the
ignored private runtime directory beside index.json; native transcripts are never
staging targets. Closed segment bytes are immutable. Logical appends to the active
segment preserve its exact existing prefix and publish an fsynced staged extension.

Before publishing data, persist a journal with old index digest, new index, exact
old/new file sizes/digests and safe staged filenames. Fsync staged data and directory
entries. Publish data before index, then fsync the index publication. Recovery can
finish only when the old/new index and every affected file match the journal's
exact validated boundaries. Unknown edits, incomplete records, uncommitted tails
without a valid journal or unrelated files conflict; never truncate or overwrite
unknown content. Cleanup removes only private staging artifacts.

Before native materialization, record a content-free import intent bound to the
canonical tip. Complete it only after a verified adapter result and durable index
mapping. An interrupted unresolved import stays a conflict requiring verified
adapter recovery or definite-failure resolution; do not infer a native result or
repeat a possibly completed import. Canonical source/history remains intact.

## Verification plan

Use strict codec round trips and corruption cases; source identity/payload conflict,
repeated text, exact cursor/session/lineage bounds, imported-prefix/omission mapping,
ordered tool links, images/compaction, 256K default/override/invalid environment,
UTC date/size/large-event rotation and rollback. Inject failures at journal/data/
index publication and native-intent completion; recover exact verified state or
report conflict with all prior/source data intact. Test concurrent writers through
a single history lock, read-only status, disabled opt-in and deterministic bytes.
Native conversions/resume/all-route gates stay in later tasks/TASK-018.
