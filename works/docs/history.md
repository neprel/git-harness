# Canonical history storage

For command parameters, JSON fields and errors, see [sync and run](cli.md#sync).

`history.py` provides shared storage for adapter orchestration. It does not parse
native transcripts. `sync` and `run` share its synchronization operations. All
native compatibility requires adapter-specific verification; synthetic tests
establish only the common contract. OpenCode reads and fresh imports
have bounded installed-wheel evidence. Cross-harness verification combines twenty
synthetic Core/codec directions, per-adapter native proofs and one all-five native
Core cycle; it does not claim twenty native pair executions.

OpenCode imports prefer an already-running verified managed service in the
requested profile. They create a fresh session through its official API, verify
the actual native prefix and retain a noncredential origin/prefix/projection
receipt. Timestamp additions and other transformations are reported as losses.
OpenCode also reports timestamp format normalization and native qualification of
tool IDs, including when the physical tool ID is preserved. Claude reports extra
portable event boundaries when a mixed text/image message becomes separate
native content blocks. These transformations can preserve content bytes while
changing portable representation; they are not lossless event round trips.
A known returned candidate can recover without another write; an unknown import
outcome stays pending and is not retried. When the known persistent backend and
its named replacement have positively ended or are absent, actual history commands
can use the native `session export/import --standalone` CLI. These temporary
helpers must exit with their command; history operations do not start a persistent
managed service. The receiving profile and exact database must match the saved
origin. Unknown processes/configuration and in-memory cold history stay uncertain.
Strict previews, including `run --print`, refuse required cold initialization
before invoking the native CLI. Installed public CLI import/recovery and receiving TUI continuation
are verified with a synthetic source, not a native cross-harness Core migration.
The exact required session-not-found DTO for the requested SID, bracketed by native
health and origin checks, can attest native absence. Generic404, malformed replies
and unavailable backends cannot. The activity query remains independent of row
absence. An owned idle native-session deletion followed by public CLI restore to
a fresh SID, repeat reuse and Core same-harness continuation is verified. This
is separate from the verified stopped-backend path: ordinary Core run resumes the
same saved SID and context after bounded cold verification, then the native
foreground command starts its normal replacement service. Cold import candidate
recovery is verified once with a synthetic source. That individual import proof
is separate from the cross-harness verification above. Current native support
also includes the separately accepted configured macOS Intel modes; see the
[configured modes](../README.md#five-harnesses-explicit-boundaries).

Normal managed `run` enables common history automatically, including an existing
configured target without an index. Explicit `sync` (without `--dry-run`) also
creates `history/index.json` beside the resolved registration file. A fresh run
prepares empty storage; verified registration and lifecycle checkpoints establish
the actual source and completed conversation. Direct-native callbacks retain their
enabled-target rule. Configuration, check, `run --print` and `sync --dry-run`
do not enable storage or create diagnostic logs. `check --json` reports status and validated counts without
transcript content. Recovery runs only inside a mutation lease.

Version-1 events contain source-qualified identities and provenance, user or
assistant text, completed linked tools/results, PNG/JPEG/GIF/WebP image data and
compaction summaries. The codec rejects unknown fields, duplicate keys, invalid
Unicode/base64 and incomplete records. It omits reasoning, credentials, pending
approvals, raw runtime data and arbitrary native payloads. Adapters must filter
unsupported/private content before constructing events and supply content-free
loss counters. The storage layer cannot infer whether supplied text is private.

Files use deterministic UTF-8 JSONL with LF endings. Publication uses UTC dates
and numeric sequences: `YYYY-MM-DD.001.jsonl`, `.002.jsonl`, and so on. The startup
environment snapshots `GIT_HARNESS_HISTORY_MAX_SIZE`, default `256K` (262144 bytes).
Positive integer bytes or K/M suffixes are supported; empty or invalid values fail
with exit 2. Rotation occurs before the next record exceeds the limit or the UTC
date changes. An oversized record remains whole in its own segment. A backward
publication date conflicts. Event timestamps do not control file placement.
Closed segments are immutable. There is no automatic truncation, compression,
pruning, transcript deletion or inference.

Writers share one bounded OS lease for the history directory, even when different
registration filenames share that directory. A checkpoint requires the exact
source session and validated previous native cursor. Identity derives from source
position or native ID, never text equality. Repeated identical text remains
distinct. Adapters must validate native prefixes and branch ancestry; shared
storage does not guess continuity. A native import records a verified projection
covering all canonical events, including omissions. Its consumed native prefix is
not appended again. Independent extensions from an older canonical tip conflict.

An opted-in store can have a saved native source with zero canonical events,
including when all source content was omitted. To select a newly started session
as the first content source, call `writer.checkpoint(source, events, cursor,
initialize_source=True)` explicitly. An empty checkpoint can select that session
before its first real event. This preserves previous session cursors and loss
counters and creates no synthetic event or native materialization. The option is
rejected once any canonical event exists; ordinary unmapped sessions still
conflict, and pending-import and exact-cursor checks remain in force.

Private staged data and a durable journal precede data publication; data precedes
the index. Recovery finishes only when index/data hashes and boundaries match.
Unrelated edits, unknown tails and incomplete staging remain conflicts with their
bytes preserved. A pending native import requires verified adapter resolution or
definite failure before another mutation. Never delete recovery files to force a
retry. The writer API exposes the pending intent for adapter recovery.

History can contain private prompts, code, tool output and images. Review it before
tracking or sharing it. Git retains earlier committed content after deletion.
Large histories also consume native context when materialized; adapters report
losses, and storage does not use an LLM to reduce that cost. Local runtime staging
is ignored and must not be force-added. POSIX durability is tested on macOS and
Linux; Windows filesystem durability is not a native integration claim.

## Synchronization and launch

`sync` checkpoints the current/last native session. `sync --harness H` first reads
the authoritative source and relevant saved sessions, rejects independent native
extensions, then reuses a verified current projection or creates a new H session.
Older or missing native sessions remain untouched. Only exact native identity,
validated cursor and canonical projection establish continuity. Event timestamps
and repeated text do not select direction. Native absence is a typed adapter
attestation. If no portable canonical copy exists, report `no_history`; invent no
context. A deliberately selected session may become the first source only while
the canonical event set is empty.

Use `sync --dry-run` for a read-only plan. It performs the same portable validation
in memory and never creates locks, temporary files, history indexes, import intents
or native histories. Destination ID and loss counts remain unknown until actual
verified import. JSON output reports only direction, IDs, revision, added counts,
omission counters and warnings. It contains no transcript or environment values.
Cross-provider materialization warns before native writing; resumed cloud clients
can send earlier context to their providers. No automatic redaction is promised.

Managed shutdown `sync --hook H` does nothing for disabled targets. Enabled hooks
require the exact current session and locally cached expected owner. Ownership is
rechecked after the history lease and under short target leases before publication;
delayed hooks cannot checkpoint over a replacement runtime. Hooks must still
attempt stop even when synchronization fails; see the installed native
[lifecycle integrations](configuration.md).

After a native import reports a verified created session, a durable private intent
stores its exact ID and projection loss counters, never transcript/auth contents.
The native cursor and canonical projection must verify on readback before the
mapping is committed. Transport failure, unknown activity or corruption leaves the
intent for investigation. A repeated sync resolves a known candidate using reads
only. An unknown outcome requires explicit exact-session/projection evidence;
deleting intent files or repeating the writer can duplicate native histories.

Normal `run` enables shared history and synchronizes before launch or switching.
Codex can start a new empty SID at the same configured registration after positive
native-history absence and verified captured-owner/writer inactivity, with a
[diagnostic warning](cli.md#run). Saved history resumes normally; missing previously
known, unreadable/corrupt sources and unknown activity still block that exception.
This exception also works with newly enabled empty common storage, but never
replaces canonical conversation or previously verified native history.
A new target requires `--harness H`. Run uses the synchronized native ID; failure
never becomes a fresh-session fallback. Repeated unchanged sync adds no duplicates.
`run --print` performs read-only sync/launch planning. A migration plan lists steps
rather than inventing an ID or pretending destination losses are known.

Run checks the recorded canonical source and relevant mapped destination even if
agent.json is absent, before native writing or launch. An activity check runs again
at the shared operation's materialization boundary. Unknown/unsupported/failed
source proof refuses the switch without a destination write.

A separate private launch lease serializes attempts while allowing init to acquire
the target mutation lock. Confirmed or uncertain active ownership blocks launch.
A durable spawn intent binds exact previous descriptor, boot, launcher/child process
identity and requested harness/session. A restored cross-harness init can use this
live handoff only to authorize a fresh old-session activity probe, even when the
old local process proof is dead/stale. The check routes through the old
harness's own adapter under the target lock. Active/unknown/unsupported/error
results still refuse replacement. Direct unrelated init gets no exception.

Interactive execution uses an argument array, target cwd and inherited terminal
I/O. Verified adapter identity environment keys are stripped from inherited values;
other user/auth/configuration settings are preserved. Missing init confirmation
warns once after the operation budget or early exit; it does not kill/relaunch the
child or impose an interactive lifetime. Run waits for and returns the child's
status, with signal termination mapped to 128 + signal. Lost parent/unknown spawn
outcomes remain conservative conflicts; no automatic retry or native termination.

A prepared launch binds a content-free digest of the exact validated index and
private import state while synchronization still holds its writer lease. This
binds enabled/disabled state, canonical boundary and every cursor/projection/
mapping, including changes that keep the integer revision unchanged. Planning
checks the binding again after the adapter returns its arguments. The final spawn
holds the same history lease as writers, then the target mutation lock, verifies
that binding, and performs read-only cursor/prefix synchronization plus activity
checks. Changed or unresolved state conflicts without another import or launch.
No file descriptor for these leases is inherited by the child. Both leases end
immediately after guarded spawn/proof publication, before child init and waiting;
the separate launch lease remains responsible for duplicate attempts.

Activity proof covers the descriptor and every exact native identity recorded in
the canonical map, including older projections that may still have a writer.
Checks share the operation's activity-proof budget and fail closed when it runs
out. These checks do not scan unrelated histories or invent endpoints; they rely
on each named adapter's verified inactivity attestation for the recorded session.
Unsupported, unknown and failed proof never count as inactivity.

A surviving private native-import intent without its canonical index is a conflict,
not disabled history. Read-only status reports that conflict. Final spawn refuses
an unresolved import even when a caller holds a matching physical-state pin;
resolution must complete through the verified shared import-recovery operation.

Claude reads the captured native project JSONL and writes
fresh UUID projections; it does not rewrite an existing live transcript. Import
readback binds the canonical projection, native byte prefix and captured profile.
An ownerless candidate is inactive only while its full fresh projection is sealed
and stable protected native publication snapshots establish no known writer or
replacement. A live known writer blocks import; malformed/foreign/changing evidence
stays unknown. A missing sidecar or missing PID file alone is not inactivity.
After native extension, that fresh-only observation cannot be reused as offline.

Actual common pending-import recovery and reuse, a native receiving request with
ordered prior context, a new turn, unchanged imported prefix and original-owner
normal finalization are verified with a file-only canonical fixture. That fixture
is not a running source harness or proof of all twenty ordered native routes. Native
metadata omissions and projection transformations remain explicit loss counters.

The Claude reader recognizes the required user/isMeta channel envelope
from the managed git-harness server as literal user text. It keeps the normal
active graph, sidechain and metadata rules. Fresh cursors use graph-v3.
Existing graph-v2 history keeps its original selection and v2 lineage for ordinary no-ops and
appends. It cannot automatically become v3. A selected channel user in either an
old prefix or new suffix reports a history conflict before canonical publication;
unselected metadata alone does not cause blanket refusal. The Native bytes and
committed canonical prefix remain unchanged. There is no implicit migration,
relabeling or backfill of legacy history.
The verified native graph connects the channel user through four attachment
parents to its assistant; the reader retains those actual edges. Normal direct
End appends a previously unsynced assistant and advances the original cursor
before any manual sync. Other native metadata and pending command-tail rows keep
their existing exclusion/prefix rules.


## Pi captured tree history

Pi reads its native version3 JSONL tree at the active SDK
branch. A live view must attest SID, file, profile, launch directory and leaf;
physical tail order alone cannot identify the active branch. Captured origins
and import-prefix receipts stay unchanged across registration and reload. An
ownerless former read may recover its canonical directory from fully validated
saved context; this grants no live-owner, cleanup, launch or delivery authority.
All known writers still require independent activity checks.

Native system instructions and tool declarations are runtime context. Pi reports
their omission as `pi.native_context_message`; they do not become portable
conversation or configure the receiving harness. Their physical records still
participate in prefix and cursor validation.

Fresh imports create a new native session, preserve canonical originals and
report native metadata/content transformations. Validated canonical history can
restore an absent ended source to a fresh Pi SID; repeat sync reuses it. Receiving
Pi loaded the imported prior conversation and added a turn, which Core reconciled
as exactly two new events with B provenance while preserving the canonical and
native prefixes. Rich/tool and compaction conversions have separate qualified
fixtures and explicit loss accounting; no unchanged token-cost or universal
context-restoration promise is made.

An ended view can read only its exact saved full checkpoint/known branch. An
unsaved native tail cannot be cold-resumed through Core by guessing its leaf or
repairing its cursor. Resume that same native session normally with its configured
extension to obtain a fresh SDK view before sync. Other versions/platforms,
unsupported record types, mismatched prefixes and unknown writers remain guarded.
