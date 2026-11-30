# Pinned existing-database version gate — reviewer/1

PASS exactcfc2ca8f for the narrow offline loader incompatibility finding. This
is evidence acceptance, not a corrected implementation or native admission.

Ran inspect_selection_filter.py against the pinned ELF as DATA only; complete
JSON output matches committed selection-filter-proof.json. Existing Go helper
reads ELF/Go metadata and never executes the Native client. Independently
disassembled selected sparse ranges using /usr/bin/objdump, with no vendor
function body or new disassembler dependency added to repository. Verified:

- .db suffix comparison (0x642e/0x62) selects loadSummaryFromFile's Load call;
  Load passes all optional arguments zero to openSQLiteStore.
- Store saves zero flagw3 atsp0x130; false branch calls getUserVersion. On no
  error, cbzx0 at8cd2584 branches to8cd27dc, loading the error interface from
  0xd688930.
- getUserVersion passes exact19-byte PRAGMA user_version to GORM Raw, then
  returns the scanned value. Package init constructs the exact32-byte
  'trajectory db is not initialized' literal and stores both interface words
  at0xd688930/938. This is the same error used by the zero-version branch.
- Retained Native snapshot pragma/header60-63=1; original/final product
  candidate pragma/header=0. Hashes/database metadata agree with committed
  evidence; original bytes were not patched. Only memory copies normalize WAL
  headers18-19 to permit SQLite deserialization.

Thus the existing-file loader path rejects the constructed version0 database.
This is a demonstrated constructor format defect, not a speculative profile
or cache variant. Minimal fresh constructor version1 correction and observed
summary/preview versus annotations/title mapping correction are justified.
Do not infer that version1 alone proves all schema/resume compatibility or is
the only cause of prior emptyID/List0. Preserve all failed runs. No basis here
for rejecting readable old histories, changing cursors or copying opaque native
metadata/generator/executor bodies. Remaining broader Native filter coverage
is not claimed by this narrow review.

Developer may prepare the already-authorized minimal product correction and
portable verification. Corrected component/new finite meaningful case requires
original review and exact manager binding before Native. ReviewerNative0; no
new native replay, public writer/capability/fullTASK026 acceptance.
