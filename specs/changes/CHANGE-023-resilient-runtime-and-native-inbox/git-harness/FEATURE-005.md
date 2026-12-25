# History synchronization

## R1 - Source and policy

Use xhluca/session-migrate as the source reference for neutral events, readers, writers, validation, loss accounting and test approach. Pin the reviewed upstream revision. Preserve its MIT copyright and license in copied or adapted substantial code; identify provenance and modifications. Do not copy proprietary harness code. No LLM inference or background Keeper. Common history MUST be enabled automatically by normal managed `run`, including an existing configured target without history/index.json. Explicit `sync` also enables it. Configuration, check, run --print and sync --dry-run do not enable or write history. Direct-native callbacks retain their enabled-target rule; they do not enable storage merely because a native hook fires. Follow R5 for five-second managed-parent checkpoints, startup catch-up and final sync; add no detached Keeper/service, CLI option or environment variable. Native transcripts remain untouched. Document that a resumed cloud harness can submit historical content to its provider; retain existing structured transfer warnings and available diagnostics under the quiet-warning policy in FEATURE-003 R6. No automatic redaction promise.

Adapt code, ideas and verified approaches into Git Harness. Do not require,
import or invoke session-migrate at runtime. Native CLI import/export remains
inside each owning adapter.

## R2 - Storage

Use history/ beside the configured registration file. UTF-8 JSONL, LF, deterministic JSON serialization, one complete event per line. Use daily UTC rotation and maximum segment size 256 KiB by default. Environment `GIT_HARNESS_HISTORY_MAX_SIZE` default `256K`; K/M mean powers of 1024, positive integer bytes also accepted. Use filenames YYYY-MM-DD.NNN.jsonl, ordered lexically by date and numeric sequence (pad to at least 3 digits; sort sequence numerically). Date is UTC publication date, not untrusted event timestamp. Rotate before appending an event that exceeds limit or when date changes. Never split event; an oversized event can occupy a larger file. No compression, pruning or automatic deletion. Retain all portable records. Append only; closed segments immutable. Handle clock rollback without reordering history (use index ordering or reject unsafe rotation). Git friendly, no automatic commit. Smaller segments do not limit total Git size or model context.

Shared history MUST be sufficient to continue the conversation after a Git
commit/push/pull between computers and harnesses. Keep event content, event IDs,
order, source provenance, projection boundaries and loss accounting portable.
Newly written shared metadata MUST NOT contain absolute native home, project,
session-file or database paths, local sockets, PIDs, boot identity, native profile
configuration or model selection. Prefer omitting redundant location hints; any
necessary project location hint MUST be relative to a verified project anchor.
Do not rewrite paths inside user/tool conversation content or old Git commits.
Persistent history remains trackable through explicit inclusion despite the default generated ignore rules (FEATURE-006 R1); no automatic Git operation, untracking or deletion is introduced.

## R3 - Portable event model

Model selection and model configuration are not part of portable history.
Transfer conversation content needed to continue the context. The user selects
the receiving harness's model at launch, independently of the source harness
or previous model. Import must not restore or override that selection. Any
model fields required by a native receiving format are adapter-local runtime
initialization from that receiving launch, not portable events or source
configuration carried between harnesses.

Adopt the upstream validated event model where practical; define and document a versioned serialization mapping before implementation. At minimum preserve ordered user/assistant text, linked completed tool calls and results, supported images and compatible compaction summaries. Each record has stable canonical event identity and source provenance (harness, native session, native event identity or validated cursor). Preserve repeated identical text as separate events. Do not migrate private/signed reasoning, auth stores, pending approvals, shell state, caches or runtime configuration. Record omitted/transformed event counts and reasons without content. Preserve source files for unsupported content. Do not claim lossless migration.

### Pi v3 context-edit control records

Recognize legitimate context_edit records as typed native tree entries, not a malformed session header. Validate required IDs/parents/timestamps, prior editable target and selected compaction-aware branch before projection. The observed supported minimal case is replacement=null targeting an earlier assistant error message whose content is empty and contributes no canonical text/tool/image event. Preserve physical prefix/cursor/provenance and canonical events, and report the unrepresented control through existing loss/omission accounting; never rewrite the native file or earlier canonical events.

A context edit changing nonempty semantic content, unsupported replacement/target, unknown control type, orphan/duplicate link or divergence remains a precise named history refusal until its mapping is separately approved. Do not silently ignore arbitrary edits, choose a file-tail leaf, reset a cursor or invent a new SID to bypass the conflict. Repeated checkpoint/resume of the supported case must be idempotent and retain previous canonical content. New diagnostics identify the actual unsupported record/precondition without printing private content.

## R4 - Index and transaction

Keep a versioned portable index for canonical revision, source/event provenance,
projection boundaries, segments and content-free loss counters. Keep native
necessary native read origins, cursors, receiving profiles and incomplete-import
metadata in minimal ignored local conversation metadata, not shared history. Do not store process ownership/activation ledgers with it. Native read origins are not liveness proof. Source session IDs in a
Git snapshot are provenance, not receiving-machine liveness or resume authority.

Use atomic writes and short target/history serialization with durable, recoverable ordering; never hold a session-long launch lease.
Detect incomplete records and uncommitted tails without discarding published
canonical conversation. Retain only recovery metadata needed for these real
publication/import failure cases; no enrollment transaction or duplicate proof
ledger is required. Preserve the existing portable format for this change. Journal removal, if achieved by simpler crash-safe saving, does not inherently require a conversation-format change. Do not prescribe or preserve a runtime-directory layout; retain only demonstrated save/import recovery information, never a renamed ownership ledger.
Existing valid portable history remains readable with stable event IDs and
loss/projection information. Do not rewrite canonical JSONL or Git history to
simplify local metadata; previews perform no conversion.

Maintain local source bindings needed for saved native sessions, not only the
current harness. Validate the already imported canonical prefix and cursor so
re-exported context is not duplicated. A normal appended native suffix after an
import is new conversation to checkpoint, not a malformed sealed whole file.
Rewind, changed required prefix, unsupported compaction or divergent continuation
requires a clear conflict unless the adapter can establish continuity. Determine
current writer activity independently through native process/session observations where an actual mutating native action requires it. Read-only validated stable-prefix export can run while the native session is active or its old process proof is absent. Do not declare a writer active/unknown solely because an import grew.

Publish import completion only after actual native creation/readback. Reuse the
same verified materialization for unchanged context. An ambiguous interrupted
import must not be repeated blindly: recover its identified candidate or return
a clear conflict/uncertainty without loss. Keep this no-duplicate recovery; do
not replace it with timestamps, text equality or a new automatic repair service.

## R5 - Direction and run

sync without --harness checkpoints the current/latest saved native source. With a receiving harness, first catch up supported persisted source content, then materialize the latest common conversation only if needed. Preserve explicit --session, structured direction/source/destination/revision/count/loss results and strict read-only --dry-run. An unchanged same-session checkpoint is a no-op. Do not overwrite an existing native transcript or confuse native attachment with a new conversation. Native resume/attach/fork modes follow FEATURE-002/003 and the owning adapter. Corrupt/divergent data is not empty history.

Normal managed run enables common history. Before resume/switch, automatically recover valid interrupted saves and catch up supported persisted native data even after parent/terminal/tmux death or reboot. Resolve durable source locations independently of the old process/activation proof; don't query remote copied sources or scan unrelated profiles. When current local bindings are missing, reconstruct from supported native discovery and preserved source/projection information. Keep necessary non-derivable read origins/import mapping as conversation metadata; don't turn it into live-owner authority. If latest native data is unavailable but a valid common snapshot exists, offer explicit saved-context continuation under FEATURE-002 rather than silently start empty or claim currentness.

While the selected managed frontend runs, its parent schedules ONE incremental synchronization every five seconds. Use ordinary bounded process waiting and a timeout/event loop; no busy polling, model call, detached observer, cron worker, recursive CLI process or background Keeper. No overlapping syncs/backlog; an operation taking longer than the period finishes before another is scheduled. Five seconds is a target checkpoint interval, not a guarantee for provider/native persistence latency or large exports. Empty/unchanged checkpoints write nothing. Only the latest Git Harness selection publishes to common history; an old parent's tick/finalizer cannot reselect itself or interleave a divergent conversation after a successor takes over. Use current native selection and short final publication validation, not a persistent activation-generation ledger.

Each tick exports only supported stable completed records/tool pairs. Incomplete streaming records wait; repeated equal text remains distinct through event provenance. Preserve native branch/compaction/prefix/cursor validation, cumulative loss-only updates and idempotence. Safe read-only snapshots may be taken from active native files/databases/APIs; activity alone is not a read veto. Never select a file-tail branch, rewrite native content or guess a profile to make catch-up succeed. On transient read error keep the last valid common prefix and retry at a later scheduled opportunity; don't stop the native UI or flood it with warnings. Persistent failure remains a short real result/verbose detail, not a false synchronized claim.

On observable frontend exit, attempt final supported checkpoint and cleanup of exactly its captured workers/resources even if sync fails. Shared backend may keep working after view exit; don't cancel it to manufacture a final inactive export. A valid zero-turn session with no transcript adds zero events successfully; known lost/corrupt nonempty data remains an error. Preserve nonzero native status and explicit wrapper failure semantics. Optional end/turn hooks can help but are not the durability guarantee; hooks remain lightweight and don't perform bulk import/export in native UI callbacks.

If the managed parent is killed, no in-process timer can continue. Already committed common history remains, Native persistence is untouched, and the next invocation catches up. Reboot needs no prior clean-exit receipt or daemon restart. No promise covers bytes Native never persisted before power loss. Saved histories/event IDs/losses remain readable; recover an identified pending import instead of blindly creating duplicates. Real independent writer forks/rewinds are explicit branch conflicts, not automatically merged.

For a portable Git handoff, share committed canonical history only; on the receiving machine materialize through its local launch directory/profile and user-selected model. No remote process query, copied credentials/profile/model, manual export/import or automatic Git operations. Users should stop the source before commit/push for a deliberate consistent handoff. Live cross-computer merging remains excluded. Previews/config/check never enable storage, start a history loop, recover by mutation or initialize a native service. Authorized actual history operations may invoke a scoped official backend where required; keep adapter mechanics within its package and account for all owned processes.

## R6 - Verification

Verify the portable Git handoff with independent checkout roots and native homes:
normal source exit/checkpoint, commit/push to a local synthetic Git remote, clone
or pull into the receiving root, then actual Core run with the chosen harness.
Exclude all ignored local runtime/native state from the transferred files. Prove
receiving prior conversation, one new mocked turn and one canonical suffix with
no duplicate imported events. Cover each adapter's portable export and local
import boundary; reuse existing common-model and shared-cycle evidence rather
than introducing another all-pairs native matrix. Use isolated Linux Docker and
hosted macOS native tooling with local mock endpoints, never owner profiles or
paid inference. Synthetic tests cover same-harness/different-machine continuation,
changed checkout/HOME, default/custom profiles and registration names, valid legacy
metadata reading, local resume/no-op, interrupted metadata publication/import,
real live-writer choice/native refusal and divergent history. Add owning controls for previous boot/missing proof, missed exit, parent death with Native surviving, partial Native records, live stable export, tick idempotence/loss-only growth, selection takeover, corrupt prefix, interrupted save/import recovery and receiving profile preservation. Use controlled clocks/process events, not a new per-client concurrency matrix or short elapsed-time quota. Read-only previews must leave
both portable and local stores unchanged. Inspect newly written shared metadata
for machine-specific origin paths without redacting paths in conversation content.

Test all 20 ordered source/destination combinations through actual Core and
owning adapter codecs with synthetic native fixtures and independent target
parsing. Cover direction, projection, provenance, identical messages, large
records, rotation, compaction, interrupted publication, recovery/no-op and no
duplicates. Compare portable content, linked tool IDs and explicit loss counters.

For each adapter, native evidence must prove export/import through the common
model, receiving prior context, a new completed mocked turn and correct exported
suffix. Reuse accepted current-version/mode evidence where it proves these
requirements. Execute one real Core sync/run/switch cycle through all five
harnesses and back to the first, checking native prior context/new turn/exported
suffix at each of its five switches, prefix/provenance/losses and no duplicates.
Use Codex -> Claude -> OpenCode -> Pi -> Antigravity -> Codex. Do not substitute
manually prepared destination files or relabel this cycle as 20 native pair runs.
Add a native pair only for a concrete unresolved integration issue. Keep existing
lifecycle, queue, nested, cleanup, event and transaction-fault verification at its
appropriate boundary. Use isolated mock endpoints, never paid inference. Do not
promise full context restoration or unchanged token costs.
## R7 - Source ownership

The shared history.py owns the portable event model, JSONL storage, rotation, index, synchronization direction, transaction recovery and conflict detection. The sync command calls these common operations. The run command uses the same operations for startup catch-up, scheduled checkpoints and finalization. The shared module MUST NOT parse or generate native harness formats. Each Harness implementation provides read_history and write_history. Put all adapted session-migrate native readers and writers inside the corresponding harness package. Put only harness-neutral model and validation code in the common module. Preserve applicable upstream copyright and license notices. Both native and common components exchange typed portable records and cursor results. Do not create a second native adapter registry.
