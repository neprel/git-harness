# Missing-history boundary source coordination

Reviewer: reviewer/1. Proposal/evidence4e00b66. No product edit/native execution.
Result: no concrete contradiction with the existing MissingHistory contract.
The proposed narrow mapping can implement existing FEATURE-005 R4/R5 and
FEATURE-009 R1/R2 without a new common field or requirement change. Actual pinned
wire response still must be observed and reviewed before selecting the parser.

Independently verified all6 fetched files' SHA256 and Git blob SHA1 against the
recorded exact native commit tree0fd7e2829449b052abf0078666669302923d77af.
Reviewed official source chain: export calls exact sessions.get; store.get queries
SessionTable exactID in actual selected database without cwd/project filtering;
missing row yields native NotFoundError; export handler maps it to protocol
SessionNotFoundError with exactSID/message and404. Database/decode failures are
not that absence branch. This supports an absence attestation from the positively
verified native database/backend, not an inference from arbitrary HTTP404.

The response envelope/tag is not established by TypeScript TaggedError syntax.
Existing Client._request rejects non200 before reading a body, so a bounded
private response-handling change will be needed after observation. Limit typed
recognition to the appropriate read-only session/get/export operations for the
exact requestedSID; wrong tag/SID/message/shape/status and other404 kinds remain
unverified. Preserve current response size/encoding/JSON and total-deadline
bounds on error bodies too. Never recognize a body alone without the correct
operation/status/backend context or accidentally change write admission/error
classification. No raw generic error bodies or credentials need persistence.

Before returning existing MissingHistory, require the existing successful
pre/post native PID/version checks and exact OS/backend/origin recheck plus
remaining budget. Wrong origin, inaccessible service, transport/parse/version/
process change and expired deadline stay uncertain5. Enrolled/selected proof and
saved-context precedence remain, including :memory: exact-instance checks and
v1 dead/no-origin unknown. No ledger repair, old token revival or product service
startup. Common synchronize already has canonical-copy materialization handling;
reuse it and preserve unknown-write/no-retry behavior.

Missing row is not a writer proof. A probe encountering the exact typed missing
get must still obtain the independent active-session map and postchecks. An
actual running drain remains busy, and unknown map/identity remains unknown.
For an inactive map, preserve the separate original-view CURRENT/revoked/dead/
unknown requirements; do not return offline solely because get/export is absent.
This retains existing bounded process-owned activity semantics, not an invented
all-client lease or arbitrary-writer census. Native races are not frozen by a
Core lock; no stronger guarantee is claimed by typed absence.

The manager-authorized read-only wire observation with a generated unknown SID
and independent active map is the smallest useful next proof. It must not create
or delete a session or alter product code; show actual wire status/tag/envelope
and correct/unknown-origin controls under existing pinned isolation. Source/unit
activity overlap checks must keep busy-first independent of missing-row response.
A later owned-fixture deletion/recovery oracle is a separate absence boundary,
not a repeat origin/restart/publicwriter campaign. Only explicit owned synthetic
native history can be removed; no user's history or source artifacts.

Minor trace correction for proposal prose: history recovery is FEATURE-005;
FEATURE-003 covers delivery/adapter contract, FEATURE-002 covers saved run.
No requirements change needed. Source line numbers in proposal are references,
not wire proof. Full native routes/missing-backend startup/macOS/fulltasks stay
open. No reviewer product/spec edit, native campaign or acceptance. Source checks
ended/nativeclear; owner AGENTS.md/LICENSE and peer work preserved.
