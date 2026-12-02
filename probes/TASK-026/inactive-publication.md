# Selective publication into an initialized inactive Native profile

Approved existing-profile preservation requirement; implements the applicable
MIT session-migrate install_database/cache-map transaction idea without a new
framework, dependency, state registry, credential store or Native metadata variant.
Actual Native summary semantics remain those accepted in d3c2eee9.

Product selection.publish_inactive requires an existing canonical Native index
with the captured21-column schema and a caller guard for known Native/Core
writers. It reserves the summary ID with BEGIN IMMEDIATE, creates only a fresh
whole conversation file, inserts one summary row, and appends the new map entry
to the original cache bytes. Existing rows, Native search/FTS tables/indexes,
unknown outer cache fields and existing entry bytes are preserved. The current
UI last_conversations file is untouched. Cache mode is preserved. Native file
and cache publication use staged/fsynced complete files, create-if-absent or
conditional replacement, file-identity checks and durable parent operations.

Before commit, guard/cache/path changes roll back the SQLite transaction and
remove only our created inode; cache restoration occurs only while our exact
published bytes/inode remain. Foreign cache changes are not clobbered. Once a
commit is attempted, ambiguous exceptions preserve complete candidate/cache
state and report uncertainty rather than deleting a potentially committed
conversation or repeating the write. Successful completion checks candidate
bytes, complete cache and exact summary row. This private helper is NOT Core
writer admission, native receiving acceptance or general uncertain recovery.

Product runtime.require_inactive_profile checks actual known original owner
identities, target/profile views including EMPTY-ID live TUIs, and the selected
Core Native owner. Live or unknown writer lifetime refuses. It does not infer
inactivity from file absence, scan all OS processes or create a registry. The
private publisher requires the caller guard before/during/after mutation.

Tests use a checked actual Native index snapshot to preserve its extra search/
FTS structures, previous row and unknown cache bytes, plus initialized-empty
index, collisions, real rollback after published cache, foreign cache preservation,
real committed-but-lost-confirmation behavior, bounded FIFO refusal and known
empty-ID/unknown owner refusals. Actual source data stays in repository-only
fixtures; no user account/config/credentials or Native executable is shipped.
Public write_history, strict WAL preview and advertised capabilities stay
unsupported/unverified pending complete Core import/readback/reuse/receiving gates.
