# Canonical history storage

`history.py` provides shared storage for adapter orchestration. It does not parse
native transcripts. Native history read/write, `sync` and `run` orchestration
remain unsupported until their implementation and independent acceptance.

History is opt-in. `HistoryStore.enable()` or `writer(create=True)` creates
`history/index.json` beside the resolved registration file. Inspection never
enables storage. `check --json` reports status and validated counts without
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
