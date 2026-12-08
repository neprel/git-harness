# TASK-045 in-work exact-source review — R1

Reviewer reviewer/1. Exact SOURCE781d736336ad60bb11bde7aa4489960c2afd32b1,
436-file tested manifest9982b29fa2f0837e2d12226ad43f934506e2c375745ca2c36c069963a6a18189.
Requirement: owner-approved amendment200f9b8b, FEATURE-003 R6/FEATURE-011 R7,
TASK-045 criteria1/2/4. In-work review; task remains work/developer/1.

Verdict: NOT READY for manager fresh CI. One concrete P2 requirement finding,
with five demonstrated failing warning cases. No task transition or product edit.

## R1 — Additional native fields are still silently ignored at consumed structural boundaries

Tolerance is preserved, but required visible drift diagnostics are incomplete:

| Actual native consumer | Controlled addition | Actual result |
|---|---|---|
| codex/api.py Client.queue, queuedSubmission receipt | futureReceiptField alongside exact id/input/clientUserMessageId | one successful admission receipt, stderr completely empty |
| codex/history.py message content block loop | futureBlockField on existing text block | same functional content, no warning naming added field |
| pi/history.py selected message text block | futureBlockField on existing text block | same functional content, stderr empty |
| opencode/history.py assistant content text block | futureBlockField on existing text block | same functional content, warnings for other fields only, added field absent |
| antigravity/history.py _project_rows typed step payload | nested protobuf field255 in known user-step field19 | same complete PortableEvents, warnings for existing outer field5 only, no255 diagnostic |

Exact cases reuse existing Native-shaped fixtures and actual codec/queue methods,
not arbitrary tool arguments or user data object schema traversal. Codex queue
control substitutes only its native response/current-root observation at the
existing Client boundary; no Native executable or network/inference runs. Existing
required receipt identity/echo checks still execute. Other cases append an unused
structural field to already understood native content. No whole-schema equality
or refusal is requested: the successful useful behavior SHOULD remain successful.
What is missing is the approved warning naming harness/operation/affected field.
Warn about unrelated baseline fields does not identify the new field.

Five failing focused controls and two passing preservation controls are retained:
warning-boundaries-all.xml/log, test_warning_boundaries.py. All failing controls
first assert successful unchanged content/admission, empty stdout and no private
value leakage, then fail on missing field warning. Passing controls retain
AdmissionUncertain after missing queue identity with exactly one mutation call,
and refusal when the nested addition mutates a sealed prefix. These are separate
from worker5240P and establish the diagnostic gap, not delivery/history damage.
Initial two-case warning run and data JSON repros also preserved.

Smallest correction: complete existing adapter-local diagnostics at these actual
native structural boundaries while preserving current useful results, receipt/
owner/prefix checks and no retry. Reuse existing warning helpers; do not add a
registry/framework, recursively inspect user/tool arguments or classify added
fields as essential. Add/strengthen focused existing boundary controls; no Native
rerun is needed to demonstrate this ordinary-data finding. Manager owns next
source/CI coordination. The scope is the already approved visibility requirement.

## Other reviewed evidence and limits

Independently verified all436 committed AND disk hashes against tested9982b29f.
Parsed original portableXML5240P/0failure/error/skip; recomputed coverage90.9794%
and branch85.7900%. No full/native suite rerun. Reviewed all22-path source diff,
operation essentialness/verified Codex duplicate-ID substitution, optional
observations, command integration, callback authority and unchanged internal
schema/receipt/cursor guards. Five public-sync decoder-error integration cases
and retained API negatives support existing operation-only errors; R1 is not
an assertion that these controls failed. Fresh hosted testing is still pending;
old TASK044 CI is not evidence for changed product bytes.

Original evidence-manifest RESULTS.md/REVIEW.md hashes predate their explicit
source-freeze append; exact product hashes and raw JUnit/coverage validate.
Source-commit.json and current append identify781d7363. This metadata chronology
is recorded in verification.json, not treated as a second functional finding.

No reviewer product/source/index/staging/push/dispatch/install/native-client or
owner-state action. Root LICENSE preserved. No invented requirements, full-schema
strictness preference, skipped content allowance or new infrastructure. Task stays
work pending manager/worker correction and exact revised submission.
