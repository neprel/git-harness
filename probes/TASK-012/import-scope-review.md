# Remaining fresh-import scope decision

Reviewer reviewer/1. Source decision after finite Core acceptance6787599.
Reviewed current FEATURE005R4/R5 and FEATURE008R1/R2, sourceb89b6c1 Claude
storage.materialize/read, managed.probe/write_history, common history.inactive_import/
materialize and launch.guard, and developer bounded assessment334f7a5. No native
invocation/product edit/common policy change. Earlier ALL-supported-writer framing
in import-inactivity-source-assessment.md is superseded for acceptance scope by
this note and334f7a5; it is not a new approved criterion. No arbitrary client census,
universal no-unpublished-writer proof or separate native writer lock is required.

The actual gap is precise. storage creates a fresh UUID, checks project/sidecar/
published-SID collisions, exclusively writes transcript and receipt, and reads back
its exact native prefix/projection. write_history preserves captured origin.
managed.probe immediately requires owned child/helper scope; fresh candidate has
ownerNone and therefore returns unknown. common inactive_import correctly rejects
unknown instead of promoting import. Current regression exit5/unresolved candidate
is real; successful ordinary Core case does not close it. Sidecar/checksum alone
is provenance, not activity proof; common guards must stay intact.

APPROVE the manager's narrow SOURCE design for implementation under existing005R5:
read-only ownerless fresh-projection branch, admitted only for exact validated
captured home/layout/SID and this implementation's sidecar plus sealed FULL
transcript prefix/projection. Reuse existing native publication schema/origin
checks for a bounded fresh snapshot of published matchingSID records. Combine
current known references/replacements:verified live matching writer => active;
malformed/unreadable/foreign-domain/unstable/unresolved matching information =>
unknown; stable exact-origin snapshot proving no registered matching replacement,
with no other unresolved known reference => inactive at that observation.
Never-started candidate has no known backend process that must first die.
This combines independent native registry observation with creation/projection
provenance; it is not sidecar-alone or absent selected-PID-alone inference.

Use exact-origin directory/record identity/stability/budgets. Revalidate on each
probe, including pending recovery/reuse. Extended transcript no longer qualifies
for sealed fresh branch; never cache the initial inactive verdict after launch,
extension, replaced receipt/path, unknown native snapshot or changed origin.
Keep existing owned path/current binding precedence and conservative unsupported
cases. No native listing CLI (its cleanup/write side effects are known), no global
OS census, new store/backend/API or l7 invocation. Common launch.guard already
checks registration/retained references/checkpoints, and history calls guard before/
after readback/inactive_import/publication; this branch must not discard or repair
those known references or collapse different contexts bySID.

No actual supported-concurrency counterexample requiring a stronger criterion is
identified for THIS never-started sealed candidate plus current known references
and registered replacements:matching live registered/native writer must be refused;
known malformed/changed/unresolved discovery remains unknown; known retained
writers stay independently checked. Hypothetical unrelated unregistered clients
are not a requirement to prove universally absent. Complete publication/lifetime
coverage for every possible client is therefore not a blocker to this design.
This is a SOURCE scope decision, not acceptance of a not-yet-submitted algorithm.
Concrete bounded parser/origin/stability logic and positive/negative/recovery tests
need independent review. No additional broad static/native investigation requested.

Acceptance still requires an implemented public common fresh import, verified
native readback/repeated reuse and bounded native resume viability as required
FEATURE008/005; all12cross-harness routes remain TASK015. Keep R1/publiccaps/
wholeTASK012 open until those concrete checks pass. If narrow probe cannot make
its exact snapshot known, return unknown for that case, without rewriting policy
or asking owner approval for routine source implementation.
