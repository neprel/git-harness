# Absent-backend startup: independent source assessment and minimum proposal

Reviewer: reviewer/1. Source proposal5e74184, current runtimebf3.
Source-only; no implementation/native/SIP/socket/network execution.
Result: ordering gap confirmed; no sufficient existing-interface-only offline
route found. Existing saved-run/history requirements remain open, not waived.
The common ordering/optional-operation addition is substantial and belongs in
manager-coordinated owner-reviewed change before implementation.

Independently verified all4 fetched native files' SHA256/Git blob against exact
commit tree0fd7e2829449b052abf0078666669302923d77af. Official service.start calls
Service.ensure(ServiceConfig.options()); export resolves a server first and is
not offline. Current prepare calls guard/sync before pure adapter.launch; both
preview and actual run share it. A LaunchPlan argv wrapper is too late. Hidden
startup in read/probe/configure/launch-plan, or treating missing backend as absent
history/inactivity, contradicts existing contracts. Manual native service start
is a current workaround, not completion of automatic saved-run behavior.

## Smallest concrete candidate for owner review (not an approved interface)

Use one optional adapter operation advertised through the existing capability
mechanism, e.g. START_BACKEND/start_backend. No generic lifecycle-hook framework
or common OpenCode branch. Adapters without that capability keep their current
path. A claimed capability without a callable implementation fails explicitly.

Candidate request (names provisional):

```
BackendStartRequest(
    launch: LaunchRequest,             # existing canonical FILE/cwd/environment/saved SID
    references: tuple[NativeSession, ...], # existing exact enrollment/opaque checkpoints
    timeout: float,
)
BackendStartResult(started: bool)
```

Only references for that owning adapter are passed; common code does not parse
origin JSON. No credentials/new profile fields or LaunchRequest extension.
Result acknowledges completed setup/no-op, not history/owner/activity authority.
Common always reruns ordinary native proofs; neither started flag nor subprocess
exit grants CURRENT or permits spawning. Failed/unknown startup is uncertain,
with no new-SID fallback/retry or stopping an unrelated existing native service.

Actual interactive run only: fix canonical selection under existing launch lease;
validate descriptor-keyed predecessor proof/local owner and unknown-spawn record
before a startup mutation. Retain exact descriptor/proof/history snapshot pins.
Invoke optional operation before the first native guard/read that needs service.
Then reread/CAS selection and perform every existing guard/sync/prefix/activity/
history-pin check, including all distinct retained references, and final locked
verification before foreground TUI spawn. Do not hold a stale pre-start proof as
permission after an adapter call. Whether locks are retained or released over
the bounded native command must preserve current lock ordering; a released lock
requires exact post-call CAS. No new durable intent for backend setup is justified
by this assessment; existing native service ownership handles its service.

Read/probe/sync/configure/pure launch planning/run--print do not call this operation.
Preview can retain its current uncertain refusal when required backend proof is
unavailable; no speculative conditional-plan framework is needed for this subset.
Native service may remain after later run validation fails, as native-managed
resource; do not redefine stop to kill it. Report that bounded setup outcome.

## Pre-start profile boundary, before any service start

For OpenCode, use existing NativeSession enrollments/history_context to extract
known service-file/effective DB. Determine the caller-requested native profile and
current native service-config env overlay using pinned native rules, inside the
adapter. That overlay wins over inherited process.env, so inherited OPENCODE_DB
alone is not a pre-start match. No config edits, credential snapshot, guessed
roots or old-binding repair. An already-running service still must match actual
process/origin/version/SID/prefix through current proof paths.

For a known saved origin, require effective startup service-file/database to match
before invoking official native service start. An explicit absolute saved DB in
child environment could avoid compiled default DB ambiguity only if consistent
with caller request and native overlay; contradictory overlay must be refused,
not overwritten. This is a candidate implementation detail, not a demonstrated
native startup recipe. Unknown effective routing/version/profile must fail before
start. For a fresh requested profile without a saved origin, validate its selected
native profile/settings and inspect actual service after setup before any TUI.
No arbitrary config/data directory fields should be persisted for future use.

After startup verify actual PID/birth/UID/mode/version/service-file/effective open
DB and ordinary session/export/cursor/activity before TUI; wrong origin is not
absence. Official CLI exit0 or --session alone cannot establish this. Need bounded
source/fixture verification of real ServiceConfig overrides before implementation
claims start-selection correctness. Matching two locator fields does not prove
every native configuration concern; do not claim arbitrary profile reconstruction.

## Retained writers and bounded subset

Recommended minimum starts only the selected adapter's requested matching native
profile. Same-profile retained references may share that one service; their
individual checks must still run. Other already-running profiles can be inspected
normally, but do not auto-start unrelated retained profiles or silently skip them.
If a required retained origin cannot be verified/start-matched in this operation,
keep unknown/refusal, preferably before mutating the requested profile. Dead v1
without durable origin cannot be guessed or upgraded by this change.

This bounded policy leaves incompatible/different-profile retained-origin cases
open; it is not a new permanent exclusion from saved-run requirements. A broader
'prepare every required source backend' option needs an explicit profile-selection
and authorization design; the current two-field saved locator cannot generally
reconstruct arbitrary config/data startup roots. Do not add speculative fields
or start unrelated services to make a test pass. Different-harness routes remain
separate and do not gain acceptance from a selected OpenCode startup phase.

## Alternatives, risks and verification

Manual explicit service start + existing verified run requires no product change
but does not solve requested automatic behavior. Hidden reader/probe startup and
post-guard argv wrappers are unsuitable. The optional pre-proof operation is the
smallest identified common change, not permission for a daemon/registry/framework.

Risks to resolve in concrete change: native overlay redirects startup; state changes
over the mutating call; command timeout leaves native startup uncertain; native
service can persist after later refusal; different retained origins/v1 stay unknown;
preview stays non-mutating rather than falsely reporting verified history. Scope
these explicitly in owner-reviewed change, with no weaker ownership/writer checks.

Verification after approval should cover actual stopped matching backend→actual
run startup→same stored SID/prefix or verified canonical restore before TUI/newturn;
preview/read/probe/sync never start; unknown/mismatch/overlay refuse before start;
existing live service is not replaced; all retained-reference busy/unknown checks
still block; descriptor/history CAS change after setup prevents TUI; bounded unknown
startup does not become fresh fallback. No repeat of completed campaigns merely
for coverage. Native feasibility proof stays pinned/isolated/no paid inference.

Mac metadata is a separate feasibility finding, not evidence of socket peer-ID or
mandatory child-audit equivalence. Tool/constant presence does not justify guessed
numeric options or weakened audit. No Darwin native compatibility inferred, and
no new Darwin experiment is authorized by this startup source assessment.

No product/current-spec edit, task move/spec sync/archive or implementation
acceptance. All source checks ended/nativeclear; owner AGENTS.md/LICENSE and peer
changes preserved. Manager/owner decide concrete contract; reviewer does not
request owner approval through chat or start unapproved implementation.
