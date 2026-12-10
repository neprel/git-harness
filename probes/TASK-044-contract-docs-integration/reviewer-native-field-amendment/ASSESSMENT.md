# CHANGE-012 native-field amendment verification

Reviewer reviewer/1. Exact submitted revision
200f9b8b10ca34cb05fca487a56d088f13472127; amendment base
4e41671bb99e157e052435dd4475f8a8009fb2d2.
[Reviewed change](../../../specs/archive/CHANGE-012-contract-based-harness-support/CHANGE.md).
This review concerns only the draft amendment, not implementation/final integrated
coverage or pending TASK-044 native acceptance.

Verdict: verified, no material findings. Ready for owner final amendment approval.
Original approved revision6180aaa78cae2ad2b0135ff204ce4529492b7a07 remains valid
only for its exact original scope; this review does not grant owner approval or
implementation authority for the amendment.

Compared complete replacement artifacts against amendment base: only FEATURE-003
R6 and FEATURE-011 R7 change, plus CHANGE.md lifecycle/discovery record. Other
seven replacement artifacts are byte-identical. Exact hashes in review.json.
Current specs are not applied/rewritten. Approved original status/revision and
explicit draft amendment status/base are separated and explained coherently.

Confirmed discovery trace: five existing adapters and existing native payload/
history consumers; added unknown and omitted nonessential native fields produce
visible warnings while available behavior continues. Missing indispensable data,
without an already supported verified equivalent source, ends only the requested
command with clear error and no fabricated success. This correctly replaces the
superseded warning-only skip. No harness/session crash or unrelated worker stop.
No new backend/provider/transport/public mode/configuration/dependency/framework.

Observable/testable semantics: warning identifies harness, operation and affected
field through existing output without values/content/credentials. Existing
suitable defaults/equivalent verified values may be used; otherwise optional
observation is omitted, never fabricated. Essentialness is tied to the requested
recipient/action/required data, not membership in an old whole native schema.
Diagnostic release metadata is explicitly optional. FEATURE-011 adds focused
existing adapter cases for added/omitted fields, warnings and command-scoped clear
errors. Required functional content, not old whole-payload equality, is asserted.
No new test infrastructure or broad native replay is introduced.

Preserved boundaries: actual executable/entry, process birth/UID/peer/profile/
session/resources and real operation-critical API/history/lifecycle remain.
Recipient guessing, fabricated ownership/admission, unsafe input, required
conversation loss, changed sealed prefixes and uncertain-admission retry remain
forbidden. Internal Git Harness schemas/codecs/cursors/prefix proofs/resource
checks and existing readable formats remain, with no history migration. Native
field tolerance does not redefine internal formats or relax delivery outcomes.
Existing adapter interface/common error mapping remains consistent: specification
requires command-level outcomes, not CLI exit code implementation in adapters.

No additional diagram/scenario artifact is necessary to resolve this narrow
behavioral delta: the confirmed examples and focused acceptance obligations are
sufficient without a new architecture/state/transport. No implementation tests
or native runs performed for this artifact review. No product/spec edits, index,
commit/push/hosted/publication action. TASK-044 remains work and phase4 diagnosis
keeps its separately coordinated scope. Owner final approval is still required
by rules/specs/LIFECYCLE.md before assigning amendment implementation.
