# Bounded import inactivity follow-up

Ordinary Core case1c271c4 passes; importR1 is independent. No more ordinary native
runs are needed. This assessment makes no product/common-policy change.

Approved FEATURE-005R5 requires an inactive destination and checks each known
reference using existing owner/view rules plus independent backend evidence.
It explicitly says no arbitrary client census is required. The earlier assessment's
ALL-supported-writer publication guarantee is not an additional approved acceptance
criterion. Do not block on hypothetical unrelated writers or demand universal
publication proof. Preserve actual known replacement/writer uncertainty checks.

Concrete missing implementation: claude.managed.probe always enters scope(native),
which requires owned child/helper context. Fresh storage.materialize generates a new
UUID, exclusively publishes native transcript+projection sidecar, verifies native
readback and returns owner=None with read_context. The public common import then
calls probe and receives availableNone; history._Synchronization.inactive_import
requires availableFalse. Existing regression demonstrates unresolved import/exit5.
That is the exact unfulfilled common history materialization boundary, notTASK-015.

Existing evidence distinguishes these cases:
- Owned ended child: known PID/birth and registered exact replacement rules apply;
  ordinary case already covers original process finalization. Do not borrow that
  death for an ownerless fresh imported SID.
- Fresh imported candidate: writer never launched by materialize; exact UUID and
  sidecar/project prefix provenance establish what we created. Existing published
  session scans establish known SID collisions. Neither sidecar alone nor absent
  PID metadata alone is the independent native writer check required by probe.
- Known same-SID live native record/replacement: must check exact profile/cwd/SID/
  PIDbirth/native executable and status, never assume inactive. Unknown/malformed/
  foreign-domain records remain unknown. Common guards still check other retained
  references separately; no discarding them by matchingSID.

Static pinned blob extracts (native-publication-static1..4) invoke no client;
containers were never started and were removed. Native listAllLiveSessions export
resolves to l7 in retained23365byte module, which reads published session files,
checks PID-domain/birth/liveness and may clean stale records. It is a native
published-record enumerator, not a demonstrated separate transcript-writer lock.
No such native lock/API is verified by these extracts. Do not invoke list command
as a readonly probe: earlier actual administration evidence found profile writes.

Concrete alternatives for manager/reviewer source coordination:
1. Add a narrow fresh-import probe branch using existing captured origin, exact
   validated sidecar/prefix and bounded native published-record checks for actual
   known references/replacements. Before implementation, identify which positive
   native observation establishes backend inactivity for this never-launched
   candidate under the approved known-reference scope. This is the remaining
   evidence question; it does not require all hypothetical writers to be absent.
   No new store/backend/API or common policy change is proposed.
2. If current native evidence cannot establish that observation, keep the honest
   unresolved import and unadvertised WRITE_HISTORY while documenting the precise
   unsupported ownerless probe boundary. This remains incompleteTASK-012, not a
   workaround to claim acceptance. A common policy exception would need a concrete
   reviewed proposal; none is implemented or requested here.

Next investigation should inspect the native registration/publication writer and
its relevant headless/interactive entry points ONLY, with exact pinned source
bindings, to answer alternative1's concrete observation question. Existing l7
barrel/listing is insufficient. No inference, native replay, arbitrary process
census, security framework, callback store or extra negative marker is authorized
by this note. Timebox further source work to the missing local observation.

## Concrete manager-directed source decision

Assess a readonly fresh-projection branch: exact captured home/layout/validated
sidecar and sealed FULL prefix for freshSID, plus bounded stable native published
matchingSID records and existing current known-reference/replacement checks.
Live matching record => active. Malformed/foreign/changed/unknown => unknown.
Exact stable snapshot with no matching replacement => known absence for a candidate
which has never started a known backend. No dead backend is invented and no
cached offline result survives native extension. No sidecar-only false, native
list command/deletes/global census/store/API or common guard change.

Original reviewer should trace this against FEATURE-005R5's known-reference rule,
or name an actual supported concurrent writer case it misses. This is a SOURCE
decision before implementation/native. Do not substitute universal writer proof
or a hypothetical unrelated writer for an actual required reference. If the
contract is materially insufficient, record that precise gap before an owner
scope decision; no such policy exception is implemented.
