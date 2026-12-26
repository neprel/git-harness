# Canonical history storage

For parameters, JSON fields and errors, see [sync and run](cli.md#sync).

Managed `run` enables common history and collects supported persisted Native data
before launch. While the frontend runs, its parent waits five seconds, checks for
changes, and completes one collection before starting the next wait. It attempts
final collection on observable exit. There is no overlapping work, backlog,
extra CLI polling process or detached observer. Native terminal I/O stays Native.

A killed parent leaves no surviving collector. The next invocation reads what
Native storage persisted. Reading does not require an old PID, boot identity or
clean-exit receipt. Bytes Native never persisted cannot be recovered.

Only the latest selected managed source publishes. The parent retains its actual
Native association in RAM and checks selection around reads and publication.
Another selection stops its publication. Transient read errors retain saved
history and leave the UI running; later opportunities can try again without a
flood of terminal warnings. Exact created-worker cleanup and Native nonzero exit
status remain independent of collection success.

Direct Native callbacks update lightweight selection/status data. They do not
export whole conversations or borrow worker handles. After a direct launch, use
explicit `sync` or the next managed run. User hooks and general MCP configuration
are preserved.

## Events and chronological union

Native storage is authoritative for its conversation. Each owning adapter reads
its supported complete text, linked tool calls/results, images and compaction
summaries. Private reasoning, credentials, pending approvals and runtime/model
configuration do not become portable events. Unsupported content stays in Native
storage and has content-free omission/transformation counters. Migration is not
promised lossless and does not use a model to reduce context cost.

Common history is a union of existing event identities and provenance. Identical
text with distinct Native identities remains distinct. Rescans and imported
context do not add the same identity twice. Conflicting content for one identity
is a data error; neither input is silently overwritten.

Read/merge order uses Native record timestamps. Equal timestamps retain Native
source order and a deterministic source/event tie-break. Missing or invalid clocks
retain deterministic Native order; no current timestamp is invented. Tool results
remain after their calls even when clocks disagree. File timestamps detect source
changes and never become message timestamps or IDs.

Late events and two supported continuations may join the union without replacing
old events. Their presentation can precede an existing tail. This does not merge
Native branch files or synchronize independent in-memory views. Each adapter still
owns branch selection, compaction and supported semantic edits.

Streaming partial tails wait for complete records. Complete malformed records,
unsupported edits, ambiguous branches and conflicting identities remain errors.
An incomplete tool pair cannot be exposed as a successful saved conversation.

## Portable history and local source data

History stays beside the resolved registration in `history/`. Events keep their
existing deterministic version1 UTF-8 JSONL representation with LF endings.

| Data | Purpose |
| --- | --- |
| `history/YYYY-MM-DD.NNN.jsonl` | Authoritative portable event records, including their content, IDs and provenance. |
| `history/index.json` | Rebuildable segment/event summaries plus authoritative content-free source/reason loss totals. |
| Existing per-harness descriptor fields | Necessary local source coordinates, actual imported SID/copy identity, and one unresolved creation outcome. These confer no process authority. |
| Existing timer/watcher PID records | Exact local worker resources and saved-definition associations. Never portable conversation state. |
| Adjacent empty lock files | Short kernel serialization only. No owner, activation or progress contents. |

Physical publication order need not equal chronological presentation. New event
identities append without rewriting old closed segments. Missing or stale derived
index summaries rebuild from records during an actual history operation. Loss
information cannot always be rebuilt from events, so it stays authoritative in the
existing index. Rescans reconcile source/reason totals instead of counting the
same omissions again or erasing earlier totals when a source shrinks/disappears.

Files use daily UTC publication dates and numeric sequences. The default maximum
segment size is `256K` (262144 bytes), selected by
`GIT_HARNESS_HISTORY_MAX_SIZE`. Positive bytes or K/M powers of1024 are supported;
empty/invalid values fail before creation. Rotate before another record exceeds
the size or the publication day changes. An oversized event remains whole.
Publication-date rollback refuses; an earlier Native message clock is allowed.
There is no compression, pruning, automatic truncation or conversation deletion.

Changed files use adjacent private temporary files, fsync and atomic replacement
under short serialization. New directory entries become durable before first
opt-in publication. No new save journal or staging tree is generated. If a
multi-file save stops partway, the next full source scan validates existing event
identities and completes missing records. Conflicting or malformed bytes are
preserved and refused rather than reset.

Neither `.FILENAME.runtime/` nor `history/.index.json.runtime/` is generated by
normal operation. Source cursors, offsets, consumed-prefix hashes, graph versions,
owner/generation files and read-progress checkpoints are not persisted elsewhere.
Adapter iteration positions and unchanged-source caches exist only in RAM.

A stable purpose-specific lock anchor can remain after its holder exits. Do not
unlink it while another process may be waiting on that inode. Its pathname or
existence says nothing about Native availability.

### Existing data and interrupted saves

Old valid history, source coordinates and real pending save/import data are
recovered before obsolete generated bookkeeping retires. Old journal/cursor data
is parsed only for that recovery. An unknown stage, unsafe alias, disagreeing
future pair or unproven import preserves its bytes and reports a specific error.
Do not delete old files to force a retry. Read-only commands never convert,
recover or clean those files.

Normal successful conversion preserves portable event bytes, IDs, content,
provenance, Native originals and nonderivable loss information. It retains needed
source/import coordinates in the existing descriptor and retires only recognized
obsolete state. There is no forced public event-format migration or renamed
runtime container.

### Git handoff

Collect/exit on A, deliberately commit the portable history, then pull it on B and
run the chosen harness. The receiving run uses B's directory, default/custom
profile, model and policy. With valid shared history and no established receiving
local source, it imports that saved context normally, including noninteractive
use. A copied descriptor or provenance alone does not establish a local Native
binding. Existing receiving materializations and unresolved imports are checked
before another creation. Saved-context use does not claim latest source catch-up.

History is ignored by default. For an untracked default layout, add only the
portable files you intend to share, for example:

```sh
git add -f -- .harness/history/index.json .harness/history/*.jsonl
```

Adjust the directory for custom registration/file layouts. Include the index to
retain nonderivable losses. Review conversation content before sharing it. Git
Harness does not commit, push or pull. Already tracked files stay tracked.

Saved trigger definitions live in the descriptor. Include it only if you intend
to share its configuration; it may also contain machine-local read locations.
Those locations, Native IDs and logical labels grant no current process or cleanup
authority. Never share Native account/profile files, credentials, worker PID
records or local locks. Git retains earlier committed content after deletion.

## Synchronization, imports and launch

Without a receiving harness, `sync` collects selected/saved local sources. With
`--harness H`, it collects first, then reuses a covered local materialization or
creates a new H conversation only when needed. It does not scan unrelated
profiles or the machine. Explicit `--session` retains its addressing meaning;
Native refusals do not become fresh-ID fallbacks.

The owning writer uses the receiving configuration and actual returned Native
SID. Readback must verify the created projection before success. Minimal import
identity records the original canonical IDs and the exact copied Native IDs with
content identity. This prevents copied context from being exported twice while
retaining new Native turns, including turns already present at first readback.

Only observed copied identities can establish coverage for reuse. A valid
selected branch can be collected without exposing every physical record, but a
known imported branch missing its copied context cannot silently count as fully
covered or trigger automatic replacement. Changed copied content refuses.

One narrowly scoped unresolved creation outcome is durable before the Native
call. A known actual candidate can be read/verified without another creation.
An unknown result is not automatically retried. Older verified SID mappings are
preserved when a later creation is unresolved. This outcome restricts duplicate
automatic import creation, not ordinary check/message, known-session resume or
source collection. It is not a general pending-operation service.

For a same-context known source that is missing/unavailable, managed run offers
an explicit saved-history choice before creating a destination. The prompt is
outside storage locks and bound to the source, selection and saved-history pin.
Cancel/noninteractive use does not silently continue from stale context. Accepted
fallback is disclosed, preserves the unavailable Native source and does not claim
latest history. Corrupt source/common data or an unresolved import cannot bypass
these checks. No canonical copy means no invented context.

`sync --dry-run` and `run --print` perform read-only planning. They create no
history, locks, outcomes or Native conversations. Some owning cold reads need a
Native CLI and are unavailable in strict preview; plans disclose uncertainty
instead of inventing a destination SID, receiving losses or currentness. JSON
contains identities/counts/warnings, never transcript/environment values.

Managed runs use the ordinary supported Native launch/resume path. Codex creates
its private app-server/TUI children and cleans only those actual children;
Git Harness does not start a daemon or pre-create an API thread. OpenCode normal
managed exit retains its captured-SID settlement/interrupt behavior. Current
recipient/process/target checks remain separate from durable history reads.

A verified zero-turn source adds zero events without a prompt, cursor record or
pre-created thread. Known missing saved conversation is not empty. A finalizer
retains its original read source separately from the current selection guard;
it cannot reselect itself or write over another selected frontend. Cleanup uses
only actual captured resources, even when history fails.

## Owning source boundaries

Claude reads its selected Native JSONL graph and preserves supported Inbox peer
USER content, including the full literal decoration and Native provenance.
Structural recognition does not promote arbitrary metadata or make historical
peer fields into current permission/process authority. Channel/Inbox continuation
uses existing parent, completion, tool and compaction rules; no file-tail branch
is guessed. Normal full reads use the current mapping; old cursor lineage is
recovery/RAM iteration only, never new persisted progress.

Pi live reads use the actual SDK-selected leaf and exact SID/file/profile/cwd.
Cold reads use saved coordinates and require a unique supported parent-linked
chain, without old owner liveness. A partial final LF record waits; a fork is not
resolved by choosing the physical tail. Existing supported empty-assistant
`context_edit` replacement and omission handling remain. Unsupported semantic
edits and Native originals are not rewritten to pass validation.

OpenCode prefers its verified Native API/backend. A persistent source may use
supported standalone export for an actual read; managed polls never launch that
cold CLI. Cold import still requires the owning positive inactivity/configuration
checks. An in-memory backend has no durable cold locator; only an actual current
association can read it. Typed exact-session absence differs from generic errors.

Antigravity reads consistent SQLite snapshots with WAL-aware observation. Full
loss counts can change while no new event appears; repeats reconcile those totals.
Its current SID/model/state/endpoint checks remain action inputs, not READ
liveness requirements. Direct status/Stop callbacks do no bulk collection.

Existing synthetic codec routes and historical Native reports retain their exact
scope. Current changed Native receiving, persistence, restart and bothOS/package
qualification remains TASK-108. Controlled file/SQLite/socket/Python proofs alone
do not establish those Native outcomes. See [testing](testing.md).
