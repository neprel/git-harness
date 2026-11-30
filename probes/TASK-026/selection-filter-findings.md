# TASK-026: existing SQLite version gate

Developer/1, 2026-11-30. Offline inspection only; Native executions: zero.

The retained Native reference has `PRAGMA user_version=1`. The original product
candidate and its final Native snapshot both have `user_version=0`. This is a
concrete loader incompatibility, separate from the already observed summary
mapping error. It is not another speculative startup or metadata variant.

Reproduce from `works/`:

```sh
PATH=/opt/homebrew/bin:$PATH uv run --locked python ../probes/TASK-026/inspect_selection_filter.py /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

[Inspector](inspect_selection_filter.py) verifies the exact pinned ELF SHA before
reading it as data. [Output](selection-filter-proof.json) contains only selected
names, sparse instruction bytes, literals and retained fixture database facts.
The helper uses the existing reviewed Go metadata reader; it never starts the
Native client. No vendor function body is exported or committed.

## Concrete path

1. `ServerBackend.loadSummaryFromFile` recognizes `.db` and calls `dbtrajectory.Load`
   with no options (`0x9bdc934`–`0x9bdc948`).
2. `Load` calls `openSQLiteStore` with its three optional arguments zero
   (`0x8cc7884`–`0x8cc7890`).
3. With the create flag false, the store reads `getUserVersion`; its zero value
   branches from `0x8cd2584` to `0x8cd27dc`, which returns the error interface at
   `0xd688930`. It does not reach the later schema initialization branch.
4. `getUserVersion` passes the exact `PRAGMA user_version` literal to GORM Raw.
   Package initialization binds the exact `trajectory db is not initialized`
   error text to that same error interface (`0x8cc631c`–`0x8cc6354`).
5. The actual reference snapshot version is 1. The candidate snapshots remain 0.
   Both SQLite's returned pragma and original header bytes 60–63 agree. These
   facts explain why this loader path refuses the candidate. Corrected Native
   admission has not been tested; this does not establish the only cause of
   the observed empty ID / zero conversation list.

The product constructor creates tables/indexes but does not set `user_version`.
A minimal correction should initialize the fresh candidate to the captured
Native schema version 1. Existing input history must remain readable; this finding
alone does not authorize rejecting older readable histories or changing cursors.

## Other inspected filters and differences

- Manager.ListConversations filters `ConversationSummary.AppDataDir` (runtime field
  offset 112). Actual Native row and candidate both use `antigravity-cli`; no
  mismatch was found in this predicate.
- Native internal/hidden checks inspect parent/subagent/battle/source-hide flags.
  Candidate root metadata omits these flags. InitializationStateId and
  InteractionMode are different fields; no basis was found for copying an opaque
  initialization UUID or adding those fields to fix this predicate.
- Native also has an optional `cache/conversation_metadata.json` cache and checks
  cached file modification time. Its existence is not proof that a missing JSON
  cache requires product synthesis. No additional cache is proposed.
- [Summary comparison](initialized-summary-diff.json) establishes a separate
  mapping error: protobuf field 1 is summary/preview, annotations field 15 contains
  title. Current construction reverses them; Native rewrites the SQL row
  accordingly. It does not prove that this mapping error causes list exclusion.
- Full database comparison records the same seven application table names. The
  Native reference additionally has one generator and one executor metadata row;
  the candidate has none. Their necessity for later resume remains unverified.
  Their bodies must not be guessed or copied from an unrelated execution.

No current Native scope exists. The previous failed case and its original bytes
remain unchanged. Public writer/capabilities and TASK-026 remain open.
